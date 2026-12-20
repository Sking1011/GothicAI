#pragma once

#include <Tempest/Matrix4x4>

#include "asset/modeltypes.h"

#include <atomic>
#include <memory>
#include <mutex>
#include <vector>

#include "animation.h"
#include "skeletonprofile.h"

class Skeleton final {
  public:
    size_t probeCpuBytes() const;

    Skeleton(const asset::ModelHierarchy& src, const Animation* anim, std::string_view name);

    struct Node final {
      size_t             parent=size_t(-1);
      Tempest::Matrix4x4 tr;
      std::string        name;
      };

    bool                            ordered=true;
    bool                            nodesAffine=true;
    std::vector<Node>               nodes;
    std::vector<size_t>             rootNodes;
    std::vector<Tempest::Matrix4x4> tr;
    Tempest::Vec3                   rootTr={};

    size_t                          BIP01_HEAD = size_t(-1);

    Tempest::Vec3                   bbox[2]   ={};
    Tempest::Vec3                   bboxCol[2]={};

    size_t                          findNode(std::string_view name, size_t def=size_t(-1)) const;
    size_t                          findRole(BoneRole role, size_t def=size_t(-1)) const;
    const SkeletonProfile&          skeletonProfile() const { return profile; }
    size_t                          findRootNode() const;

    std::string_view                name() const { return fileName; }
    const Animation::Sequence*      sequence(std::string_view name) const;
    const Animation*                animation() const { return anim; }
    std::string_view                defaultMesh() const;

    float                           colisionHeight() const;

    struct RigCacheSlot final {
      mutable std::atomic<bool>           ready{false};
      mutable std::mutex                  mutex;
      mutable std::shared_ptr<const void> data;
      mutable size_t                      bytes = 0;

      RigCacheSlot() = default;
      RigCacheSlot(const RigCacheSlot&) {}
      RigCacheSlot& operator=(const RigCacheSlot& other) {
        if(this != &other) {
          std::lock_guard<std::mutex> lock(mutex);
          data.reset();
          bytes = 0;
          ready.store(false, std::memory_order_release);
          }
        return *this;
        }
      RigCacheSlot(RigCacheSlot&& other) noexcept {
        std::lock_guard<std::mutex> lock(other.mutex);
        data  = std::move(other.data);
        bytes = other.bytes;
        ready.store(other.ready.load(std::memory_order_relaxed), std::memory_order_relaxed);
        other.bytes = 0;
        other.ready.store(false, std::memory_order_relaxed);
        }
      RigCacheSlot& operator=(RigCacheSlot&& other) noexcept {
        if(this != &other) {
          std::scoped_lock lock(mutex, other.mutex);
          data  = std::move(other.data);
          bytes = other.bytes;
          ready.store(other.ready.load(std::memory_order_relaxed), std::memory_order_relaxed);
          other.bytes = 0;
          other.ready.store(false, std::memory_order_relaxed);
          }
        return *this;
        }

      template<class T, class Fn>
      std::shared_ptr<const T> getOrBuild(Fn&& build) const {
        if(ready.load(std::memory_order_acquire))
          return std::static_pointer_cast<const T>(data);
        std::lock_guard<std::mutex> lock(mutex);
        if(!ready.load(std::memory_order_relaxed)) {
          size_t builtBytes = 0;
          auto   built      = build(builtBytes);
          data  = std::move(built);
          bytes = builtBytes;
          ready.store(true, std::memory_order_release);
          }
        return std::static_pointer_cast<const T>(data);
        }

      size_t cachedBytes() const {
        return ready.load(std::memory_order_acquire) ? bytes : 0;
        }
      };

    const RigCacheSlot&             reachRigCache() const { return reachRigSlot; }
    const RigCacheSlot&             footIkRigCache() const { return footIkRigSlot; }
    const RigCacheSlot&             aimWalkRigCache() const { return aimWalkRigSlot; }
    const RigCacheSlot&             bowDrawRigCache() const { return bowDrawRigSlot; }
    const RigCacheSlot&             gazeRigCache() const { return gazeRigSlot; }
    const RigCacheSlot&             flinchRigCache() const { return flinchRigSlot; }
    const RigCacheSlot&             leanRigCache() const { return leanRigSlot; }
    const RigCacheSlot&             aimRigCache() const { return aimRigSlot; }
    const RigCacheSlot&             quiverHandRigCache() const { return quiverHandRigSlot; }

    void                            debug() const;

  private:
    std::string      fileName;
    const Animation* anim=nullptr;
    SkeletonProfile  profile;
    RigCacheSlot     reachRigSlot;
    RigCacheSlot     footIkRigSlot;
    RigCacheSlot     aimWalkRigSlot;
    RigCacheSlot     bowDrawRigSlot;
    RigCacheSlot     gazeRigSlot;
    RigCacheSlot     flinchRigSlot;
    RigCacheSlot     leanRigSlot;
    RigCacheSlot     aimRigSlot;
    RigCacheSlot     quiverHandRigSlot;

    void mkSkeleton();
    void mkSkeleton(const Tempest::Matrix4x4& mt,size_t parent);
  };
