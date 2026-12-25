#pragma once

#include "graphics/mesh/clustervoxels.h"
#include "graphics/mesh/shootdata.h"

#include <meshoptimizer.h>

#include <algorithm>
#include <map>
#include <numeric>

namespace ShootTemplates {

using ClusterLod::Point;

struct Template {
  Point    center, half;
  uint32_t firstGroup = 0, groupCount = 0;
  };

struct Placement : Template {
  std::array<float,12>     transform;
  uint32_t                 skin = 0, openness = 0;
  ClusterLod::Sphere       bounds{};
  std::vector<uint32_t>    clusters, fallback; // global contour IDs and their in-page IDs, leader first
  };

struct Data {
  std::vector<Placement>                                  placements;
  std::vector<std::array<uint32_t,ShootData::GroupWords>> groups;
  std::vector<uint32_t>                                   payload;
  };

struct Box {
  Point lo = {INFINITY,INFINITY,INFINITY};
  Point hi = {-INFINITY,-INFINITY,-INFINITY};

  void include(const Point& p) {
    for(size_t k=0; k<3; ++k) {
      lo[k] = std::min(lo[k],p[k]);
      hi[k] = std::max(hi[k],p[k]);
      }
    }

  void finish(Point& center, Point& half) const {
    for(size_t k=0; k<3; ++k) {
      center[k] = std::midpoint(lo[k],hi[k]);
      half[k] = std::max(center[k]-lo[k],hi[k]-center[k]);
      }
    }
  };

inline uint32_t octNormal(const Point& n) {
  const float length = std::abs(n[0])+std::abs(n[1])+std::abs(n[2]);
  if(!(length>0) || !std::isfinite(length))
    throw std::runtime_error("Invalid shoot normal");
  const auto pack = [&](float a, float b) {
    const float v = n[2]<0 ? std::copysign(1.f-std::abs(b)/length,a) : a/length;
    return uint32_t(uint16_t(meshopt_quantizeSnorm(v,16)));
    };
  return pack(n[0],n[1]) | (pack(n[1],n[0])<<16);
  }

inline Template append(Data& data, const ClusterVoxels::FoliageInstance& instance) {
  const auto vertices = instance.vertices;
  if(vertices.empty() || instance.triangles.empty())
    throw std::runtime_error("Empty shoot template");
  std::vector<uint32_t> indices;
  indices.reserve(3*instance.triangles.size());
  for(const auto& t : instance.triangles)
    for(auto id : t.vertices) {
      if(id>=vertices.size())
        throw std::runtime_error("Invalid shoot vertex index");
      indices.push_back(id);
      }

  constexpr size_t nv = ClusterLod::MaxVertices, nt = ClusterLod::MaxTriangles;
  std::vector<meshopt_Meshlet> meshlets(meshopt_buildMeshletsBound(indices.size(),nv,nt));
  std::vector<uint32_t> ids(indices.size());
  std::vector<uint8_t> local(indices.size());
  meshlets.resize(meshopt_buildMeshlets(meshlets.data(),ids.data(),local.data(),indices.data(),indices.size(),
                                       vertices.front().position.data(),vertices.size(),sizeof(ClusterLod::Vertex),
                                       nv,nt,0.f));
  if(meshlets.empty() || meshlets.size()>ShootData::MaxGroups)
    throw std::runtime_error("Shoot template exceeds the 12-bit meshlet range");
  Template result;
  result.firstGroup = uint32_t(data.groups.size());
  result.groupCount = uint32_t(meshlets.size());
  Box whole;
  size_t triangles = 0;
  auto& words = data.payload;
  for(const auto& m : meshlets) {
    Box box;
    auto& group = data.groups.emplace_back();
    group[3] = uint32_t(words.size()); // relative until tables and fallback lists are complete
    group[7] = m.vertex_count | (m.triangle_count<<8);
    for(uint32_t i=0; i<m.vertex_count; ++i) {
      const auto& v = vertices[ids[m.vertex_offset+i]];
      box.include(v.position);
      for(float x : v.position)
        words.push_back(std::bit_cast<uint32_t>(x));
      words.push_back(octNormal(v.normal));
      words.push_back(uint32_t(meshopt_quantizeHalf(v.uv[0])) | (uint32_t(meshopt_quantizeHalf(v.uv[1]))<<16));
      words.push_back(v.color);
      }
    for(uint32_t i=0; i<m.triangle_count; ++i) {
      const auto* idx = local.data()+m.triangle_offset+i*3;
      words.push_back(uint32_t(idx[0]) | (uint32_t(idx[1])<<8) | (uint32_t(idx[2])<<16));
      }
    triangles += m.triangle_count;
    Point center, half;
    box.finish(center,half);
    for(size_t k=0; k<3; ++k) {
      group[k]   = std::bit_cast<uint32_t>(center[k]);
      group[4+k] = std::bit_cast<uint32_t>(half[k]);
      }
    whole.include(box.lo);
    whole.include(box.hi);
    }
  if(triangles!=instance.triangles.size())
    throw std::runtime_error("Incomplete shoot template");
  whole.finish(result.center,result.half);
  return result;
  }

inline Data build(std::span<const ClusterVoxels::FoliageInstance> instances,
                  std::span<const ClusterLod::Skin> skin) {
  if(instances.empty() || instances.size()>ShootData::MaxPlacements || instances.size()!=skin.size())
    throw std::runtime_error("Invalid shoot placement count");
  Data data;
  data.placements.reserve(instances.size());
  // readInstances keeps one stable vertex array for each distinct source file.
  std::map<const ClusterLod::Vertex*,Template> templates;
  for(size_t i=0; i<instances.size(); ++i) {
    const auto& source = instances[i];
    auto [it,added] = templates.try_emplace(source.vertices.data());
    if(added)
      it->second = append(data,source);
    auto& p = data.placements.emplace_back();
    static_cast<Template&>(p) = it->second;
    p.transform = source.transform;
    p.skin = uint32_t(skin[i].first) | (uint32_t(skin[i].second)<<12) | (uint32_t(skin[i].weight)<<24);
    p.openness = source.openness;
    }
  return data;
  }

inline void write(const std::filesystem::path& clod, uint32_t clusters, uint32_t bones, const Data& data,
                  std::span<const uint16_t> motionErrors = {}) {
  if(!motionErrors.empty() && motionErrors.size()!=data.placements.size())
    throw std::runtime_error("Crown motion table does not match placements");
  const auto placements = uint32_t(data.placements.size());
  const auto groups = uint32_t(data.groups.size());
  const auto p0 = ShootData::HeaderWords+clusters;
  const auto g0 = p0+ShootData::PlacementWords*placements;
  const auto fallback = g0+ShootData::GroupWords*groups;
  if(uint64_t(clusters)+uint64_t(placements)*ShootData::PlacementWords+uint64_t(groups)*ShootData::GroupWords+
     ShootData::HeaderWords+data.payload.size()>=ShootData::MaxWords)
    throw std::runtime_error("Shoot template buffer too large");
  std::vector<uint32_t> w = {ShootData::Magic,ShootData::Version,0,clusters,placements,p0,groups,g0};
  w.reserve(fallback+clusters+data.payload.size()+1);
  w.resize(fallback);
  for(uint32_t i=0; i<placements; ++i) {
    const auto& p = data.placements[i];
    if(p.clusters.empty() || p.clusters.size()!=p.fallback.size())
      throw std::runtime_error("Missing shoot contour");
    for(size_t j=0; j<p.clusters.size(); ++j) {
      const auto id = p.clusters[j];
      if(id>=clusters || w[ShootData::HeaderWords+id]!=0)
        throw std::runtime_error("Invalid or repeated contour cluster");
      w[ShootData::HeaderWords+id] = (i+1u) | (j==0 ? ShootData::Leader : 0u);
      }
    auto* dst = w.data()+p0+i*ShootData::PlacementWords;
    for(size_t k=0; k<12; ++k)
      dst[k] = std::bit_cast<uint32_t>(p.transform[k]);
    dst[12] = p.skin;
    dst[13] = p.openness;
    if(!motionErrors.empty())
      dst[13] |= ShootData::CrownTag | (uint32_t(motionErrors[i])<<8);
    dst[14] = p.firstGroup;
    dst[15] = p.groupCount;
    for(size_t k=0; k<3; ++k) {
      dst[16+k] = std::bit_cast<uint32_t>(p.center[k]);
      dst[20+k] = std::bit_cast<uint32_t>(p.half[k]);
      dst[24+k] = std::bit_cast<uint32_t>(p.bounds.center[k]);
      }
    dst[19] = uint32_t(p.fallback.size());
    dst[23] = uint32_t(w.size());
    dst[27] = std::bit_cast<uint32_t>(p.bounds.radius);
    w.insert(w.end(),p.fallback.begin(),p.fallback.end());
    }
  for(uint32_t i=0; i<groups; ++i) {
    auto g = data.groups[i];
    g[3] += uint32_t(w.size());
    std::copy(g.begin(),g.end(),w.begin()+g0+i*ShootData::GroupWords);
    }
  w.insert(w.end(),data.payload.begin(),data.payload.end());
  ShootData::write(clod,w,clusters,bones);
  }

}
