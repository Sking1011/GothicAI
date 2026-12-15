#pragma once

#include "shoottemplates.h"

#include <algorithm>
#include <cmath>
#include <stdexcept>

namespace ShootTemplates {

// One transition and one culling envelope per placement. A contour may span
// several meshlets, but only its leader schedules the detailed geometry.
inline std::vector<uint32_t> prepareContours(Data& data, ClusterLod::Graph& graph,
                                            std::span<const ClusterLod::Skin> skin,
                                            std::span<const uint8_t> locks,
                                            std::span<const ClusterPages::TreeBone> bones) {
  struct ContourBox : Box {
    float wind = 0;
    bool attached = false;
    };
  std::vector<ContourBox> boxes(data.placements.size());
  for(size_t i=0; i<boxes.size(); ++i) {
    const auto& placement = data.placements[i];
    const auto& m = placement.transform;
    for(size_t a=0; a<3; ++a) {
      float center = m[4*a+3], radius = 0;
      for(size_t b=0; b<3; ++b) {
        center += m[4*a+b]*placement.center[b];
        radius += std::abs(m[4*a+b])*placement.half[b];
        }
      boxes[i].lo[a] = center-radius;
      boxes[i].hi[a] = center+radius;
      }
    }
  std::vector<uint32_t> owner;
  owner.reserve(graph.clusters.size());
  for(auto& c : graph.clusters) {
    owner.push_back(c.material);
    if(c.material==0)
      continue;
    const size_t i = c.material-1;
    if(i>=boxes.size())
      throw std::runtime_error("Contour outside shoot placement list");
    c.material = 1;
    auto& box = boxes[i];
    for(uint32_t k=0; k<c.vertexCount; ++k) {
      const auto id = graph.vertexIndices[c.vertexOffset+k];
      if(graph.skin[id]!=skin[i])
        throw std::runtime_error("Shoot and contour skin mismatch");
      const auto& p = graph.vertices[id].position;
      box.include(p);
      if(locks[id]) {
        for(size_t a=0; a<3; ++a)
          if(std::abs(p[a]-data.placements[i].transform[4*a+3])>0.001f)
            throw std::runtime_error("Shoot and contour attachment mismatch");
        box.attached = true;
        }
      }
    }

  for(size_t i=0; i<boxes.size(); ++i) {
    auto& box = boxes[i];
    if(!box.attached)
      throw std::runtime_error("Shoot without a pinned contour");
    auto& sphere = data.placements[i].bounds;
    for(size_t a=0; a<3; ++a) {
      // Include the rounding envelope of the decoded contour.
      box.lo[a] -= ClusterPages::MinObjectPositionStep;
      box.hi[a] += ClusterPages::MinObjectPositionStep;
      sphere.center[a] = (box.lo[a]+box.hi[a])*0.5f;
      }
    sphere.radius = 0;
    // The joint travel bound is convex in position. Its maximum over the
    // attachment AABB is attained at a corner, including both skin influences.
    for(unsigned k=0; k<8; ++k) {
      Point p;
      for(size_t a=0; a<3; ++a)
        p[a] = (k & (1u<<a)) ? box.hi[a] : box.lo[a];
      const auto& c = sphere.center;
      sphere.radius = std::max(sphere.radius,std::hypot(p[0]-c[0],p[1]-c[1],p[2]-c[2]));
      box.wind = std::max(box.wind,ClusterPages::computeTreeWindTravel(bones,p,skin[i]));
      }
    }
  for(size_t index=0; index<owner.size(); ++index)
    if(owner[index]!=0) {
      const size_t i = owner[index]-1;
      auto& sphere = graph.clusters[index].bounds;
      sphere = data.placements[i].bounds;
      sphere.radius += boxes[i].wind;
      }
  return owner;
  }

inline void collectFallbacks(Data& data, const ClusterPages::Asset& asset, std::span<const uint32_t> owner) {
  struct Location {
    uint32_t page, parent;
    ClusterLod::Sphere bounds;
    };
  std::vector<Location> locations(data.placements.size());
  for(uint32_t page=0; page<asset.pages.size(); ++page) {
    const auto& header = asset.pages[page];
    const auto bytes = std::span(asset.pageBlob).subspan(header.blobOffset,header.byteSize);
    for(uint32_t local=0; local<header.clusterCount; ++local) {
      ClusterPages::DecodedCluster decoded;
      if(!ClusterPages::decodeCluster(bytes,local,decoded))
        throw std::runtime_error("Cannot decode shoot fallback page");
      const auto& c = decoded.meta;
      if(decoded.isVoxel || c.material==0)
        continue;
      const uint32_t id = decoded.globalClusterIndex;
      if(id>=owner.size() || owner[id]==0 || c.material!=1 || c.level!=0 ||
         c.refinedGroup!=ClusterLod::NoGroup || c.parentGroup>=asset.groups.size())
        throw std::runtime_error("Unexpected shoot contour cluster");
      auto& p = data.placements.at(owner[id]-1);
      auto& loc = locations[owner[id]-1];
      if(p.clusters.empty())
        loc = {page,c.parentGroup,c.bounds};
      if(loc.page!=page || loc.parent!=c.parentGroup ||
         loc.bounds.center!=c.bounds.center || loc.bounds.radius!=c.bounds.radius)
        throw std::runtime_error("Shoot split across pages, transitions or culling bounds");
      p.fallback.push_back(local);
      p.clusters.push_back(id);
      }
    }
  }

}
