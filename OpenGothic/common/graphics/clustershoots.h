#pragma once

#include <Tempest/CommandBuffer>
#include <Tempest/StorageBuffer>

#include <array>
#include <cstdint>
#include <vector>

// Only assets with a shoot companion consume slots. The ID in a draw is
// independent of the streaming slot that currently holds the contour.
class ClusterShoots {
  public:
    uint32_t add(std::vector<uint32_t>&& data);
    void remove(uint32_t slot);
    void resetDevice();
    void prepare(uint8_t fId, uint64_t frame);
    bool active() const { return !data.isEmpty(); }
    bool hasFields() const { return fields; } // can a ray-traced field reach the voxel queue
    const Tempest::StorageBuffer& buffer() const { return data; }
    const Tempest::StorageBuffer& budget() const { return sunBudget; } // useContours is the first word
    const Tempest::StorageBuffer& voxelStats() const { return raster; }
    void beginVoxelStats(Tempest::Encoder<Tempest::CommandBuffer>& cmd, uint8_t fId);
    void endVoxelStats(Tempest::Encoder<Tempest::CommandBuffer>& cmd, uint8_t fId, uint64_t frame);
    void begin(Tempest::Encoder<Tempest::CommandBuffer>& cmd, uint32_t capacity, bool shadow);
    void order(Tempest::Encoder<Tempest::CommandBuffer>& cmd, bool shadow,
               const Tempest::StorageBuffer& counts, const Tempest::StorageBuffer& queue);
    void bind(Tempest::Encoder<Tempest::CommandBuffer>& cmd, const Tempest::StorageBuffer& meta,
              const Tempest::StorageBuffer& poses) const;
    void expand(Tempest::Encoder<Tempest::CommandBuffer>& cmd, bool shadow, bool emit);

  private:
    struct Sample {
      Tempest::StorageBuffer read;
      uint64_t frame = 0;
      };
    std::array<std::vector<uint32_t>,32> slots;
    Tempest::StorageBuffer data, jobs, indirect, zero, sunBudget;
    std::array<std::array<Sample,2>,3> samples;
    Tempest::StorageBuffer raster, rasterZero;
    std::array<Sample,3> rasterSamples;
    uint64_t sampleFrame = 0;
    uint32_t sampleIndex = 0;
    bool dirty = false;
    bool fields = false;
  };
