#include "terrainobjects.h"
#include "componentqueue.h"

#include "dynamicworld_internal.h"
#include "loadprobe.h"

#include <algorithm>
#include <cmath>
#include <stdexcept>

int32_t TerrainObjects::cell(double cm) {
  const auto coordinate=std::floor(cm/CellSize);
  if(!(coordinate>=INT32_MIN && coordinate<=INT32_MAX))
    throw std::invalid_argument("invalid streamed object bounds");
  return int32_t(coordinate);
  }

namespace {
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
    if(it!=cells.end() && std::erase(it->second,&entry) && it->second.empty())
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
  const ChunkId first{cell(bounds.mMin.GetX()*100.),cell(bounds.mMin.GetZ()*100.)};
  const ChunkId last{cell(bounds.mMax.GetX()*100.),cell(bounds.mMax.GetZ()*100.)};
  if(!indexed || first!=lo || last!=hi) {
    index->unlink(*this);
    lo=first;
    hi=last;
    indexed=true;
    visitCells(lo,hi,[&](auto key) { index->cells[key].push_back(this); });
    }
  pose=transform;
  // Never drop a platform merely because its origin or one corner left a cell.
  const bool wanted=index->installed && lo.x<=index->hi.x && lo.z<=index->hi.z &&
                    hi.x>=index->lo.x && hi.z>=index->lo.z;
  if(wanted==bool(body)) {
    if(body) body->setObjMatrix(pose);
    return;
    }
  auto change=[&] {
    if(wanted) create();
    else body.reset();
    };
  if(index->queue) index->queue->commitCollision(change);
  else change();
  }

void TerrainObjects::publish(ChunkId first,ChunkId last,const std::function<void()>& commit) {
  if(queue)
    queue->commitCollision([&]{ publishBatch(first,last,commit); });
  else
    publishBatch(first,last,commit);
  }

void TerrainObjects::publishBatch(ChunkId first,ChunkId last,const std::function<void()>& commit) {
  const auto started=LoadProbe::now();
  // Visit only populated cells on either side of the change, including the
  // unbounded bootstrap window. Keep stable creation and removal order.
  std::vector<Entry*> entering,leaving;
  auto collect=[&](ChunkId a,ChunkId b,ChunkId skipLo,ChunkId skipHi,bool enteringWindow) {
    auto& out=enteringWindow ? entering : leaving;
    visitChanges(cells,a,b,installed,skipLo,skipHi,[&](int32_t x,int32_t z,const auto& row) {
      for(auto* entry:row) {
        // A wide placement may touch several changed cells. Only its first
        // overlap owns the transition, and a retained corner keeps it alive.
        if(x!=std::max(a.x,entry->lo.x) || z!=std::max(a.z,entry->lo.z))
          continue;
        if(enteringWindow ? !entry->body :
           entry->hi.x<first.x || entry->lo.x>last.x || entry->hi.z<first.z || entry->lo.z>last.z)
          out.push_back(entry);
        }
      });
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
