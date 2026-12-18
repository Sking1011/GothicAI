#pragma once

#include "physicvbo.h"

#include <algorithm>
#include <cmath>
#include <limits>

struct WaterGrid {
  bool               valid = false;
  float              minX = 0.f, maxX = 0.f, minZ = 0.f, maxZ = 0.f;
  float              invCell = 0.f;
  int32_t            w = 0, h = 0;
  std::vector<float> maxY;

  void build(const PhysicVbo& mesh) {
    const size_t n = mesh.triangleCount();
    if(n==0)
      return;
    float loX = std::numeric_limits<float>::infinity(), hiX = -loX;
    float loZ = std::numeric_limits<float>::infinity(), hiZ = -loZ;
    JPH::Vec3 v[3];
    bool any = false;
    for(size_t i=0; i<n; ++i) {
      if(!mesh.triangleVertices(uint32_t(i),v))
        continue;
      for(int k=0; k<3; ++k) {
        const float x = v[k].GetX()*100.f;
        const float z = v[k].GetZ()*100.f;
        if(!std::isfinite(x) || !std::isfinite(z) || !std::isfinite(v[k].GetY()))
          continue;
        loX = std::min(loX,x); hiX = std::max(hiX,x);
        loZ = std::min(loZ,z); hiZ = std::max(hiZ,z);
        any = true;
        }
      }
    if(!any)
      return;
    minX = loX - 50.f; maxX = hiX + 50.f;
    minZ = loZ - 50.f; maxZ = hiZ + 50.f;
    const float spanX = std::max(maxX - minX, 1.f);
    const float spanZ = std::max(maxZ - minZ, 1.f);
    float cell = 800.f; // 8 m cells
    if(spanX/cell > 512.f || spanZ/cell > 512.f)
      cell = std::max(spanX,spanZ)/512.f;
    invCell = 1.f/cell;
    w = std::max(1, int32_t(std::ceil(spanX*invCell)));
    h = std::max(1, int32_t(std::ceil(spanZ*invCell)));
    maxY.assign(size_t(w)*size_t(h), -std::numeric_limits<float>::infinity());
    for(size_t i=0; i<n; ++i) {
      if(!mesh.triangleVertices(uint32_t(i),v))
        continue;
      const float x0 = std::min({v[0].GetX(),v[1].GetX(),v[2].GetX()})*100.f - 5.f;
      const float x1 = std::max({v[0].GetX(),v[1].GetX(),v[2].GetX()})*100.f + 5.f;
      const float z0 = std::min({v[0].GetZ(),v[1].GetZ(),v[2].GetZ()})*100.f - 5.f;
      const float z1 = std::max({v[0].GetZ(),v[1].GetZ(),v[2].GetZ()})*100.f + 5.f;
      const float y1 = std::max({v[0].GetY(),v[1].GetY(),v[2].GetY()})*100.f + 5.f;
      if(!std::isfinite(x0) || !std::isfinite(x1) || !std::isfinite(z0) || !std::isfinite(z1) || !std::isfinite(y1))
        continue;
      const int32_t ix0 = std::clamp(int32_t(std::floor((x0-minX)*invCell)), 0, w-1);
      const int32_t ix1 = std::clamp(int32_t(std::floor((x1-minX)*invCell)), 0, w-1);
      const int32_t iz0 = std::clamp(int32_t(std::floor((z0-minZ)*invCell)), 0, h-1);
      const int32_t iz1 = std::clamp(int32_t(std::floor((z1-minZ)*invCell)), 0, h-1);
      for(int32_t iz=iz0; iz<=iz1; ++iz) {
        float* row = maxY.data() + size_t(iz)*size_t(w);
        for(int32_t ix=ix0; ix<=ix1; ++ix)
          row[ix] = std::max(row[ix], y1);
        }
      }
    valid = true;
    }

  bool mayHit(float x, float z, float minY) const {
    if(!valid)
      return true;
    if(x<minX || x>maxX || z<minZ || z>maxZ)
      return false;
    const int32_t ix = std::clamp(int32_t(std::floor((x-minX)*invCell)), 0, w-1);
    const int32_t iz = std::clamp(int32_t(std::floor((z-minZ)*invCell)), 0, h-1);
    return maxY[size_t(iz)*size_t(w)+size_t(ix)] >= minY;
    }
  };
