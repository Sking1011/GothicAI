#include "terrainobjects.h"

#include "dynamicworld_internal.h"
#include "loadprobe.h"

#include <algorithm>
#include <cmath>
#include <stdexcept>

namespace {
int32_t cell(float metres) {
  const auto coordinate=std::floor(double(metres)*100/ChunkId::Size);
  if(!(coordinate>=INT32_MIN && coordinate<=INT32_MAX))
    throw std::invalid_argument("invalid streamed object bounds");
  return int32_t(coordinate);
  }

template<class Fn>
void visitCells(ChunkId lo,ChunkId hi,Fn visit) {
  for(int64_t x=lo.x;x<=hi.x;++x)
    for(int64_t z=lo.z;z<=hi.z;++z)
      visit(std::pair{int32_t(x),int32_t(z)});
  }
}

TerrainObjects::~TerrainObjects() {
  for(auto* entry:entries)
    entry->index=nullptr;
  }

TerrainObjects::Entry::Entry(TerrainObjects& index,std::unique_ptr<Body>& body,JPH::ShapeRefC shape,
                             const PhysicVbo& mesh,float friction,bool kinematic,std::string_view label,
                             asset::MaterialGroup material)
  :index(&index),body(body),id(index.nextId++),shape(std::move(shape)),mesh(mesh),
   friction(friction),kinematic(kinematic),label(label),material(material) {
  index.entries.insert(this);
  }

TerrainObjects::Entry::~Entry() {
  if(index) {
    index->unlink(*this);
    index->entries.erase(this);
    }
  }

std::unique_ptr<TerrainObjects::Entry> TerrainObjects::add(std::unique_ptr<Body>& body,JPH::ShapeRefC shape,
                                                          const PhysicVbo& mesh,const Tempest::Matrix4x4& transform,
                                                          float friction,bool kinematic,std::string_view label,
                                                          asset::MaterialGroup material) {
  auto entry=std::unique_ptr<Entry>(new Entry(*this,body,std::move(shape),mesh,friction,kinematic,label,material));
  entry->move(transform);
  return entry;
  }

void TerrainObjects::unlink(Entry& entry) {
  if(!entry.indexed)
    return;
  visitCells(entry.lo,entry.hi,[&](auto key) {
    const auto it=cells.find(key);
    if(it!=cells.end() && it->second.erase(&entry) && it->second.empty())
      cells.erase(it);
    });
  entry.indexed=false;
  }

void TerrainObjects::Entry::setPayload(void* value,int type) {
  payload=value;
  payloadType=type;
  if(body)
    body->setPayload(value,type);
  }

void TerrainObjects::Entry::create(std::vector<JPH::BodyID>* batch) {
  if(batch) {
    body.reset(new Body(index->world,shape,DynamicWorld::C_Object));
    body->mesh=&mesh;
    index->world.createBody(*body,pose,friction,kinematic,false,0.f,false,false,false);
    batch->push_back(body->id);
    }
  else
    body=index->world.addCollisionBody(shape,pose,friction,DynamicWorld::C_Object,kinematic,false,&mesh);
  body->setLabel(label);
  body->setNoiseProfile(DynamicWorldInternal::impactMaterial(material),material,"vob");
  if(payloadType)
    body->setPayload(payload,payloadType);
  }

void TerrainObjects::Entry::move(const Tempest::Matrix4x4& transform) {
  const auto bounds=transformed(transform).GetWorldSpaceBounds();
  const ChunkId first{cell(bounds.mMin.GetX()),cell(bounds.mMin.GetZ())};
  const ChunkId last{cell(bounds.mMax.GetX()),cell(bounds.mMax.GetZ())};
  if(!indexed || first!=lo || last!=hi) {
    index->unlink(*this);
    lo=first;
    hi=last;
    indexed=true;
    visitCells(lo,hi,[&](auto key) { index->cells[key].insert(this); });
    }
  pose=transform;
  // Never drop a platform merely because its origin or one corner left a cell.
  const bool wanted=index->installed && lo.x<=index->hi.x && lo.z<=index->hi.z &&
                    hi.x>=index->lo.x && hi.z>=index->lo.z;
  if(wanted && !body)
    create();
  else if(wanted)
    body->setObjMatrix(pose);
  else
    body.reset();
  }

void TerrainObjects::publish(ChunkId first,ChunkId last,const std::function<void()>& commit) {
  const auto started=LoadProbe::now();
  // Visit only populated cells on either side of the change, including the
  // unbounded bootstrap window. Keep stable creation and removal order.
  std::vector<Entry*> entering,leaving;
  auto collect=[&](ChunkId a,ChunkId b,ChunkId skipLo,ChunkId skipHi,bool enteringWindow) {
    auto& out=enteringWindow ? entering : leaving;
    for(auto it=cells.lower_bound({a.x,a.z});it!=cells.end() && it->first.first<=b.x;++it) {
      const auto [x,z]=it->first;
      if(z<a.z || z>b.z || (installed && x>=skipLo.x && x<=skipHi.x && z>=skipLo.z && z<=skipHi.z))
        continue;
      for(auto* entry:it->second) {
        // A wide placement may touch several changed cells. Only its first
        // overlap owns the transition, and a retained corner keeps it alive.
        if(x!=std::max(a.x,entry->lo.x) || z!=std::max(a.z,entry->lo.z))
          continue;
        if(enteringWindow ? !entry->body :
           entry->hi.x<first.x || entry->lo.x>last.x || entry->hi.z<first.z || entry->lo.z>last.z)
          out.push_back(entry);
        }
      }
    std::sort(out.begin(),out.end(),ById{});
    };
  collect(first,last,lo,hi,true);
  if(installed)
    collect(lo,hi,first,last,false);
  // Reserve both phases before committing. Retirement reuses the ID buffer.
  std::vector<Body*> retiring;
  retiring.reserve(leaving.size());
  for(auto* entry:leaving)
    if(entry->body)
      retiring.push_back(entry->body.get());
  std::vector<JPH::BodyID> ids;
  ids.reserve(std::max(entering.size(),retiring.size()));
  PublishStats stats{entering.size(),retiring.size()};
  stats.selectMs=LoadProbe::msSince(started);
  try {
    const auto selected=LoadProbe::now();
    for(auto* entry:entering)
      entry->create(&ids);
    stats.createMs=LoadProbe::msSince(selected);
    const auto created=LoadProbe::now();
    world.addPlacements(ids);
    for(auto* entry:entering)
      world.registerBody(*entry->body);
    stats.addMs=LoadProbe::msSince(created);
    const auto added=LoadProbe::now();
    commit();
    stats.commitMs=LoadProbe::msSince(added);
    }
  catch(...) {
    for(auto* entry:entering)
      entry->body.reset();
    throw;
    }
  const auto committed=LoadProbe::now();
  world.removePlacements(retiring,ids);
  for(auto* entry:leaving)
    entry->body.reset();
  lo=first;
  hi=last;
  installed=true;
  stats.removeMs=LoadProbe::msSince(committed);
  publishStats=stats;
  }

void TerrainObjects::reset() {
  for(auto* entry:entries)
    entry->body.reset();
  installed=false;
  }

std::set<const TerrainObjects::Body*> TerrainObjects::exportShapes(
    const std::function<void(const JPH::TransformedShape&,uint8_t)>& visit,bool movers) const {
  std::set<const Body*> skip;
  for(const auto* entry:entries) {
    if(entry->body)
      skip.insert(entry->body.get());
    if(!entry->kinematic || movers)
      visit(entry->transformed(entry->pose),entry->kinematic ? 4 : 2);
    }
  return skip;
  }
