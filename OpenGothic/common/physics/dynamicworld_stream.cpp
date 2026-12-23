#include "dynamicworld_internal.h"

#include <algorithm>
#include <stdexcept>

namespace {
template<class Fn>
void visitBodies(auto& obj,Fn visit) {
  if(obj.body) visit(*obj.body);
  for(auto& part:obj.query) visit(*part);
  for(auto& part:obj.fragments)
    if(part) visit(*part);
  }

template<class Fn>
void visitCells(ChunkId lo,ChunkId hi,Fn visit) {
  for(int64_t x=lo.x;x<=hi.x;++x)
    for(int64_t z=lo.z;z<=hi.z;++z)
      visit(std::pair{int32_t(x),int32_t(z)});
  }

bool intersects(ChunkId a,ChunkId b,ChunkId lo,ChunkId hi) {
  return a.x<=hi.x && a.z<=hi.z && b.x>=lo.x && b.z>=lo.z;
  }
}

void DynamicWorld::enableStreaming() {
  stream=std::make_unique<Stream>(*this);
  }

void DynamicWorld::publishDynamics(ChunkId lo,ChunkId hi,const std::function<void()>& commit) {
  stream->publish(lo,hi,commit);
  }

void DynamicWorld::resetDynamics() {
  stream->reset();
  }

DynamicWorld::Stream::~Stream() {
  for(auto& [key,entries]:cells)
    for(auto* entry:entries)
      entry->owner=nullptr;
  }

DynamicWorld::Stream::Entry::~Entry() {
  if(!owner || !indexed) return;
  unlink();
  owner->active.erase(this);
  owner->dirty=true;
  }

void DynamicWorld::Stream::Entry::unlink() {
  if(!indexed) return;
  visitCells(lo,hi,[&](auto key) {
    auto it=owner->cells.find(key);
    if(it!=owner->cells.end() && std::erase(it->second,this) && it->second.empty())
      owner->cells.erase(it);
    });
  indexed=false;
  }

// One placement owns the hull, exact queries and every surviving bond group.
// Bounds include the contact margin so a stack straddling a seam stays together.
bool DynamicWorld::Stream::Entry::update() {
  JPH::AABox box;
  visitBodies(obj,[&](auto& body) {
    JPH::Vec3 min,max;
    body.getAabb(min,max);
    box.Encapsulate(min);
    box.Encapsulate(max);
    });
  if(!box.IsValid()) {
    unlink();
    return true;
    }
  box.ExpandBy(JPH::Vec3::sReplicate(.01f));
  if(indexed && bounds.mMin==box.mMin && bounds.mMax==box.mMax)
    return false;
  const auto outside=[this](ChunkId a,ChunkId b) {
    return a.x<owner->lo.x || a.z<owner->lo.z || b.x>owner->hi.x || b.z>owner->hi.z;
    };
  // Motion wholly inside the published area never changes its membership.
  const bool wasOutside=!indexed || outside(lo,hi);
  bounds=box;
  const auto cell=[](JPH::Vec3Arg p) {
    if(!(std::abs(p.GetX())<=1.e6f && std::abs(p.GetZ())<=1.e6f))
      throw std::invalid_argument("invalid streamed dynamic bounds");
    return ChunkId{TerrainObjects::cell(p.GetX()*100.),TerrainObjects::cell(p.GetZ()*100.)};
    };
  const auto first=cell(box.mMin),last=cell(box.mMax);
  if(!indexed || first!=lo || last!=hi) {
    unlink();
    lo=first;
    hi=last;
    indexed=true;
    visitCells(lo,hi,[&](auto key) { owner->cells[key].push_back(this); });
    }
  return wasOutside || outside(lo,hi);
  }

void DynamicWorld::Stream::Entry::suspend() {
  if(obj.movableOwner) obj.movableOwner->untrack(obj);
  visitBodies(obj,[](auto& body) { body.suspend(); });
  }

void DynamicWorld::Stream::Entry::resume() {
  visitBodies(obj,[](auto& body) { body.resume(); });
  refreshBounds=true;
  if(obj.movableOwner && (obj.pose->broken || obj.pendingBreak || (obj.body && !obj.body->isSleeping())))
    obj.movableOwner->track(obj);
  }

void DynamicWorld::Stream::changed(BodyData& obj) {
  if(!obj.streamed)
    obj.streamed.reset(new Entry{this,obj,nextOrder++,{},{},{}});
  auto& entry=*obj.streamed;
  entry.update();
  dirty=true;
  if(!entry.indexed) {
    active.erase(&entry);
    if(obj.movableOwner) obj.movableOwner->untrack(obj);
    return;
    }
  if(installed && intersects(entry.lo,entry.hi,lo,hi)) {
    if(obj.pose->broken)
      scene.cleanupFragments(obj);
    entry.resume();
    active.insert(&entry);
    if(obj.pose->broken)
      scene.syncFragments(obj);
    }
  else {
    entry.suspend();
    active.erase(&entry);
    }
  }

// Called after impact delivery, fracture and rider motion. No pass over the
// distant world. Reindex moving groups even when the terrain window stands still.
void DynamicWorld::Stream::refresh() {
  if(!installed) return;
  for(auto* entry:active) {
    if(!entry->refreshBounds)
      continue;
    dirty|=entry->update();
    // Sample the final pose once after a group falls asleep. MovableVobs
    // marks it again on wake. Loose items have no such tracking pass.
    entry->refreshBounds=!entry->obj.movableOwner || entry->obj.inTracked;
    }
  if(dirty)
    publish(lo,hi,[] {});
  }

void DynamicWorld::Stream::publish(ChunkId first,ChunkId last,const std::function<void()>& commit) {
  // Mark the connected component for this attempt. A failed commit leaves
  // active intact and a retry gets a fresh mark, including for edge groups.
  ++selection;
  Entries entering;
  std::vector<Entry*> edge;
  auto mark=[&](Entry* entry) {
    entry->selection=selection;
    if(entry->lo.x<first.x || entry->lo.z<first.z || entry->hi.x>last.x || entry->hi.z>last.z)
      edge.push_back(entry);
    };
  // Retained groups are already unique and ordered. Seed the boundary walk
  // from them too, even when their cells did not change.
  for(auto* entry:active)
    if(entry->indexed && intersects(entry->lo,entry->hi,first,last))
      mark(entry);
  TerrainObjects::visitChanges(cells,first,last,installed && !dirty,lo,hi,[&](int32_t,int32_t,const auto& row) {
    for(auto* entry:row)
      if(entry->selection!=selection) {
        mark(entry);
        entering.insert(entry);
        }
    });
  while(!edge.empty()) {
    auto* entry=edge.back();
    edge.pop_back();
    visitCells(entry->lo,entry->hi,[&](auto key) {
      for(auto* other:cells.at(key))
        if(other->selection!=selection && entry->bounds.Overlaps(other->bounds)) {
          mark(other);
          // A connected part outside both windows may already be resident.
          if(!active.count(other))
            entering.insert(other);
          }
      });
    }
  try {
    for(auto* entry:entering)
      entry->resume();
    commit();
    }
  catch(...) {
    for(auto* entry:entering)
      entry->suspend();
    throw;
    }
  for(auto it=active.begin();it!=active.end();) {
    if((*it)->selection==selection) {
      ++it;
      continue;
      }
    (*it)->suspend();
    it=active.erase(it);
    }
  // Retire expired debris before the first ray, without applying distance
  // culling against the observer of the preceding window.
  for(auto* entry:entering)
    if(entry->obj.pose->broken) {
      scene.cleanupFragments(entry->obj);
      scene.syncFragments(entry->obj);
      }
  active.merge(entering);
  lo=first;
  hi=last;
  installed=true;
  dirty=false;
  }

void DynamicWorld::Stream::reset() {
  for(auto* entry:active)
    entry->suspend();
  active.clear();
  installed=false;
  }
