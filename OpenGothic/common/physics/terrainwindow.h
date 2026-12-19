#pragma once

#include "worldcollisionpages.h"

#include <functional>
#include <memory>
#include <string>

class TerrainQueries;
class PhysicVbo;

struct TerrainDemand {
  ChunkId requiredLo, requiredHi;
  ChunkId lo, hi; // includes prefetch
  bool operator==(const TerrainDemand&) const = default;
  };

// Single writer between solver steps. Readers only see the last committed surface.
class TerrainWindow final {
  public:
    struct Limits {
      size_t blocks;
      uint64_t pageBytes;
      };
    struct Stats {
      size_t active=0, triangles=0, reserved=0;
      size_t waterTriangles=0;
      uint64_t pageBytes=0, reservedBytes=0, peakBytes=0;
      uint64_t reads=0, installs=0, evictions=0, cancelled=0, discarded=0;
      uint64_t bytesRead=0, decodedBytes=0, surfaceBytes=0, peakSurfaceBytes=0;
      size_t   stalls=0, pendingMax=0;
      bool prepared=false;
      };
    enum class State { Loading, Ready, Failed };
    using Read = std::function<CollisionPages::Region(const CollisionPages&,uint32_t)>;

    TerrainWindow(TerrainQueries& owner,std::shared_ptr<const CollisionPages> pages,Limits limits,Read read,
                  const PhysicVbo* originalCloth);
    ~TerrainWindow();
    // Start the same read without replacing the active surface during a cast.
    void prepare(const TerrainDemand& demand);
    void cancelPreparation();
    State update(const TerrainDemand& demand);
    // Initial placement and explicit benchmark jumps, never a walking step.
    void prime(const TerrainDemand& demand);
    // At a step boundary, keep the previous pose if this returns false.
    bool canAdvance(const TerrainDemand& demand);
    uint64_t installs() const; // Published on the game thread only.
    bool covers(ChunkId lo,ChunkId hi) const;
    uint32_t sourceTriangle(uint32_t local,bool water) const;
    bool mayHitWater(float x,float z,float minY) const;
    void reset();
    Stats stats() const;
    std::string error() const;

  private:
    friend class DynamicWorld;
    void stop();
    struct Impl;
    std::unique_ptr<Impl> impl;
  };
