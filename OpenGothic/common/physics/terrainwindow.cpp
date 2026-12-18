#include "terrainwindow.h"

#include "physicvbo.h"
#include "terrainqueries.h"
#include "watergrid.h"

#include <algorithm>
#include <condition_variable>
#include <mutex>
#include <stdexcept>
#include <thread>
#include <unordered_map>

namespace {
bool contains(ChunkId lo,ChunkId hi,ChunkId a,ChunkId b) {
  return lo.x<=a.x && lo.z<=a.z && hi.x>=b.x && hi.z>=b.z;
  }

// A slot can survive a turn, but never a session change. Its last reference
// releases the reservation, including reads and builds still being discarded.
struct Block {
  explicit Block(uint32_t id):id(id) {}
  ~Block() {
    if(account) {
      --account->reserved;
      account->reservedBytes-=bytes;
      }
    }
  uint32_t id;
  TerrainWindow::Stats* account=nullptr;
  uint64_t bytes=0;
  std::unique_ptr<CollisionPages::Region> data;
  };

struct Surface {
  std::vector<JPH::Vec3> vertices;
  PhysicVbo mesh{&vertices},water{&vertices},cloth{&vertices};
  std::vector<uint32_t> faces,waterFaces;
  JPH::ShapeRefC shape,waterShape;
  WaterGrid waterGrid;
  };

struct Batch {
  TerrainDemand demand;
  ChunkId lo,hi;
  std::vector<std::shared_ptr<Block>> blocks;
  std::vector<size_t> order;
  std::unique_ptr<Surface> surface;
  uint64_t bytes=0;

  std::shared_ptr<Block> find(uint32_t id) const {
    auto it=std::lower_bound(blocks.begin(),blocks.end(),id,[](const auto& b,uint32_t key) {return b->id<key;});
    return it!=blocks.end() && (*it)->id==id ? *it : nullptr;
    }
  };

// Selection order, never completion order, determines the native triangle
// numbering. Weld shared WCOL vertices before splitting long edges in Jolt.
std::unique_ptr<Surface> assemble(const CollisionPages& pages,const Batch& batch,const PhysicVbo* originalCloth) {
  auto result=std::make_unique<Surface>();
  std::unordered_map<uint32_t,uint32_t> welded;
  std::vector<uint32_t> indices;
  const auto materials=pages.sectorMaterials();
  for(const auto& block:batch.blocks) {
    const auto& region=*block->data;
    const auto& p=region.mesh.polygons;
    for(size_t t=0;t<region.triangles.size();) {
      const auto mid=p.material_indices[t];
      const auto& material=materials[mid];
      const size_t start=t;
      while(t<region.triangles.size() && p.material_indices[t]==mid)
        ++t;
      const bool wet=material.group==asset::MaterialGroup::WATER;
      if(material.disable_collision || (wet && (Resources::isWaterfallMaterial(material.texture) ||
                                               material.name=="OWODWFALL_WATERFALL_01")))
        continue;
      indices.clear();
      for(size_t i=start*3;i<t*3;++i) {
        const auto v=p.vertex_indices[i];
        const auto [it,inserted]=welded.try_emplace(region.vertices[v],uint32_t(result->vertices.size()));
        const auto& point=region.mesh.vertices[v];
        const auto position=CollisionWorld::toMeters({point.x,point.y,point.z});
        if(inserted)
          result->vertices.push_back(position);
        else if(result->vertices[it->second]!=position)
          throw std::runtime_error("inconsistent shared terrain vertex");
        indices.push_back(it->second);
        }
      auto& mesh=wet ? result->water : result->mesh;
      auto& faces=wet ? result->waterFaces : result->faces;
      mesh.addIndex(indices,0,indices.size(),material.group,wet ? nullptr : material.name.c_str());
      faces.insert(faces.end(),region.triangles.data()+start,region.triangles.data()+t);
      }
    }
  // Cloth faces are absent from WCP. Build their rigid fallback from the
  // original extraction, even if cloth is enabled while the job runs.
  if(originalCloth) {
    const float cell=ChunkId::Size*.01f;
    for(uint32_t t=0;t<originalCloth->triangleCount();++t) {
      JPH::Vec3 v[3];
      if(!originalCloth->triangleVertices(t,v))
        throw std::runtime_error("invalid original cloth triangle");
      const auto lo=JPH::Vec3::sMin(v[0],JPH::Vec3::sMin(v[1],v[2]));
      const auto hi=JPH::Vec3::sMax(v[0],JPH::Vec3::sMax(v[1],v[2]));
      if(hi.GetX()<float(batch.lo.x)*cell || hi.GetZ()<float(batch.lo.z)*cell ||
         lo.GetX()>=(float(batch.hi.x)+1)*cell || lo.GetZ()>=(float(batch.hi.z)+1)*cell)
        continue;
      const auto first=uint32_t(result->vertices.size());
      result->vertices.insert(result->vertices.end(),v,v+3);
      result->cloth.addIndex({first,first+2,first+1},0,3,originalCloth->materialId(t));
      }
    if(!result->cloth.isEmpty() && !result->cloth.shape())
      throw std::runtime_error("failed to build cloth fallback");
    }
  result->shape=result->mesh.shape(true);
  result->waterShape=result->water.shape();
  if(result->waterShape)
    result->waterGrid.build(result->water);
  if((!result->shape && !result->faces.empty()) || (!result->waterShape && !result->waterFaces.empty()))
    throw std::runtime_error("failed to build streamed collision surface");
  return result;
  }
}

struct TerrainWindow::Impl {
  TerrainQueries& owner;
  std::shared_ptr<const CollisionPages> pages;
  Limits limits;
  Read read;
  const PhysicVbo* originalCloth;
  std::mutex mutex;
  std::condition_variable changed;
  bool stopping=false,building=false;
  Stats counters;
  std::string failure;
  std::shared_ptr<Batch> active,pending;
  std::vector<std::unique_ptr<Surface>> retired;
  std::thread workers[2];

  Impl(TerrainQueries& owner,std::shared_ptr<const CollisionPages> pages,Limits limits,Read read,const PhysicVbo* originalCloth)
    :owner(owner),pages(std::move(pages)),limits(limits),read(std::move(read)),originalCloth(originalCloth) {
    if(!this->pages || !limits.blocks || !limits.pageBytes)
      throw std::invalid_argument("missing terrain catalogue or budget");
    try {
      for(auto& thread:workers)
        thread=std::thread([this] { work(); });
      }
    catch(...) {
      stop();
      throw;
      }
    }

  ~Impl() { stop(); }

  void stop() {
    {
    std::lock_guard lock(mutex);
    stopping=true;
    pending.reset();
    }
    changed.notify_all();
    for(auto& thread:workers)
      if(thread.joinable())
        thread.join();
    }

  void cancel() {
    if(!pending)
      return;
    if(pending->surface)
      retired.push_back(std::move(pending->surface));
    pending.reset();
    failure.clear();
    ++counters.cancelled;
    changed.notify_all();
    }

  bool fits(const std::vector<uint32_t>& ids) const {
    size_t count=counters.active;
    uint64_t bytes=counters.pageBytes;
    for(auto id:ids) {
      if(active && active->find(id))
        continue;
      const auto size=pages->blocks()[id].bytes;
      if(++count>limits.blocks || size>limits.pageBytes-bytes)
        return false;
      bytes+=size;
      }
    return true;
    }

  void request(const TerrainDemand& target) {
    if(!contains(target.lo,target.hi,target.requiredLo,target.requiredHi) ||
       target.requiredLo.x>target.requiredHi.x || target.requiredLo.z>target.requiredHi.z)
      throw std::invalid_argument("invalid terrain window");
    if(active && active->demand==target) {
      cancel();
      return;
      }
    const auto required=pages->select(target.requiredLo,target.requiredHi);
    auto ids=pages->select(target.lo,target.hi);
    auto next=std::make_shared<Batch>();
    next->demand=target;
    next->lo=target.lo;
    next->hi=target.hi;
    if(!fits(ids)) {
      ids=required;
      next->lo=target.requiredLo;
      next->hi=target.requiredHi;
      }
    // A verified cell may contain only a bridge, a mover or water.
    if(!fits(ids)) {
      cancel();
      pending=std::move(next);
      failure="mandatory terrain exceeds transition budget";
      return;
      }
    for(auto id:ids) {
      auto slot=active ? active->find(id) : nullptr;
      if(!slot && pending && failure.empty())
        slot=pending->find(id);
      next->blocks.push_back(slot ? slot : std::make_shared<Block>(id));
      next->bytes+=pages->blocks()[id].bytes;
      }
    for(bool mandatory:{true,false})
      for(size_t i=0;i<ids.size();++i)
        if(std::binary_search(required.begin(),required.end(),ids[i])==mandatory)
          next->order.push_back(i);
    cancel();
    pending=std::move(next);
    changed.notify_all();
    }

  // All slot ownership transitions happen under mutex. Jobs borrow only a
  // single slot (read) or one complete immutable batch (shape build).
  void work() {
    std::unique_lock lock(mutex);
    while(!stopping) {
      if(!retired.empty()) {
        auto old=std::move(retired.back());
        retired.pop_back();
        lock.unlock();
        old.reset();
        lock.lock();
        continue;
        }
      if(pending && failure.empty() && !pending->surface) {
        bool ready=true;
        std::shared_ptr<Block> job;
        for(auto index:pending->order) {
          const auto& slot=pending->blocks[index];
          if(slot->data)
            continue;
          ready=false;
          if(slot->account)
            continue;
          const auto bytes=pages->blocks()[slot->id].bytes;
          if(counters.reserved>=limits.blocks || bytes>limits.pageBytes-counters.reservedBytes)
            break; // an obsolete worker still holds part of the budget
          slot->account=&counters;
          slot->bytes=bytes;
          ++counters.reserved;
          counters.reservedBytes+=bytes;
          counters.peakBytes=std::max(counters.peakBytes,counters.reservedBytes);
          ++counters.reads;
          job=slot;
          break;
          }
        if(job) {
          lock.unlock();
          std::unique_ptr<CollisionPages::Region> data;
          std::string error;
          try {
            data=std::make_unique<CollisionPages::Region>(read ? read(*pages,job->id) : pages->readBlock(job->id));
            }
          catch(const std::exception& e) { error=e.what(); }
          lock.lock();
          if(!pending || pending->find(job->id)!=job)
            ++counters.discarded;
          else if(!data)
            failure=error.empty() ? "terrain read failed" : error;
          else
            job->data=std::move(data);
          job.reset();
          changed.notify_all();
          continue;
          }
        if(ready && !building) {
          building=true;
          auto batch=pending;
          lock.unlock();
          std::unique_ptr<Surface> surface;
          std::string error;
          try { surface=assemble(*pages,*batch,originalCloth); }
          catch(const std::exception& e) { error=e.what(); }
          lock.lock();
          building=false;
          if(batch!=pending) {
            ++counters.discarded;
            if(surface)
              retired.push_back(std::move(surface));
            }
          else if(!surface)
            failure=error.empty() ? "terrain preparation failed" : error;
          else
            pending->surface=std::move(surface);
          batch.reset();
          changed.notify_all();
          continue;
          }
        }
      changed.wait(lock);
      }
    }
  };

TerrainWindow::TerrainWindow(TerrainQueries& owner,std::shared_ptr<const CollisionPages> pages,Limits limits,Read read,
                             const PhysicVbo* originalCloth)
  :impl(std::make_unique<Impl>(owner,std::move(pages),limits,std::move(read),originalCloth)) {
  }

TerrainWindow::~TerrainWindow() = default;

void TerrainWindow::stop() {
  impl->stop();
  }

TerrainWindow::State TerrainWindow::update(const TerrainDemand& target) {
  auto& s=*impl;
  std::lock_guard lock(s.mutex);
  if(!s.pending && s.active && s.active->demand==target)
    return State::Ready;
  if(!s.pending || s.pending->demand!=target)
    s.request(target);
  if(!s.pending)
    return State::Ready;
  if(!s.failure.empty())
    return State::Failed;
  if(!s.pending->surface || !s.owner.publishingAllowed())
    return State::Loading;
  auto& next=*s.pending->surface;
  try {
    s.owner.publishObjects(s.pending->lo,s.pending->hi,[&] {
      s.owner.replaceSurfaces(next.shape,&next.mesh,next.waterShape,&next.water,&next.cloth);
      });
    }
  catch(const std::exception& e) {
    s.failure=e.what();
    return State::Failed;
    }
  if(s.active) {
    for(const auto& block:s.active->blocks)
      if(!s.pending->find(block->id))
        ++s.counters.evictions;
    s.retired.push_back(std::move(s.active->surface));
    }
  s.active=std::move(s.pending);
  s.counters.active=s.active->blocks.size();
  s.counters.triangles=next.faces.size();
  s.counters.waterTriangles=next.waterFaces.size();
  s.counters.pageBytes=s.active->bytes;
  s.owner.refreshObstacles();
  ++s.counters.installs;
  s.changed.notify_all();
  return State::Ready;
  }

bool TerrainWindow::canAdvance(const TerrainDemand& target) {
  if(update(target)==State::Failed)
    throw std::runtime_error(error());
  return covers(target.requiredLo,target.requiredHi);
  }

bool TerrainWindow::covers(ChunkId lo,ChunkId hi) const {
  const auto& active=impl->active;
  return active && contains(active->lo,active->hi,lo,hi);
  }

bool TerrainWindow::mayHitWater(float x,float z,float minY) const {
  const auto& active=impl->active;
  return active && active->surface->waterShape && active->surface->waterGrid.mayHit(x,z,minY);
  }

uint32_t TerrainWindow::sourceTriangle(uint32_t local,bool water) const {
  const auto& active=impl->active;
  if(!active)
    return uint32_t(-1);
  const auto& ids=water ? active->surface->waterFaces : active->surface->faces;
  return local<ids.size() ? ids[local] : uint32_t(-1);
  }

void TerrainWindow::reset() {
  auto& s=*impl;
  std::lock_guard lock(s.mutex);
  if(!s.owner.publishingAllowed())
    throw std::logic_error("terrain reset during read-only queries");
  s.cancel();
  if(s.active) {
    s.owner.objects()->reset();
    s.owner.replaceSurfaces({},nullptr,{},nullptr,nullptr);
    s.retired.push_back(std::move(s.active->surface));
    s.active.reset();
    s.counters.evictions+=s.counters.active;
    s.counters.active=0;
    s.counters.triangles=0;
    s.counters.waterTriangles=0;
    s.counters.pageBytes=0;
    s.owner.refreshObstacles(true);
    s.changed.notify_all();
    }
  }

TerrainWindow::Stats TerrainWindow::stats() const {
  std::lock_guard lock(impl->mutex);
  auto result=impl->counters;
  result.prepared=impl->pending && impl->pending->surface;
  return result;
  }

std::string TerrainWindow::error() const {
  std::lock_guard lock(impl->mutex);
  return impl->failure;
  }
