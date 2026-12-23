#include "entitysimulation.h"

#include "modkit/modhost.h"
#include "utils/utf8.h"

#include <stdexcept>

namespace WorldEntities {

// A session owns its script sandbox. Never expose a partially loaded package,
// or reuse function references from another session on restore.
struct Simulation::BehaviorRuntime {
  modkit::ContentRegistry registry;
  modkit::ModHost host;
  };

size_t Simulation::componentScriptBytes() const {
  size_t bytes=0;
  if(runtime)
    for(const auto& mod:runtime->host.statuses()) bytes+=mod.liveBytes;
  return bytes;
  }

void Simulation::bindComponents(const std::filesystem::path& packages) {
  auto candidate=std::make_shared<BehaviorRuntime>();
  std::vector<std::string> warnings;
  std::string error;
  if(!std::filesystem::is_directory(packages) ||
     !candidate->host.loadFromDirectory(packages,candidate->registry,warnings,error))
    throw std::invalid_argument("component package rejected: "+error);
  for(const auto* type:candidate->host.componentTypes()) {
    for(const auto& [path,config]:type->placements) {
      auto world=worlds.find(path.substr(0,path.find('/')));
      const Key key{path};
      if(world==worlds.end() || !world->second.sources.contains(key))
        throw std::invalid_argument("missing component placement: "+path);
      auto& w=world->second;
      if(type->openDoor) {
        const auto m=w.definitions.find(key);
        if(m==w.definitions.end() || !m->second.interaction || m->second.interaction->type!=Interaction::Door)
          throw std::invalid_argument("open_door requires a door: "+path);
        }
      if(!w.bindings[key].emplace(type->id,type).second)
        throw std::invalid_argument("duplicate component: "+type->id);
      }
    }
  runtime=std::move(candidate);
  }

const modkit::ComponentType& Simulation::State::component(EntityId id,std::string_view type) const {
  auto it=objects.find(id);
  if(it==objects.end() || it->second.removed)
    throw std::invalid_argument("missing component entity");
  auto binding=bindings.find(it->second.prototype);
  if(binding!=bindings.end()) {
    auto t=binding->second.find(type);
    if(t!=binding->second.end()) return *t->second;
    }
  throw std::invalid_argument("unknown entity component: "+std::string(type));
  }

modkit::ComponentFields Simulation::componentState(EntityId id,std::string_view type) const {
  const auto& w=worlds.at(active);
  const auto& schema=w.component(id,type);
  auto state=schema.state;
  if(auto it=w.fields.find({id,schema.id});it!=w.fields.end())
    for(const auto& [name,value]:it->second) state.at(name)=value;
  return state;
  }

void Simulation::postComponent(EntityId id,std::string type,std::string event,uint64_t due,std::string value) {
  auto& w=current();
  if(!w.component(id,type).events.contains(event) || value.size()>4096 || !GothicText::valid(value))
    throw std::invalid_argument("invalid component event: "+event);
  if(nextEvent==UINT64_MAX) throw std::overflow_error("event sequence exhausted");
  const auto seq=nextEvent++;
  w.pending.emplace(std::pair{due,seq},Event{std::move(event),{},due,seq,false,id,std::move(type),std::move(value)});
  }

void Simulation::dispatchComponent(const Event& e,std::string& error) {
  auto& w=current();
  const auto& type=w.component(e.recipient,e.component);
  const auto& config=type.placements.at(w.live(e.recipient).prototype.path);
  auto state=componentState(e.recipient,e.component);
  modkit::ComponentCall call{type,e.recipient,config,state,e.address,e.value,e.emitter,e.reverse,now};
  modkit::ComponentUpdate update;
  ++calls;
  if(!runtime->host.invokeComponent(call,update,error)) return;
  if(update.timers.size()>UINT64_MAX-nextEvent) {
    error="event sequence exhausted";
    return;
    }
  for(const auto& timer:update.timers)
    if(timer.delay>UINT64_MAX-now) {
      error="component deadline overflow";
      return;
      }

  // Every command is now validated, including the target type at bind time.
  // This is the only publication point. A second open cannot re-fire the door.
  if(!update.fields.empty()) {
    const auto key=std::pair{e.recipient,e.component};
    auto& delta=w.fields[key];
    for(auto& [name,value]:update.fields) {
      if(value==type.state.at(name)) delta.erase(name);
      else delta[name]=std::move(value);
      }
    if(delta.empty()) w.fields.erase(key);
    }
  if(update.openDoor) {
    unlock(e.recipient);
    interact(e.recipient,false,0);
    }
  for(auto& timer:update.timers)
    postComponent(e.recipient,e.component,std::move(timer.event),now+timer.delay,std::move(timer.value));
  }

}
