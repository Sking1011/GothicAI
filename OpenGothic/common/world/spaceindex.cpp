#include "spaceindex.h"

#include "world/objects/placedobject.h"

void BaseSpaceIndex::clear() {
  arr.clear();
  index.clear();
  dynamic.clear();
  ++ver;
  }

void BaseSpaceIndex::invalidate() {
  index.clear();
  dynamic.clear();
  ++ver;
  }

void BaseSpaceIndex::add(PlacedObject* v) {
  arr.push_back(v);
  index.reserve(arr.size());
  index.clear();
  dynamic.clear();
  ++ver;
  }

void BaseSpaceIndex::del(PlacedObject* v) {
  for(size_t i=0;i<arr.size();++i) {
    if(arr[i]==v) {
      arr[i] = arr.back();
      arr.pop_back();
      index.clear();
      dynamic.clear();
      ++ver;
      return;
      }
    }
  }

bool BaseSpaceIndex::hasObject(const PlacedObject* v) const {
  if(v==nullptr)
    return false;
  for(size_t i=0;i<arr.size();++i)
    if(arr[i]==v)
      return true;
  return false;
  }

void BaseSpaceIndex::find(const Tempest::Vec3& p, float R, const void* ctx, void (*func)(const void*, PlacedObject*)) {
  if(index.size()==0)
    buildIndex();
  for(auto& i:dynamic)
    (*func)(ctx,i);
  implFind(index.data(),index.size(),0,p,R,ctx,func);
  }

void BaseSpaceIndex::findStatic(const Tempest::Vec3& p, float R, const void* ctx, void (*func)(const void*, PlacedObject*)) {
  if(index.size()==0 && dynamic.size()==0 && !arr.empty())
    buildIndex();
  implFind(index.data(),index.size(),0,p,R,ctx,func);
  }

void BaseSpaceIndex::buildIndex() {
  if(buildProbe!=nullptr)
    ++buildProbe->rebuilds;
  size_t cnt = 0;
  index.resize(arr.size());
  dynamic.clear();
  for(size_t i=0; i<arr.size(); ++i) {
    if(arr[i]->isDynamic()) {
      dynamic.push_back(arr[i]);
      } else {
      index[cnt] = arr[i];
      ++cnt;
      }
    }
  index.resize(cnt);
  buildIndex(index.data(),index.size(),0);
  }

void BaseSpaceIndex::buildIndex(PlacedObject** v, size_t cnt, uint8_t depth) {
  if(cnt<=1)
    return;
  depth%=3;
  const size_t mid = cnt/2;
  partition(v,mid,cnt,depth);
  if(mid>0) {
    // [0..mid)
    buildIndex(v,mid,uint8_t(depth+1u));
    }
  if(mid+1<cnt) {
    // (mid..cnt)
    buildIndex(v+mid+1,cnt-mid-1,uint8_t(depth+1u));
    }
  }

void BaseSpaceIndex::partition(PlacedObject** v, size_t mid, size_t cnt, uint8_t component) {
  switch(component) {
    case 0:
      std::nth_element(v,v+mid,v+cnt,[](const PlacedObject* a, const PlacedObject* b){ return a->position().x < b->position().x; });
      break;
    case 1:
      std::nth_element(v,v+mid,v+cnt,[](const PlacedObject* a, const PlacedObject* b){ return a->position().y < b->position().y; });
      break;
    case 2:
      std::nth_element(v,v+mid,v+cnt,[](const PlacedObject* a, const PlacedObject* b){ return a->position().z < b->position().z; });
      break;
    }
  }

void BaseSpaceIndex::implFind(PlacedObject** v, size_t cnt, uint8_t depth,
                              const Tempest::Vec3& p, float R, const void* ctx, void (*func)(const void*, PlacedObject*)) {
  if(cnt==0)
    return;

  auto mid = cnt/2;
  auto pos = v[mid]->position();
  auto qR  = (R+675.0);//v[mid]->extendedSearchRadius());

  if((pos-p).quadLength()<=qR*qR) {
    func(ctx,v[mid]);
    }

  depth%=3;
  switch(depth) {
    case 0:
      if(p.x-qR<=pos.x)
        implFind(v,mid,uint8_t(depth+1u),p,R, ctx,func);
      if(p.x+qR>=pos.x)
        implFind(v+mid+1,cnt-mid-1,uint8_t(depth+1u),p,R, ctx,func);
      break;
    case 1:
      if(p.y-qR<=pos.y)
        implFind(v,mid,uint8_t(depth+1u),p,R, ctx,func);
      if(p.y+qR>=pos.y)
        implFind(v+mid+1,cnt-mid-1,uint8_t(depth+1u),p,R, ctx,func);
      break;
    case 2:
      if(p.z-qR<=pos.z)
        implFind(v,mid,uint8_t(depth+1u),p,R, ctx,func);
      if(p.z+qR>=pos.z)
        implFind(v+mid+1,cnt-mid-1,uint8_t(depth+1u),p,R, ctx,func);
      break;
    }
  }

static float coordinate(const Tempest::Vec3& v,unsigned axis) {
  return axis==0 ? v.x : axis==1 ? v.y : v.z;
  }

void InteractionIndex::rebuild(std::vector<Bounds> entries) {
  tree=std::move(entries);
  extent=0;
  for(const auto& entry:tree) extent=std::max(extent,entry.radius);
  split(tree,0);
  ready=true;
  }

void InteractionIndex::split(std::span<Bounds> entries,unsigned axis) {
  if(entries.size()<2) return;
  const auto mid=entries.size()/2;
  std::nth_element(entries.begin(),entries.begin()+ptrdiff_t(mid),entries.end(),[axis](const Bounds& a,const Bounds& b) {
    return coordinate(a.center,axis)<coordinate(b.center,axis);
    });
  split(entries.first(mid),(axis+1)%3);
  split(entries.subspan(mid+1),(axis+1)%3);
  }

void InteractionIndex::find(const Tempest::Vec3& p,float radius,const std::function<void(modkit::EntityId)>& visit) const {
  if(ready) query(tree,0,p,radius,visit);
  }

void InteractionIndex::query(std::span<const Bounds> entries,unsigned axis,const Tempest::Vec3& p,float radius,
                             const std::function<void(modkit::EntityId)>& visit) const {
  if(entries.empty()) return;
  const auto mid=entries.size()/2;
  const auto& node=entries[mid];
  const float reach=radius+node.radius;
  if((p-node.center).quadLength()<=reach*reach) visit(node.id);
  const float delta=coordinate(p,axis)-coordinate(node.center,axis);
  if(delta<=radius+extent) query(entries.first(mid),(axis+1)%3,p,radius,visit);
  if(delta>=-radius-extent) query(entries.subspan(mid+1),(axis+1)%3,p,radius,visit);
  }
