// Headless contract test, consumer tie-breaking audit, and paired 1k/10k CI
// before/after benchmark for BaseSpaceIndex::buildIndex() std::nth_element
// median selection (zero Gothic II files, zero GPU/window).

#include "commandline.h"
#include "../ai_bridge/npcchests.h"
#include "game/gamesession.h"
#include "gothic.h"
#include "resources.h"
#include "world/focus.h"
#include "world/objects/interactive.h"
#include "world/mechanism.h"
#include "world/objects/item.h"
#include "world/objects/npc.h"
#include "world/objects/placedobject.h"
#include "world/spaceindex.h"
#include "world/world.h"
#include "world/worldobjects.h"
#include "worldchunks.h"

#include <Tempest/Matrix4x4>
#include <Tempest/Vec>

#include <algorithm>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <filesystem>
#include <fstream>
#include <limits>
#include <memory>
#include <new>
#include <random>
#include <stdexcept>
#include <string>
#include <string_view>
#include <unordered_set>
#include <utility>
#include <vector>

namespace fs = std::filesystem;

namespace {

struct AllocTrackerState final {
  bool     active = false;
  uint64_t count  = 0;
  uint64_t bytes  = 0;
  };

thread_local AllocTrackerState g_allocTracker{};

void* trackedMallocNoThrow(std::size_t size) noexcept {
  if(size == 0)
    size = 1;
  void* p = std::malloc(size);
  if(p != nullptr && g_allocTracker.active) {
    ++g_allocTracker.count;
    g_allocTracker.bytes += uint64_t(size);
    }
  return p;
  }

void* trackedMalloc(std::size_t size) {
  void* p = trackedMallocNoThrow(size);
  if(p == nullptr)
    throw std::bad_alloc();
  return p;
  }

void* trackedAlignedMallocNoThrow(std::size_t size, std::align_val_t al) noexcept {
  if(size == 0)
    size = 1;
  const std::size_t align  = std::max(static_cast<std::size_t>(al), sizeof(void*));
  if(size > std::numeric_limits<std::size_t>::max() - align + 1u)
    return nullptr;
  const std::size_t padded = ((size + align - 1u) / align) * align;
#if defined(_WIN32)
  void* p = _aligned_malloc(padded, align);
#else
  void* p = std::aligned_alloc(align, padded);
#endif
  if(p != nullptr && g_allocTracker.active) {
    ++g_allocTracker.count;
    g_allocTracker.bytes += uint64_t(size);
    }
  return p;
  }

void* trackedAlignedMalloc(std::size_t size, std::align_val_t al) {
  void* p = trackedAlignedMallocNoThrow(size, al);
  if(p == nullptr)
    throw std::bad_alloc();
  return p;
  }

void trackedFree(void* ptr) noexcept {
  std::free(ptr);
  }

void trackedAlignedFree(void* ptr) noexcept {
#if defined(_WIN32)
  _aligned_free(ptr);
#else
  std::free(ptr);
#endif
  }

struct ScopedAllocCounter final {
  uint64_t& outCount;
  uint64_t& outBytes;

  ScopedAllocCounter(uint64_t& countDst, uint64_t& bytesDst) noexcept
    : outCount(countDst), outBytes(bytesDst) {
    g_allocTracker.count  = 0;
    g_allocTracker.bytes  = 0;
    std::atomic_signal_fence(std::memory_order_acq_rel);
    g_allocTracker.active = true;
    }

  ~ScopedAllocCounter() noexcept {
    g_allocTracker.active = false;
    std::atomic_signal_fence(std::memory_order_acq_rel);
    outCount = g_allocTracker.count;
    outBytes = g_allocTracker.bytes;
    }

  ScopedAllocCounter(const ScopedAllocCounter&)            = delete;
  ScopedAllocCounter& operator=(const ScopedAllocCounter&) = delete;
  };

} // namespace

void* operator new(std::size_t size) { return trackedMalloc(size); }
void* operator new[](std::size_t size) { return trackedMalloc(size); }
void* operator new(std::size_t size, const std::nothrow_t&) noexcept { return trackedMallocNoThrow(size); }
void* operator new[](std::size_t size, const std::nothrow_t&) noexcept { return trackedMallocNoThrow(size); }
void* operator new(std::size_t size, std::align_val_t al) { return trackedAlignedMalloc(size, al); }
void* operator new[](std::size_t size, std::align_val_t al) { return trackedAlignedMalloc(size, al); }
void* operator new(std::size_t size, std::align_val_t al, const std::nothrow_t&) noexcept {
  return trackedAlignedMallocNoThrow(size, al);
  }
void* operator new[](std::size_t size, std::align_val_t al, const std::nothrow_t&) noexcept {
  return trackedAlignedMallocNoThrow(size, al);
  }

void operator delete(void* ptr) noexcept { trackedFree(ptr); }
void operator delete[](void* ptr) noexcept { trackedFree(ptr); }
void operator delete(void* ptr, std::size_t) noexcept { trackedFree(ptr); }
void operator delete[](void* ptr, std::size_t) noexcept { trackedFree(ptr); }
void operator delete(void* ptr, const std::nothrow_t&) noexcept { trackedFree(ptr); }
void operator delete[](void* ptr, const std::nothrow_t&) noexcept { trackedFree(ptr); }
void operator delete(void* ptr, std::align_val_t) noexcept { trackedAlignedFree(ptr); }
void operator delete[](void* ptr, std::align_val_t) noexcept { trackedAlignedFree(ptr); }
void operator delete(void* ptr, std::size_t, std::align_val_t) noexcept { trackedAlignedFree(ptr); }
void operator delete[](void* ptr, std::size_t, std::align_val_t) noexcept { trackedAlignedFree(ptr); }
void operator delete(void* ptr, std::align_val_t, const std::nothrow_t&) noexcept { trackedAlignedFree(ptr); }
void operator delete[](void* ptr, std::align_val_t, const std::nothrow_t&) noexcept { trackedAlignedFree(ptr); }

struct SpaceIndexContract final {
  using BuildProbe = BaseSpaceIndex::BuildProbe;

  struct BuildProbeGuard final {
    BuildProbe  probe{};
    BuildProbe* prev = nullptr;

    BuildProbeGuard() noexcept : prev(BaseSpaceIndex::buildProbe) {
      BaseSpaceIndex::buildProbe = &probe;
      }
    ~BuildProbeGuard() noexcept {
      BaseSpaceIndex::buildProbe = prev;
      }
    BuildProbeGuard(const BuildProbeGuard&)            = delete;
    BuildProbeGuard& operator=(const BuildProbeGuard&) = delete;
    };

  static const std::vector<PlacedObject*>& arr(const BaseSpaceIndex& s) noexcept { return s.arr; }
  static std::vector<PlacedObject*>&       arr(BaseSpaceIndex& s) noexcept { return s.arr; }
  static const std::vector<PlacedObject*>& index(const BaseSpaceIndex& s) noexcept { return s.index; }
  static std::vector<PlacedObject*>&       index(BaseSpaceIndex& s) noexcept { return s.index; }
  static const std::vector<PlacedObject*>& dynamic(const BaseSpaceIndex& s) noexcept { return s.dynamic; }
  static std::vector<PlacedObject*>&       dynamic(BaseSpaceIndex& s) noexcept { return s.dynamic; }
  static uint64_t                 ver(const BaseSpaceIndex& s) noexcept { return s.ver; }

  static void buildIndex(BaseSpaceIndex& s) { s.buildIndex(); }
  static void buildIndex(BaseSpaceIndex& s, PlacedObject** v, size_t cnt, uint8_t depth) {
    s.buildIndex(v, cnt, depth);
    }
  static void find(BaseSpaceIndex& s,
                   const Tempest::Vec3& p,
                   float R,
                   const void* ctx,
                   void (*func)(const void*, PlacedObject*)) {
    s.find(p, R, ctx, func);
    }
  static void findStatic(BaseSpaceIndex& s,
                         const Tempest::Vec3& p,
                         float R,
                         const void* ctx,
                         void (*func)(const void*, PlacedObject*)) {
    s.findStatic(p, R, ctx, func);
    }

  static void restoreAtSlot(BaseSpaceIndex& s, PlacedObject* v, size_t slot) {
    s.arr.push_back(v);
    const size_t backSlot = s.arr.size() - 1;
    if(slot < backSlot)
      std::swap(s.arr[slot], s.arr[backSlot]);
    s.index.clear();
    s.dynamic.clear();
    ++s.ver;
    }

  // Exact pre-change std::sort recursive KD-tree logic (`depth % 3`, `mid = cnt / 2`, `[0..mid)`, `(mid..cnt)`).
  static void baselineSortSubtree(PlacedObject** v, size_t cnt, uint8_t depth) {
    if(cnt <= 1)
      return;
    depth = uint8_t(depth % 3u);
    switch(depth) {
      case 0:
        std::sort(v, v + cnt, [](const PlacedObject* a, const PlacedObject* b) { return a->position().x < b->position().x; });
        break;
      case 1:
        std::sort(v, v + cnt, [](const PlacedObject* a, const PlacedObject* b) { return a->position().y < b->position().y; });
        break;
      default:
        std::sort(v, v + cnt, [](const PlacedObject* a, const PlacedObject* b) { return a->position().z < b->position().z; });
        break;
      }
    const size_t mid = cnt / 2;
    if(mid > 0)
      baselineSortSubtree(v, mid, uint8_t(depth + 1u));
    if(mid + 1 < cnt)
      baselineSortSubtree(v + mid + 1, cnt - mid - 1, uint8_t(depth + 1u));
    }

  static void baselineSortSubtreeInstrumented(PlacedObject** v, size_t cnt, uint8_t depth, uint64_t& cmpCount) {
    if(cnt <= 1)
      return;
    depth = uint8_t(depth % 3u);
    auto cmp = [&](const PlacedObject* a, const PlacedObject* b) -> bool {
      ++cmpCount;
      switch(depth) {
        case 0: return a->position().x < b->position().x;
        case 1: return a->position().y < b->position().y;
        default: return a->position().z < b->position().z;
        }
      };
    std::sort(v, v + cnt, cmp);
    const size_t mid = cnt / 2;
    if(mid > 0)
      baselineSortSubtreeInstrumented(v, mid, uint8_t(depth + 1u), cmpCount);
    if(mid + 1 < cnt)
      baselineSortSubtreeInstrumented(v + mid + 1, cnt - mid - 1, uint8_t(depth + 1u), cmpCount);
    }

#if defined(__GNUC__) || defined(__clang__)
  [[gnu::noinline]]
#endif
  static void baselineBuildIndex(BaseSpaceIndex& s) {
    if(BaseSpaceIndex::buildProbe != nullptr)
      ++BaseSpaceIndex::buildProbe->rebuilds;
    size_t cnt = 0;
    s.index.resize(s.arr.size());
    s.dynamic.clear();
    for(size_t i = 0; i < s.arr.size(); ++i) {
      if(s.arr[i]->isDynamic()) {
        s.dynamic.push_back(s.arr[i]);
        } else {
        s.index[cnt] = s.arr[i];
        ++cnt;
        }
      }
    s.index.resize(cnt);
    baselineSortSubtree(s.index.data(), s.index.size(), 0);
    }

#if defined(__GNUC__) || defined(__clang__)
  [[gnu::noinline]]
#endif
  static void baselineFind(BaseSpaceIndex& s,
                           const Tempest::Vec3& p,
                           float R,
                           const void* ctx,
                           void (*func)(const void*, PlacedObject*)) {
    if(s.index.size() == 0)
      baselineBuildIndex(s);
    for(auto& i : s.dynamic)
      (*func)(ctx, i);
    s.implFind(s.index.data(), s.index.size(), 0, p, R, ctx, func);
    }

#if defined(__GNUC__) || defined(__clang__)
  [[gnu::noinline]]
#endif
  static void baselineFindStatic(BaseSpaceIndex& s,
                                 const Tempest::Vec3& p,
                                 float R,
                                 const void* ctx,
                                 void (*func)(const void*, PlacedObject*)) {
    if(s.index.size() == 0 && s.dynamic.size() == 0 && !s.arr.empty())
      baselineBuildIndex(s);
    s.implFind(s.index.data(), s.index.size(), 0, p, R, ctx, func);
    }

  static void optimizedNthSubtreeInstrumented(PlacedObject** v, size_t cnt, uint8_t depth, uint64_t& cmpCount) {
    if(cnt <= 1)
      return;
    depth = uint8_t(depth % 3u);
    const size_t mid = cnt / 2;
    auto cmp = [&](const PlacedObject* a, const PlacedObject* b) -> bool {
      ++cmpCount;
      switch(depth) {
        case 0: return a->position().x < b->position().x;
        case 1: return a->position().y < b->position().y;
        default: return a->position().z < b->position().z;
        }
      };
    std::nth_element(v, v + mid, v + cnt, cmp);
    if(mid > 0)
      optimizedNthSubtreeInstrumented(v, mid, uint8_t(depth + 1u), cmpCount);
    if(mid + 1 < cnt)
      optimizedNthSubtreeInstrumented(v + mid + 1, cnt - mid - 1, uint8_t(depth + 1u), cmpCount);
    }
  };

namespace {

using Clock = std::chrono::steady_clock;

#if defined(__x86_64__) && defined(__LP64__)
static_assert(sizeof(BaseSpaceIndex) == 80, "BaseSpaceIndex size must remain 80 bytes on x86_64 LP64");
static_assert(sizeof(PlacedObject) == 256, "PlacedObject size must remain 256 bytes on x86_64 LP64");
static_assert(sizeof(Item) == 680, "Item size must remain 680 bytes on x86_64 LP64");
#endif
static_assert(sizeof(Item) > sizeof(PlacedObject), "Item must extend PlacedObject");
static_assert(sizeof(Interactive) > sizeof(PlacedObject), "Interactive must extend PlacedObject");
static_assert(sizeof(BaseSpaceIndex) == 3 * sizeof(std::vector<PlacedObject*>) + sizeof(uint64_t),
              "BaseSpaceIndex must not gain extra member fields");

volatile uint64_t benchCountSink = 0;

int failCount = 0;

void expect(bool cond, const char* what, int line) {
  if(!cond) {
    std::fprintf(stderr, "FAIL line %d: %s\n", line, what);
    ++failCount;
    }
  }

#define CHECK(expr) expect(bool(expr), #expr, __LINE__)

struct TempDirGuard final {
  fs::path path;
  ~TempDirGuard() {
    std::error_code ec;
    fs::remove_all(path, ec);
    }
  };

class TestSpaceIndex final : public BaseSpaceIndex {
  public:
    using BaseSpaceIndex::BaseSpaceIndex;

    void add(PlacedObject* v) { BaseSpaceIndex::add(v); }
    void del(PlacedObject* v) { BaseSpaceIndex::del(v); }
    bool hasObject(const PlacedObject* v) const { return BaseSpaceIndex::hasObject(v); }

    template<class Func>
    void find(const Tempest::Vec3& p, float R, const Func& f) {
      BaseSpaceIndex::find(p, R, &f, [](const void* ctx, PlacedObject* v) {
        const auto& fn = *reinterpret_cast<const Func*>(ctx);
        fn(*v);
        });
      }

    template<class Func>
    void findStatic(const Tempest::Vec3& p, float R, const Func& f) {
      BaseSpaceIndex::findStatic(p, R, &f, [](const void* ctx, PlacedObject* v) {
        const auto& fn = *reinterpret_cast<const Func*>(ctx);
        fn(*v);
        });
      }

    template<class Func>
    void baselineFind(const Tempest::Vec3& p, float R, const Func& f) {
      SpaceIndexContract::baselineFind(*this, p, R, &f, [](const void* ctx, PlacedObject* v) {
        const auto& fn = *reinterpret_cast<const Func*>(ctx);
        fn(*v);
        });
      }

    template<class Func>
    void baselineFindStatic(const Tempest::Vec3& p, float R, const Func& f) {
      SpaceIndexContract::baselineFindStatic(*this, p, R, &f, [](const void* ctx, PlacedObject* v) {
        const auto& fn = *reinterpret_cast<const Func*>(ctx);
        fn(*v);
        });
      }
  };

class TestVob final : public PlacedObject {
  public:
    bool dynamicFlag = false;

    TestVob(World& owner, float x, float y, float z, bool dyn = false)
      : PlacedObject(owner), dynamicFlag(dyn) {
      setPos(x, y, z);
      }

    void setPos(float x, float y, float z) {
      auto m = Tempest::Matrix4x4::mkIdentity();
      m.translate(x, y, z);
      setGlobalTransform(m);
      }

    bool isDynamic() const override { return dynamicFlag; }
  };

float axisCoord(const Tempest::Vec3& v, uint8_t depth) noexcept {
  switch(depth % 3u) {
    case 0: return v.x;
    case 1: return v.y;
    default: return v.z;
    }
  }

void checkKdTreeInvariantRec(const std::vector<PlacedObject*>& tree, size_t lo, size_t cnt, uint8_t depth) {
  if(cnt <= 1)
    return;
  depth = uint8_t(depth % 3u);
  const size_t mid      = cnt / 2;
  const float  pivotVal = axisCoord(tree[lo + mid]->position(), depth);
  for(size_t i = 0; i < mid; ++i)
    CHECK(axisCoord(tree[lo + i]->position(), depth) <= pivotVal);
  for(size_t i = mid + 1; i < cnt; ++i)
    CHECK(axisCoord(tree[lo + i]->position(), depth) >= pivotVal);
  if(mid > 0)
    checkKdTreeInvariantRec(tree, lo, mid, uint8_t(depth + 1u));
  if(mid + 1 < cnt)
    checkKdTreeInvariantRec(tree, lo + mid + 1, cnt - mid - 1, uint8_t(depth + 1u));
  }

void verifyKdTreeInvariant(const BaseSpaceIndex& s) {
  const auto& tree = SpaceIndexContract::index(s);
  checkKdTreeInvariantRec(tree, 0, tree.size(), 0);
  }

std::vector<PlacedObject*> collectOptimizedFind(TestSpaceIndex& s, const Tempest::Vec3& p, float R) {
  std::vector<PlacedObject*> out;
  s.find(p, R, [&](PlacedObject& v) { out.push_back(&v); });
  return out;
  }

std::vector<PlacedObject*> collectOptimizedFindStatic(TestSpaceIndex& s, const Tempest::Vec3& p, float R) {
  std::vector<PlacedObject*> out;
  s.findStatic(p, R, [&](PlacedObject& v) { out.push_back(&v); });
  return out;
  }

std::vector<PlacedObject*> collectBaselineFind(TestSpaceIndex& s, const Tempest::Vec3& p, float R) {
  std::vector<PlacedObject*> out;
  s.baselineFind(p, R, [&](PlacedObject& v) { out.push_back(&v); });
  return out;
  }

std::vector<PlacedObject*> collectBaselineFindStatic(TestSpaceIndex& s, const Tempest::Vec3& p, float R) {
  std::vector<PlacedObject*> out;
  s.baselineFindStatic(p, R, [&](PlacedObject& v) { out.push_back(&v); });
  return out;
  }

template<class T>
void checkMultisetEqual(std::vector<T*> a, std::vector<T*> b, const char* label) {
  std::sort(a.begin(), a.end());
  std::sort(b.begin(), b.end());
  if(a != b) {
    std::fprintf(stderr, "Multiset mismatch in %s: lhs=%zu rhs=%zu\n", label, a.size(), b.size());
    CHECK(false);
    }
  }

void checkBothModesEqual(TestSpaceIndex& baseIdx,
                         TestSpaceIndex& optIdx,
                         const Tempest::Vec3& p,
                         float R,
                         const char* label) {
  auto baseAll = collectBaselineFind(baseIdx, p, R);
  auto optAll  = collectOptimizedFind(optIdx, p, R);
  verifyKdTreeInvariant(optIdx);
  checkMultisetEqual(baseAll, optAll, label);

  auto baseStatic = collectBaselineFindStatic(baseIdx, p, R);
  auto optStatic  = collectOptimizedFindStatic(optIdx, p, R);
  verifyKdTreeInvariant(optIdx);
  checkMultisetEqual(baseStatic, optStatic, label);
  }

asset::WorldMesh buildMeadowMesh() {
  asset::WorldMesh mesh;
  mesh.name = "MEADOW.ZEN";

  asset::Material grass{};
  grass.name              = "MEADOW_GRASS";
  grass.group             = asset::MaterialGroup::EARTH;
  grass.color             = asset::Color{76, 118, 62, 255};
  grass.texture           = "DEFAULT.TGA";
  grass.disable_collision = false;
  mesh.materials.push_back(grass);

  constexpr int   N    = 32;
  constexpr float Half = 6400.f;
  constexpr float Step = (2.f * Half) / float(N);

  mesh.vertices.reserve(size_t((N + 1) * (N + 1)));
  mesh.features.reserve(size_t((N + 1) * (N + 1)));

  asset::Vec3 bmin{ 1e9f,  1e9f,  1e9f};
  asset::Vec3 bmax{-1e9f, -1e9f, -1e9f};

  for(int iz = 0; iz <= N; ++iz) {
    for(int ix = 0; ix <= N; ++ix) {
      const float x = -Half + float(ix) * Step;
      const float z = -Half + float(iz) * Step;
      const float y = 40.f * std::sin(x * 0.0007f) * std::cos(z * 0.0007f);
      mesh.vertices.push_back(asset::Vec3{x, y, z});
      bmin.x = std::min(bmin.x, x); bmin.y = std::min(bmin.y, y); bmin.z = std::min(bmin.z, z);
      bmax.x = std::max(bmax.x, x); bmax.y = std::max(bmax.y, y); bmax.z = std::max(bmax.z, z);

      asset::VertexFeature f{};
      f.texture = asset::Vec2{float(ix) * 0.5f, float(iz) * 0.5f};
      f.light   = 0xFFFFFFFFu;
      f.normal  = asset::Vec3{0.f, 1.f, 0.f};
      mesh.features.push_back(f);
      }
    }

  mesh.bbox = asset::Aabb{bmin, bmax};

  const int stride = N + 1;
  for(int iz = 0; iz < N; ++iz) {
    for(int ix = 0; ix < N; ++ix) {
      const uint32_t v00 = uint32_t(iz * stride + ix);
      const uint32_t v10 = uint32_t(iz * stride + ix + 1);
      const uint32_t v01 = uint32_t((iz + 1) * stride + ix);
      const uint32_t v11 = uint32_t((iz + 1) * stride + ix + 1);

      auto addTri = [&](uint32_t a, uint32_t b, uint32_t c) {
        mesh.polygons.vertex_indices.push_back(a);
        mesh.polygons.vertex_indices.push_back(b);
        mesh.polygons.vertex_indices.push_back(c);
        mesh.polygons.feature_indices.push_back(a);
        mesh.polygons.feature_indices.push_back(b);
        mesh.polygons.feature_indices.push_back(c);
        mesh.polygons.material_indices.push_back(0);
        mesh.polygons.lightmap_indices.push_back(-1);
        asset::PolygonFlagSet flg{};
        flg.is_outdoor   = 1;
        flg.sector_index = -1;
        mesh.polygons.flags.push_back(flg);
        };
      addTri(v00, v11, v01);
      addTri(v00, v10, v11);
      }
    }

  return mesh;
  }

void writeTestBoxGlb(const fs::path& path) {
  std::vector<uint8_t> bin;
  auto pushU16 = [&](uint16_t v) {
    bin.push_back(uint8_t(v & 0xFFu));
    bin.push_back(uint8_t((v >> 8) & 0xFFu));
    };
  auto pushF32 = [&](float v) {
    uint32_t bits = 0;
    std::memcpy(&bits, &v, sizeof(bits));
    for(unsigned i = 0; i < 4; ++i)
      bin.push_back(uint8_t((bits >> (8u * i)) & 0xFFu));
    };

  // Symmetric 20cm x 20cm x 20cm cube in meters centered at origin.
  const float pos[8][3] = {
    {-0.1f, -0.1f, -0.1f},
    { 0.1f, -0.1f, -0.1f},
    { 0.1f,  0.1f, -0.1f},
    {-0.1f,  0.1f, -0.1f},
    {-0.1f, -0.1f,  0.1f},
    { 0.1f, -0.1f,  0.1f},
    { 0.1f,  0.1f,  0.1f},
    {-0.1f,  0.1f,  0.1f},
    };
  for(const auto& v : pos) {
    pushF32(v[0]);
    pushF32(v[1]);
    pushF32(v[2]);
    }
  const size_t nrmOff = bin.size(); // 96
  for(int i = 0; i < 8; ++i) {
    pushF32(0.f);
    pushF32(1.f);
    pushF32(0.f);
    }
  const size_t uvOff = bin.size(); // 192
  for(int i = 0; i < 8; ++i) {
    pushF32(0.f);
    pushF32(0.f);
    }
  const size_t idxOff = bin.size(); // 256
  const uint16_t indices[36] = {
    0, 2, 1,  0, 3, 2, // -Z
    4, 5, 6,  4, 6, 7, // +Z
    0, 1, 5,  0, 5, 4, // -Y
    3, 7, 6,  3, 6, 2, // +Y
    0, 4, 7,  0, 7, 3, // -X
    1, 2, 6,  1, 6, 5, // +X
    };
  for(uint16_t idx : indices)
    pushU16(idx);
  const size_t idxLen = bin.size() - idxOff; // 72
  while(bin.size() % 4u != 0u)
    bin.push_back(0);

  std::string json =
    "{\"asset\":{\"version\":\"2.0\"},"
    "\"scene\":0,\"scenes\":[{\"nodes\":[0]}],"
    "\"nodes\":[{\"mesh\":0}],"
    "\"buffers\":[{\"byteLength\":" + std::to_string(bin.size()) + "}],"
    "\"bufferViews\":["
      "{\"buffer\":0,\"byteOffset\":0,\"byteLength\":" + std::to_string(nrmOff) + "},"
      "{\"buffer\":0,\"byteOffset\":" + std::to_string(nrmOff) + ",\"byteLength\":" + std::to_string(uvOff - nrmOff) + "},"
      "{\"buffer\":0,\"byteOffset\":" + std::to_string(uvOff) + ",\"byteLength\":" + std::to_string(idxOff - uvOff) + "},"
      "{\"buffer\":0,\"byteOffset\":" + std::to_string(idxOff) + ",\"byteLength\":" + std::to_string(idxLen) + "}"
    "],"
    "\"accessors\":["
      "{\"bufferView\":0,\"componentType\":5126,\"count\":8,\"type\":\"VEC3\",\"min\":[-0.1,-0.1,-0.1],\"max\":[0.1,0.1,0.1]},"
      "{\"bufferView\":1,\"componentType\":5126,\"count\":8,\"type\":\"VEC3\"},"
      "{\"bufferView\":2,\"componentType\":5126,\"count\":8,\"type\":\"VEC2\"},"
      "{\"bufferView\":3,\"componentType\":5123,\"count\":36,\"type\":\"SCALAR\"}"
    "],"
    "\"materials\":[{\"name\":\"DEFAULT.TGA\",\"alphaMode\":\"OPAQUE\",\"extras\":{\"group\":\"WOOD\"}}],"
    "\"meshes\":[{\"primitives\":[{\"attributes\":{\"POSITION\":0,\"NORMAL\":1,\"TEXCOORD_0\":2},\"indices\":3,\"material\":0,\"mode\":4}]}]}";
  while(json.size() % 4u != 0u)
    json.push_back(' ');

  std::vector<uint8_t> glb;
  auto pushU32 = [&](uint32_t v) {
    for(unsigned i = 0; i < 4; ++i)
      glb.push_back(uint8_t((v >> (8u * i)) & 0xFFu));
    };
  const uint32_t totalBytes = uint32_t(12u + 8u + json.size() + 8u + bin.size());
  pushU32(0x46546C67u);
  pushU32(2u);
  pushU32(totalBytes);
  pushU32(uint32_t(json.size()));
  pushU32(0x4E4F534Au);
  glb.insert(glb.end(), json.begin(), json.end());
  pushU32(uint32_t(bin.size()));
  pushU32(0x004E4942u);
  glb.insert(glb.end(), bin.begin(), bin.end());

  fs::create_directories(path.parent_path());
  std::ofstream out(path, std::ios::binary | std::ios::trunc);
  out.write(reinterpret_cast<const char*>(glb.data()), std::streamsize(glb.size()));
  if(!out.good())
    throw std::runtime_error("Failed to write synthetic test_box.glb");
  }

void prepareStandalonePackage(const fs::path& repoRoot, const fs::path& outDir) {
  std::error_code ec;
  fs::remove_all(outDir, ec);
  fs::create_directories(outDir);
  fs::copy(repoRoot / "mods" / "examples" / "empty_game", outDir,
           fs::copy_options::recursive | fs::copy_options::overwrite_existing);

  writeTestBoxGlb(outDir / "content" / "meshes" / "test_box.glb");
  {
    std::ofstream meshesOut(outDir / "content" / "meshes" / "meshes.json", std::ios::binary | std::ios::trunc);
    meshesOut << "{\n  \"TEST_BOX\": { \"glb\": \"test_box.glb\" }\n}\n";
    if(!meshesOut.good())
      throw std::runtime_error("Failed to write synthetic meshes.json");
  }

  {
    std::ofstream itemsOut(outDir / "data" / "items.json", std::ios::binary | std::ios::trunc);
    itemsOut << R"({
  "items": [
    {
      "id": "empty_game:traveler_blade",
      "name": "Traveler's Blade",
      "description": "A simple iron blade forged for testing standalone RPG worlds.",
      "category": "weapon_1h",
      "visual": "TEST_BOX.3DS",
      "value": 60,
      "damage_total": 25,
      "damage_type": "edge",
      "range": 95,
      "stackable": false
    },
    {
      "id": "empty_game:meadow_herb",
      "name": "Meadow Herb",
      "description": "Restores vitality on the road.",
      "category": "food",
      "visual": "TEST_BOX.3DS",
      "value": 12,
      "stackable": true
    }
  ]
}
)";
    if(!itemsOut.good())
      throw std::runtime_error("Failed to write synthetic items.json");
  }

  {
    std::ofstream mobsOut(outDir / "data" / "mobs.json", std::ios::binary | std::ios::trunc);
    mobsOut << R"({
  "mobs": [
    {
      "id": "empty_game:test_anvil",
      "name": "Test Anvil",
      "scheme": "BSANVIL"
    }
  ]
}
)";
    if(!mobsOut.good())
      throw std::runtime_error("Failed to write synthetic mobs.json");
  }

  {
    std::ofstream modOut(outDir / "mod.json", std::ios::binary | std::ios::trunc);
    modOut << R"({
  "id": "empty_game",
  "version": "0.1.0",
  "kind": "game",
  "title": "Empty RPG Template",
  "description": "Minimal standalone Action-RPG package running on engine-core + engine-rpg with zero Gothic II files.",
  "author": "GothicAI",
  "sdk_api": "^4.0",
  "state_schema": 1,
  "game": {
    "title": "Empty RPG Template",
    "entry_world": "meadow.zen",
    "start_waypoint": "START",
    "player_archetype": "PC_HERO"
  },
  "data": [
    "data/items.json",
    "data/mobs.json"
  ],
  "patches": []
}
)";
    if(!modOut.good())
      throw std::runtime_error("Failed to write synthetic mod.json");
  }

  const fs::path worldDir = outDir / "content" / "worlds" / "meadow";
  const auto     mesh     = buildMeadowMesh();
  const auto     manifest = writeWorldChunks(mesh, WorldChunkSource{"MEADOW.ZEN", 0, 0}, worldDir, 6400);
  if(manifest.chunks.empty())
    throw std::runtime_error("writeWorldChunks produced zero chunks");
  }

Item* placeItem(World& world,uint32_t handle,std::string_view instance,float x,float y,float z) {
  WorldEntities::SceneEntry row;
  row.role=WorldEntities::Role::Pickup;
  row.handle=handle;
  row.placement=WorldEntities::Key::placed(world.name(),"fixture",std::to_string(handle));
  row.position=asset::Vec3{x,y,z};
  return world.addItem(row,WorldEntities::Pickup{std::string(instance)});
  }

std::shared_ptr<WorldEntities::SceneEntry> makeMob(World& world,uint32_t handle,std::string_view name,
                                                   float x,float y,float z,bool chest=false) {
  auto row=std::make_shared<WorldEntities::SceneEntry>();
  row->handle=handle;
  row->placement=WorldEntities::Key::placed(world.name(),"fixture",std::to_string(handle));
  row->role=chest ? WorldEntities::Role::Container : WorldEntities::Role::Use;
  row->use=std::make_shared<WorldEntities::UseDetails>();
  auto& interaction=world.mechanism(*row)->interaction.emplace();
  interaction.type=chest ? WorldEntities::Interaction::Container : WorldEntities::Interaction::Generic;
  interaction.name=name;
  interaction.states=1;
  row->name=name;
  row->position={x,y,z};
  row->bounds={{x-10.f,y,z-10.f},{x+10.f,y+20.f,z+10.f}};
  row->visible=true;
  row->visual=std::make_shared<asset::Visual>();
  row->visual->type=asset::VisualType::UNKNOWN;
  return row;
  }

size_t resolveSymbol(World& world, std::string_view name) {
  const size_t sym = world.rules().findSymbolIndex(name);
  CHECK(sym != size_t(-1));
  return sym;
  }

// 1. Structural invariants, ver/arr/index/dynamic semantics, and rebuild frequency checks.
void testLayoutAndInvariants(World& world) {
  TestSpaceIndex idx;
  CHECK(idx.size() == 0);
  CHECK(idx.version() == 1);

  SpaceIndexContract::BuildProbeGuard probeGuard;

  // Empty index: find() calls buildIndex() every call; findStatic() calls 0 times.
  {
    const auto out0 = collectOptimizedFind(idx, {0.f, 0.f, 0.f}, 500.f);
    CHECK(out0.empty());
    CHECK(probeGuard.probe.rebuilds == 1);

    const auto out1 = collectOptimizedFind(idx, {0.f, 0.f, 0.f}, 500.f);
    CHECK(out1.empty());
    CHECK(probeGuard.probe.rebuilds == 2);

    const auto outS = collectOptimizedFindStatic(idx, {0.f, 0.f, 0.f}, 500.f);
    CHECK(outS.empty());
    CHECK(probeGuard.probe.rebuilds == 2);
  }

  // Dynamic-only index:
  // - After add()/del()/invalidate(), first findStatic() triggers 1 rebuild (populating dynamic, index empty),
  //   subsequent findStatic() calls trigger 0 rebuilds.
  // - find() triggers 1 rebuild on EVERY call because index.size() == 0.
  {
    probeGuard.probe.rebuilds = 0;
    TestVob d0(world, 10.f, 20.f, 30.f, true);
    TestVob d1(world, 40.f, 50.f, 60.f, true);
    const uint64_t v0 = idx.version();
    idx.add(&d0);
    CHECK(idx.version() == v0 + 1);
    idx.add(&d1);
    CHECK(idx.version() == v0 + 2);
    CHECK(idx.size() == 2);
    CHECK(idx.hasObject(&d0) && idx.hasObject(&d1));
    CHECK(!idx.hasObject(nullptr));
    CHECK(SpaceIndexContract::index(idx).empty());
    CHECK(SpaceIndexContract::dynamic(idx).empty());

    const auto s0 = collectOptimizedFindStatic(idx, {0.f, 0.f, 0.f}, 500.f);
    CHECK(s0.empty());
    CHECK(probeGuard.probe.rebuilds == 1);
    CHECK(SpaceIndexContract::index(idx).empty());
    CHECK(SpaceIndexContract::dynamic(idx).size() == 2);

    const auto s1 = collectOptimizedFindStatic(idx, {0.f, 0.f, 0.f}, 500.f);
    CHECK(s1.empty());
    CHECK(probeGuard.probe.rebuilds == 1);

    const auto a0 = collectOptimizedFind(idx, {0.f, 0.f, 0.f}, 500.f);
    CHECK(a0.size() == 2);
    CHECK(probeGuard.probe.rebuilds == 2);

    const auto a1 = collectOptimizedFind(idx, {0.f, 0.f, 0.f}, 500.f);
    CHECK(a1.size() == 2);
    CHECK(probeGuard.probe.rebuilds == 3);

    idx.invalidate();
    CHECK(idx.version() == v0 + 3);
    CHECK(SpaceIndexContract::index(idx).empty());
    CHECK(SpaceIndexContract::dynamic(idx).empty());

    (void)collectOptimizedFindStatic(idx, {0.f, 0.f, 0.f}, 500.f);
    CHECK(probeGuard.probe.rebuilds == 4);
    (void)collectOptimizedFindStatic(idx, {0.f, 0.f, 0.f}, 500.f);
    CHECK(probeGuard.probe.rebuilds == 4);
  }

  // Static & mixed: first find() or findStatic() triggers 1 rebuild; warm queries trigger 0.
  {
    idx.clear();
    CHECK(idx.size() == 0);
    CHECK(SpaceIndexContract::index(idx).empty());
    CHECK(SpaceIndexContract::dynamic(idx).empty());

    TestVob s0(world, 0.f, 0.f, 0.f, false);
    TestVob s1(world, 100.f, 0.f, 0.f, false);
    TestVob d0(world, 200.f, 0.f, 0.f, true);
    idx.add(&s0);
    idx.add(&s1);
    idx.add(&d0);

    probeGuard.probe.rebuilds = 0;
    const auto f0 = collectOptimizedFind(idx, {0.f, 0.f, 0.f}, 500.f);
    CHECK(f0.size() == 3);
    CHECK(probeGuard.probe.rebuilds == 1);
    CHECK(SpaceIndexContract::index(idx).size() == 2);
    CHECK(SpaceIndexContract::dynamic(idx).size() == 1);
    verifyKdTreeInvariant(idx);

    const auto f1 = collectOptimizedFind(idx, {0.f, 0.f, 0.f}, 500.f);
    CHECK(f1.size() == 3);
    CHECK(probeGuard.probe.rebuilds == 1);

    const auto fs0 = collectOptimizedFindStatic(idx, {0.f, 0.f, 0.f}, 500.f);
    CHECK(fs0.size() == 2);
    CHECK(probeGuard.probe.rebuilds == 1);

    const uint64_t vBeforeDelMissing = idx.version();
    TestVob        missing(world, 50.f, 0.f, 0.f, false);
    idx.del(&missing);
    CHECK(idx.version() == vBeforeDelMissing);
    CHECK(idx.size() == 3);
    (void)collectOptimizedFind(idx, {0.f, 0.f, 0.f}, 500.f);
    CHECK(probeGuard.probe.rebuilds == 1);

    idx.del(&s0);
    CHECK(idx.version() == vBeforeDelMissing + 1);
    CHECK(idx.size() == 2);
    CHECK(!idx.hasObject(&s0));
    CHECK(SpaceIndexContract::index(idx).empty());
    CHECK(SpaceIndexContract::dynamic(idx).empty());

    const auto fs1 = collectOptimizedFindStatic(idx, {0.f, 0.f, 0.f}, 500.f);
    CHECK(fs1.size() == 1 && fs1[0] == &s1);
    CHECK(probeGuard.probe.rebuilds == 2);
    (void)collectOptimizedFind(idx, {0.f, 0.f, 0.f}, 500.f);
    CHECK(probeGuard.probe.rebuilds == 2);
  }
  }

// 2. Exact multiset equivalence of find() and findStatic() across all required edge cases.
void testEquivalenceMatrix(World& world) {
  // 2a. Empty, 1 static, 1 dynamic, and small sizes cnt = 2..32 (static, dynamic, mixed).
  for(size_t cnt : {size_t(0), size_t(1), size_t(2), size_t(3), size_t(4), size_t(5), size_t(7), size_t(8),
                    size_t(15), size_t(16), size_t(31), size_t(32)}) {
    for(int mode = 0; mode < 3; ++mode) { // 0=static-only, 1=dynamic-only, 2=mixed
      std::deque<TestVob> storage;
      std::mt19937 rng(uint32_t(1000u + cnt * 13u + size_t(mode)));
      std::uniform_real_distribution<float> dist(-2500.f, 2500.f);
      for(size_t i = 0; i < cnt; ++i) {
        const bool isDyn = (mode == 1) || (mode == 2 && (i % 3u == 0u));
        storage.emplace_back(world, dist(rng), dist(rng), dist(rng), isDyn);
        }

      TestSpaceIndex baseIdx, optIdx;
      for(auto& v : storage) {
        baseIdx.add(&v);
        optIdx.add(&v);
        }

      const Tempest::Vec3 queries[] = {
        {0.f, 0.f, 0.f},
        {500.f, -300.f, 200.f},
        {-1800.f, 1200.f, -1500.f},
        };
      const float radii[] = {0.f, 0.1f, 500.f, 3000.f};
      for(const auto& qp : queries) {
        for(float R : radii)
          checkBothModesEqual(baseIdx, optIdx, qp, R, "small_cnt_matrix");
        }
      }
    }

  // 2b. Identical coordinates (all 24 static elements at same (x, y, z)) and shared single-axis coordinates.
  {
    std::deque<TestVob> storage;
    for(size_t i = 0; i < 24; ++i)
      storage.emplace_back(world, 123.f, 45.f, -67.f, false);

    TestSpaceIndex baseIdx, optIdx;
    for(auto& v : storage) {
      baseIdx.add(&v);
      optIdx.add(&v);
      }
    checkBothModesEqual(baseIdx, optIdx, {123.f, 45.f, -67.f}, 0.f, "identical_coords_hit");
    checkBothModesEqual(baseIdx, optIdx, {123.f, 45.f, -67.f}, -675.f, "identical_coords_point");
    checkBothModesEqual(baseIdx, optIdx, {2000.f, 45.f, -67.f}, 100.f, "identical_coords_miss");
  }

  for(int sharedAxis = 0; sharedAxis < 3; ++sharedAxis) {
    std::deque<TestVob> storage;
    for(size_t i = 0; i < 31; ++i) {
      const float a = float((int(i) - 15) * 90);
      const float b = float(((int(i) * 7) % 13 - 6) * 110);
      const float x = (sharedAxis == 0) ? 250.f : a;
      const float y = (sharedAxis == 1) ? 250.f : (sharedAxis == 0 ? a : b);
      const float z = (sharedAxis == 2) ? 250.f : b;
      storage.emplace_back(world, x, y, z, (i % 7u == 0u));
      }
    TestSpaceIndex baseIdx, optIdx;
    for(auto& v : storage) {
      baseIdx.add(&v);
      optIdx.add(&v);
      }
    checkBothModesEqual(baseIdx, optIdx, {250.f, 250.f, 250.f}, 0.f, "shared_axis_r0");
    checkBothModesEqual(baseIdx, optIdx, {250.f, 250.f, 250.f}, 500.f, "shared_axis_r500");
    checkBothModesEqual(baseIdx, optIdx, {0.f, 0.f, 0.f}, 3000.f, "shared_axis_r3000");
    }

  // 2c. Duplicate identical PlacedObject* pointers (`add(v); add(v); find(); del(v); find();`).
  {
    TestVob v0(world, 50.f, 60.f, 70.f, false);
    TestVob v1(world, 150.f, 60.f, 70.f, false);
    TestSpaceIndex baseIdx, optIdx;
    baseIdx.add(&v0); baseIdx.add(&v0); baseIdx.add(&v1);
    optIdx.add(&v0);  optIdx.add(&v0);  optIdx.add(&v1);

    CHECK(optIdx.size() == 3);
    CHECK(optIdx.hasObject(&v0));
    auto res2 = collectOptimizedFind(optIdx, {50.f, 60.f, 70.f}, 0.f);
    CHECK(res2.size() == 3);
    CHECK(std::count(res2.begin(), res2.end(), &v0) == 2);
    checkBothModesEqual(baseIdx, optIdx, {50.f, 60.f, 70.f}, 0.f, "duplicate_ptr_before_del");

    baseIdx.del(&v0);
    optIdx.del(&v0);
    CHECK(optIdx.size() == 2);
    CHECK(optIdx.hasObject(&v0));
    auto res1 = collectOptimizedFind(optIdx, {50.f, 60.f, 70.f}, 0.f);
    CHECK(res1.size() == 2);
    CHECK(std::count(res1.begin(), res1.end(), &v0) == 1);
    checkBothModesEqual(baseIdx, optIdx, {50.f, 60.f, 70.f}, 0.f, "duplicate_ptr_after_first_del");

    baseIdx.del(&v0);
    optIdx.del(&v0);
    CHECK(optIdx.size() == 1);
    CHECK(!optIdx.hasObject(&v0));
    checkBothModesEqual(baseIdx, optIdx, {50.f, 60.f, 70.f}, 0.f, "duplicate_ptr_after_second_del");
  }

  // 2d. Exact radius boundaries (`qR = double(R) + 675.0`, `quadLength <= qR*qR`, `pos.axis == p.axis +- qR`).
  {
    const Tempest::Vec3 qPos{100.f, 200.f, 300.f};
    std::deque<TestVob> storage;
    // R = 0.0f -> qR = 675.0, qR^2 = 455625.0 (exact in float & double).
    // Include median and subtree points right on +-qR across X/Y/Z and +/- 1 cm outside.
    storage.emplace_back(world, qPos.x, qPos.y, qPos.z, false);                    // exact center
    storage.emplace_back(world, qPos.x - 675.f, qPos.y, qPos.z, false);            // X lower bound, included
    storage.emplace_back(world, qPos.x + 675.f, qPos.y, qPos.z, false);            // X upper bound, included
    storage.emplace_back(world, qPos.x - 675.f, qPos.y + 1.f, qPos.z, false);      // X plane hit, sphere miss
    storage.emplace_back(world, qPos.x + 676.f, qPos.y, qPos.z, false);            // X just outside
    storage.emplace_back(world, qPos.x, qPos.y - 675.f, qPos.z, false);            // Y lower bound, included
    storage.emplace_back(world, qPos.x, qPos.y + 675.f, qPos.z, false);            // Y upper bound, included
    storage.emplace_back(world, qPos.x, qPos.y + 675.f, qPos.z + 1.f, false);      // Y plane hit, sphere miss
    storage.emplace_back(world, qPos.x, qPos.y - 676.f, qPos.z, false);            // Y just outside
    storage.emplace_back(world, qPos.x, qPos.y, qPos.z - 675.f, false);            // Z lower bound, included
    storage.emplace_back(world, qPos.x, qPos.y, qPos.z + 675.f, false);            // Z upper bound, included
    storage.emplace_back(world, qPos.x + 1.f, qPos.y, qPos.z - 675.f, false);      // Z plane hit, sphere miss
    storage.emplace_back(world, qPos.x, qPos.y, qPos.z + 676.f, false);            // Z just outside
    // R = 325.0f -> qR = 1000.0, 600^2 + 800^2 = 1000^2 exact.
    storage.emplace_back(world, qPos.x + 600.f, qPos.y + 800.f, qPos.z, false);
    storage.emplace_back(world, qPos.x - 600.f, qPos.y, qPos.z - 800.f, false);
    storage.emplace_back(world, qPos.x + 601.f, qPos.y + 800.f, qPos.z, false);
    // Distinct coordinates around center for R = -675.0f (qR = 0) and R = -700.0f (qR = -25).
    for(int i = 0; i < 16; ++i)
      storage.emplace_back(world, qPos.x + float(i * 41 - 310), qPos.y + float((i * 19) % 211 - 105),
                           qPos.z + float((i * 37) % 271 - 135), false);

    TestSpaceIndex baseIdx, optIdx;
    for(auto& v : storage) {
      baseIdx.add(&v);
      optIdx.add(&v);
      }

    for(float R : {0.0f, 0.1f, 325.0f, 500.0f, 3000.0f, -675.0f})
      checkBothModesEqual(baseIdx, optIdx, qPos, R, "radius_boundaries");

    // On strictly distinct coordinates, R = -700.0f (qR < 0) produces identical tree & empty result.
    std::deque<TestVob> distinct;
    for(int i = 0; i < 25; ++i)
      distinct.emplace_back(world, float(i * 17 - 200), float((i * 29) % 199 - 99), float((i * 43) % 251 - 125), false);
    TestSpaceIndex baseDist, optDist;
    for(auto& v : distinct) {
      baseDist.add(&v);
      optDist.add(&v);
      }
    checkBothModesEqual(baseDist, optDist, {0.f, 0.f, 0.f}, -700.0f, "radius_negative_qr_distinct");
    CHECK(collectOptimizedFind(optDist, {0.f, 0.f, 0.f}, -700.0f).empty());
  }

  // 2e. Interleaved add / del / invalidate / dynamic<->static transitions across repeated queries.
  {
    std::deque<TestVob> pool;
    std::mt19937 rng(0xBADC0FFE);
    std::uniform_real_distribution<float> dist(-2000.f, 2000.f);
    for(size_t i = 0; i < 128; ++i) {
      const float x = (i % 4u == 0u) ? 0.f : dist(rng);
      const float y = (i % 5u == 0u) ? 100.f : dist(rng);
      pool.emplace_back(world, x, y, dist(rng), (i % 6u == 0u));
      }

    TestSpaceIndex       baseIdx, optIdx;
    std::vector<PlacedObject*>    live;
    for(size_t i = 0; i < 48; ++i) {
      baseIdx.add(&pool[i]);
      optIdx.add(&pool[i]);
      live.push_back(&pool[i]);
      }

    size_t nextPool = 48;
    for(size_t step = 0; step < 40; ++step) {
      const Tempest::Vec3 qp{float((int(step) % 5 - 2) * 300), 100.f, float(((int(step) * 3) % 7 - 3) * 250)};
      const float         R = (step % 3u == 0u) ? 0.f : ((step % 3u == 1u) ? 600.f : 2500.f);
      checkBothModesEqual(baseIdx, optIdx, qp, R, "interleaved_pre");

      if(nextPool < pool.size()) {
        PlacedObject* added = &pool[nextPool++];
        baseIdx.add(added);
        optIdx.add(added);
        live.push_back(added);
        }

      if(!live.empty()) {
        size_t delIdx = 0;
        if((step % 3u) == 1u)
          delIdx = live.size() / 2u;
        else if((step % 3u) == 2u)
          delIdx = live.size() - 1u;
        PlacedObject* victim = live[delIdx];
        baseIdx.del(victim);
        optIdx.del(victim);
        live.erase(live.begin() + ptrdiff_t(delIdx));
        }

      if((step % 4u) == 0u && !live.empty()) {
        auto* tv = static_cast<TestVob*>(live[step % live.size()]);
        tv->dynamicFlag = !tv->dynamicFlag;
        baseIdx.invalidate();
        optIdx.invalidate();
        }

      checkBothModesEqual(baseIdx, optIdx, qp, R, "interleaved_post");
      }
  }
  }

template<class T>
std::vector<T*> baselineOrderInRadius(const std::vector<T*>& objects, const Tempest::Vec3& p, float R) {
  TestSpaceIndex tmp;
  for(T* obj : objects)
    tmp.add(obj);
  std::vector<T*> out;
  tmp.baselineFind(p, R, [&](PlacedObject& v) { out.push_back(static_cast<T*>(&v)); });
  return out;
  }

// 3a. Consumer-level checks on non-tied unambiguous datasets.
void testConsumersNonTied(Gothic& gothic) {
  auto session = std::make_unique<GameSession>("meadow.zen", gothic.createStandaloneRules());
  auto* world  = session->world();
  auto* hero   = session->player();
  CHECK(world != nullptr && hero != nullptr);
  if(world == nullptr || hero == nullptr)
    return;

  hero->setPosition(0.f, 100.f, 0.f);
  hero->setDirection(0.f);
  hero->updateTransform();

  const size_t bladeSym = resolveSymbol(*world, "empty_game:traveler_blade");
  const size_t herbSym  = resolveSymbol(*world, "empty_game:meadow_herb");

  // The bridge must distinguish identical positions without binding future
  // interactions to a stale proxy or to whichever chest is enumerated first.
  {
    uint32_t first=0;
    while(world->mobsiById(first)) ++first;
    for(uint32_t n=0;n<3;++n) {
      world->addPlacement(makeMob(*world,901+n,"",n==2 ? 9500.f : 9000.f,0.f,0.f,true),true);
      }
    auto* a=world->mobsiById(first);
    auto* b=world->mobsiById(first+1);
    CHECK(a && b);
    if(!a || !b) return;
    const auto left=NpcChests::id(*a), right=NpcChests::id(*b);
    CHECK(left!=right && NpcChests::find(*world,"MOB_9000_0_0")==nullptr);
    const auto focus=Focus(*a);
    auto pose=a->localTransform();
    pose.set(3,0,11000.f);
    a->setLocalTransform(pose);
    CHECK(NpcChests::find(*world,left)==a && NpcChests::find(*world,right)==b);
    CHECK(NpcChests::find(*world,"MOB_9000_0_0")==nullptr && world->validateFocus(focus).interactive==a);
    auto* unique=NpcChests::find(*world,"MOB_9500_0_0");
    CHECK(unique!=nullptr);
    if(unique) unique->setLocalTransform(pose);
    CHECK(NpcChests::find(*world,"MOB_9500_0_0")==unique);
    InteractionIndex index;
    index.rebuild({{a->entityId(),a->position(),10.f},{b->entityId(),b->position(),10.f}});
    auto query=[&] {
      std::vector<modkit::EntityId> matches;
      index.find(a->position(),1.f,[&](auto id){ matches.push_back(id); });
      return matches;
      };
    CHECK(query()==std::vector<modkit::EntityId>{a->entityId()});
    index.invalidate();
    CHECK(query().empty());
    index.rebuild({{b->entityId(),b->position(),10.f}});
    CHECK(query().empty());
    index.rebuild({{a->entityId(),a->position(),10.f}});
    CHECK(query()==std::vector<modkit::EntityId>{a->entityId()});
  }

  // 1) Interactive focus (`World::findFocus` / `World::findInteractive`) & `availableMob`.
  {
    std::vector<Interactive*> mobs;
    uint32_t mobIdx = 0;
    while(world->mobsiById(mobIdx) != nullptr)
      ++mobIdx;
    for(size_t i = 0; i < 16; ++i) {
      const float x = 70.f + float(i) * 18.f; // closest = 70.f (< 100 and < 350)
      const float z = (i == 0) ? 0.f : float((i % 2 == 0) ? 12.f : -12.f);
      world->addPlacement(makeMob(*world,uint32_t(100 + i), "empty_game:test_anvil", x, 100.f, z), true);
      Interactive* mob = world->mobsiById(mobIdx++);
      CHECK(mob != nullptr);
      if(mob != nullptr)
        mobs.push_back(mob);
      }
    CHECK(world->mobsiById(mobIdx) == nullptr);
    CHECK(mobs.size() == 16);
    if(mobs.size() == 16) {
      const Focus f = world->findFocus(*hero, Focus());
      CHECK(f.interactive == mobs[0]);
      // Def retention.
      const Focus fDef = world->findFocus(*hero, Focus(*mobs[1]));
      CHECK(fDef.interactive == mobs[1]);
      CHECK(world->findInteractive(*hero) == mobs[0]);
      CHECK(world->availableMob(*hero, "BSANVIL") == mobs[0]);

      // Reserve mobs[0] via another NPC -> availableMob must pick mobs[1].
      Npc* other = world->addNpc(size_t(hero->instanceSymbol()), Tempest::Vec3{0.f, 100.f, -200.f});
      CHECK(other != nullptr);
      if(other != nullptr) {
        world->mobReservations().reserve(*other, *mobs[0]);
        CHECK(world->availableMob(*hero, "BSANVIL") == mobs[1]);
        world->mobReservations().release(*other);
        }
      }
  }

  // 2) Item focus (`World::findFocus`), `detectItem`, `enableCharacterItems`, and `wakeItems` (within budget).
  {
    // Move hero away from the interactives placed near (0, 100, 0).
    const Tempest::Vec3 zoneCenter{2500.f, 100.f, 2500.f};
    hero->setPosition(zoneCenter);
    hero->setDirection(0.f);
    hero->updateTransform();

    std::vector<Item*> focusItems;
    for(size_t i = 0; i < 16; ++i) {
      const float x = zoneCenter.x + 60.f + float(i) * 16.f;
      Item* it = world->addItem((i % 2 == 0) ? bladeSym : herbSym, Tempest::Vec3{x, 100.f, zoneCenter.z});
      CHECK(it != nullptr);
      if(it != nullptr)
        focusItems.push_back(it);
      }
    CHECK(focusItems.size() == 16);
    if(focusItems.size() == 16) {
      const Focus f = world->findFocus(*hero, Focus());
      CHECK(f.item == focusItems[0]);
      const Focus fDef = world->findFocus(*hero, Focus(*focusItems[2]));
      CHECK(fDef.item == focusItems[2]);
      }

    // Add 1 dynamic item + 4 out-of-range static items + 4 placed items for detectItem / enableCharacterItems.
    Tempest::Matrix4x4 dynMat = Tempest::Matrix4x4::mkIdentity();
    dynMat.translate(zoneCenter.x + 120.f, 100.f, zoneCenter.z + 20.f);
    Item* dynIt = world->addItemDyn(bladeSym, dynMat, size_t(-1));
    CHECK(dynIt != nullptr && dynIt->isDynamic());

    std::vector<Item*> placedNear;
    for(size_t i = 0; i < 4; ++i) {
      Item* pit = placeItem(*world,uint32_t(500 + i), "empty_game:traveler_blade",
                                           zoneCenter.x + 80.f + float(i) * 20.f, 100.f, zoneCenter.z + 40.f);
      CHECK(pit != nullptr);
      if(pit != nullptr)
        placedNear.push_back(pit);
      }
    std::vector<Item*> farItems;
    for(size_t i = 0; i < 4; ++i) {
      Item* fit = world->addItem(herbSym, Tempest::Vec3{zoneCenter.x + 1200.f + float(i) * 30.f, 100.f, zoneCenter.z});
      CHECK(fit != nullptr);
      if(fit != nullptr)
        farItems.push_back(fit);
      }

    std::vector<Item*> allZoneItems = focusItems;
    if(dynIt != nullptr)
      allZoneItems.push_back(dynIt);
    allZoneItems.insert(allZoneItems.end(), placedNear.begin(), placedNear.end());
    allZoneItems.insert(allZoneItems.end(), farItems.begin(), farItems.end());

    // detectItem multiset parity against baselineBuildIndex.
    constexpr float detectR = 400.f;
    std::vector<Item*> liveDetected;
    world->detectItem(zoneCenter, detectR, [&](Item& it) { liveDetected.push_back(&it); });
    std::vector<Item*> baseDetected;
    for(Item* it : baselineOrderInRadius(allZoneItems, zoneCenter, detectR)) {
      if((it->position() - zoneCenter).quadLength() < detectR * detectR)
        baseDetected.push_back(it);
      }
    checkMultisetEqual(baseDetected, liveDetected, "non_tied_detectItem");

    // enableCharacterItems(skipPlaced = true) enables only non-placed items in range; skipPlaced = false enables placed too.
    world->enableCharacterItems(zoneCenter, detectR, true);
    for(Item* it : focusItems)
      CHECK(it->isDynamic());
    for(Item* it : placedNear)
      CHECK(!it->isDynamic());
    for(Item* it : farItems)
      CHECK(!it->isDynamic());

    world->enableCharacterItems(zoneCenter, detectR, false);
    for(Item* it : placedNear)
      CHECK(it->isDynamic());
    for(Item* it : farItems)
      CHECK(!it->isDynamic());

    // wakeItems within budget (count = 6 <= budget = 8).
    const Tempest::Vec3 wakeCenter{-2500.f, 100.f, -2500.f};
    std::vector<Item*>  wakePool;
    for(size_t i = 0; i < 6; ++i) {
      Item* wi = world->addItem(bladeSym, Tempest::Vec3{wakeCenter.x + float(i) * 35.f, 100.f, wakeCenter.z});
      CHECK(wi != nullptr && !wi->isDynamic());
      if(wi != nullptr)
        wakePool.push_back(wi);
      }
    std::vector<Item*> wakeOutside;
    for(size_t i = 0; i < 4; ++i) {
      Item* wo = world->addItem(herbSym, Tempest::Vec3{wakeCenter.x + 800.f + float(i) * 35.f, 100.f, wakeCenter.z});
      CHECK(wo != nullptr && !wo->isDynamic());
      if(wo != nullptr)
        wakeOutside.push_back(wo);
      }
    const Tempest::Vec3 wMin = wakeCenter - Tempest::Vec3{250.f, 20.f, 250.f};
    const Tempest::Vec3 wMax = wakeCenter + Tempest::Vec3{250.f, 20.f, 250.f};
    const size_t        created = world->wakeItems(wMin, wMax, 8);
    CHECK(created == 6);
    for(Item* wi : wakePool)
      CHECK(wi->isDynamic());
    for(Item* wo : wakeOutside)
      CHECK(!wo->isDynamic());
  }
  }

// 3b. Consumer-level audit on tied / callback-order-sensitive datasets (recorded, NOT silenced).
void testConsumersTiedAudit(Gothic& gothic) {
  // 1) 24 static Items of different classes at identical (x, y, z): detectItem set parity + findItem/wld_detectitem tie audit.
  {
    auto session = std::make_unique<GameSession>("meadow.zen", gothic.createStandaloneRules());
    auto* world  = session->world();
    auto* hero   = session->player();
    CHECK(world != nullptr && hero != nullptr);
    if(world == nullptr || hero == nullptr)
      return;

    hero->setPosition(0.f, 100.f, 0.f);
    hero->setDirection(0.f);
    hero->updateTransform();
    const size_t bladeSym = resolveSymbol(*world, "empty_game:traveler_blade");
    const size_t herbSym  = resolveSymbol(*world, "empty_game:meadow_herb");

    std::vector<Item*> tiedItems;
    tiedItems.reserve(24);
    for(size_t i = 0; i < 24; ++i) {
      Item* it = world->addItem((i % 2 == 0) ? bladeSym : herbSym, Tempest::Vec3{150.f, 100.f, 0.f});
      CHECK(it != nullptr);
      if(it != nullptr)
        tiedItems.push_back(it);
      }
    CHECK(tiedItems.size() == 24);

    std::vector<Item*> liveDetected;
    world->detectItem({150.f, 100.f, 0.f}, 50.f, [&](Item& it) { liveDetected.push_back(&it); });
    CHECK(liveDetected.size() == 24);
    checkMultisetEqual(tiedItems, liveDetected, "tied_24_items_detectItem");

    Item* liveFocus = world->findFocus(*hero, Focus()).item;
    CHECK(liveFocus != nullptr);
    CHECK(std::find(tiedItems.begin(), tiedItems.end(), liveFocus) != tiedItems.end());

    // Simulate wld_detectitem-style strict `<` first-seen-wins over detectItem.
    Item* liveDetectWinner = nullptr;
    float bestDist         = 1e9f;
    for(Item* it : liveDetected) {
      const float d = hero->qDistTo(*it);
      if(d < bestDist) {
        bestDist         = d;
        liveDetectWinner = it;
        }
      }
    CHECK(liveDetectWinner != nullptr);

    const auto baseOrder = baselineOrderInRadius(tiedItems, hero->position(), 300.f);
    CHECK(baseOrder.size() == 24);
    Item* baselineFirst = baseOrder.empty() ? nullptr : baseOrder.front();
    const bool focusDiffers  = (baselineFirst != liveFocus);
    const bool detectDiffers = (baselineFirst != liveDetectWinner);
    std::printf("AUDIT tied_items_24 baseline_first=%p live_findItem=%p live_detectItem_winner=%p "
                "findItem_differs=%d detectItem_winner_differs=%d\n",
                static_cast<const void*>(baselineFirst),
                static_cast<const void*>(liveFocus),
                static_cast<const void*>(liveDetectWinner),
                int(focusDiffers),
                int(detectDiffers));
  }

  // 2) 24 free static Interactive mobs of the same scheme at exact equidistant positions sharing Y.
  {
    auto session = std::make_unique<GameSession>("meadow.zen", gothic.createStandaloneRules());
    auto* world  = session->world();
    auto* hero   = session->player();
    CHECK(world != nullptr && hero != nullptr);
    if(world == nullptr || hero == nullptr)
      return;

    hero->setPosition(0.f, 100.f, 0.f);
    hero->setDirection(0.f);
    hero->updateTransform();

    // 24 strictly distinct integer offsets with dx^2 + dz^2 = 422500.0f (distance = 650.0f) and shared Y = 100.0f.
    const std::pair<float, float> offsets[24] = {
      { 650.f,    0.f}, {-650.f,    0.f}, {   0.f,  650.f}, {   0.f, -650.f},
      { 390.f,  520.f}, { 390.f, -520.f}, {-390.f,  520.f}, {-390.f, -520.f},
      { 520.f,  390.f}, { 520.f, -390.f}, {-520.f,  390.f}, {-520.f, -390.f},
      { 250.f,  600.f}, { 250.f, -600.f}, {-250.f,  600.f}, {-250.f, -600.f},
      { 600.f,  250.f}, { 600.f, -250.f}, {-600.f,  250.f}, {-600.f, -250.f},
      { 160.f,  630.f}, { 160.f, -630.f}, {-160.f,  630.f}, {-160.f, -630.f},
      };

    std::vector<Interactive*> mobs;
    mobs.reserve(24);
    uint32_t mobIdx = 0;
    while(world->mobsiById(mobIdx) != nullptr)
      ++mobIdx;
    for(size_t i = 0; i < 24; ++i) {
      world->addPlacement(makeMob(*world,uint32_t(200 + i), "empty_game:test_anvil",
                                 offsets[i].first, 100.f, offsets[i].second),
                        true);
      Interactive* mob = world->mobsiById(mobIdx++);
      CHECK(mob != nullptr);
      if(mob != nullptr)
        mobs.push_back(mob);
      }
    CHECK(world->mobsiById(mobIdx) == nullptr);
    CHECK(mobs.size() == 24);
    for(Interactive* m : mobs)
      CHECK(hero->qDistTo(*m) == 422500.f);

    Interactive* liveMob = world->availableMob(*hero, "BSANVIL");
    CHECK(liveMob != nullptr);
    if(liveMob != nullptr) {
      CHECK(std::find(mobs.begin(), mobs.end(), liveMob) != mobs.end());
      CHECK(hero->qDistTo(*liveMob) == 422500.f);
      }

    const auto baseOrder = baselineOrderInRadius(mobs, hero->position(), 1000.f);
    CHECK(baseOrder.size() == 24);
    Interactive* baselineFirst = baseOrder.empty() ? nullptr : baseOrder.front();
    const bool   mobDiffers    = (baselineFirst != liveMob);
    std::printf("AUDIT tied_mobs_24 baseline_first=%p live_availableMob=%p differs=%d\n",
                static_cast<const void*>(baselineFirst),
                static_cast<const void*>(liveMob),
                int(mobDiffers));
  }

  // 3) World::wakeItems with 16 sleeping static items inside [min, max] sharing Y (budget = 8).
  {
    auto session = std::make_unique<GameSession>("meadow.zen", gothic.createStandaloneRules());
    auto* world  = session->world();
    CHECK(world != nullptr);
    if(world == nullptr)
      return;

    const size_t bladeSym = resolveSymbol(*world, "empty_game:traveler_blade");
    std::vector<Item*> items;
    items.reserve(16);
    for(int ix = 0; ix < 4; ++ix) {
      for(int iz = 0; iz < 4; ++iz) {
        const float x = float((ix - 1) * 80 - 40);
        const float z = float((iz - 1) * 80 - 40);
        Item* it = world->addItem(bladeSym, Tempest::Vec3{x, 100.f, z});
        CHECK(it != nullptr && !it->isDynamic());
        if(it != nullptr)
          items.push_back(it);
        }
      }
    CHECK(items.size() == 16);

    const Tempest::Vec3 wMin{-300.f, 90.f, -300.f};
    const Tempest::Vec3 wMax{ 300.f, 110.f,  300.f};
    const Tempest::Vec3 center = (wMin + wMax) * 0.5f;
    const float         radius = (wMax - wMin).length() * 0.5f;

    std::vector<Item*> baseOrder = baselineOrderInRadius(items, center, radius);
    std::vector<Item*> baseWoken;
    for(Item* it : baseOrder) {
      const auto p = it->position();
      if(p.x < wMin.x || p.x > wMax.x || p.y < wMin.y || p.y > wMax.y || p.z < wMin.z || p.z > wMax.z)
        continue;
      if((p - center).quadLength() >= radius * radius)
        continue;
      baseWoken.push_back(it);
      if(baseWoken.size() == 8)
        break;
      }

    const size_t created = world->wakeItems(wMin, wMax, 8);
    CHECK(created == 8);

    std::vector<Item*> liveWoken;
    for(Item* it : items) {
      if(it->isDynamic()) {
        const auto p = it->position();
        CHECK(p.x >= wMin.x && p.x <= wMax.x && p.y >= wMin.y && p.y <= wMax.y && p.z >= wMin.z && p.z <= wMax.z);
        liveWoken.push_back(it);
        }
      }
    CHECK(liveWoken.size() == 8);

    std::sort(baseWoken.begin(), baseWoken.end());
    std::sort(liveWoken.begin(), liveWoken.end());
    const bool subsetDiffers = (baseWoken != liveWoken);
    std::printf("AUDIT wakeItems_16_budget_8 created=%zu woken=%zu subset_differs=%d\n",
                created, liveWoken.size(), int(subsetDiffers));
  }
  }

struct TimingStats final {
  double medianUs = 0.0;
  double p95Us    = 0.0;
  };

TimingStats summarizeTimingsUs(std::vector<double>& samplesUs) {
  TimingStats stats;
  if(samplesUs.empty())
    return stats;
  std::sort(samplesUs.begin(), samplesUs.end());
  const size_t n = samplesUs.size();
  stats.medianUs = (n % 2 == 1) ? samplesUs[n / 2] : 0.5 * (samplesUs[n / 2 - 1] + samplesUs[n / 2]);
  const size_t p95Idx = std::min((n * 95) / 100, n - 1);
  stats.p95Us         = samplesUs[p95Idx];
  return stats;
  }

void runPairedDatasetBench(World& world,
                           const char* label,
                           size_t n,
                           bool mixed,
                           size_t warmup,
                           size_t rounds) {
  std::deque<TestVob> vobs;
  std::mt19937 rng(0x53504143u + uint32_t(n) + uint32_t(mixed ? 1u : 0u));
  std::uniform_real_distribution<float> xzDist(-5000.f, 5000.f);
  std::uniform_real_distribution<float> yJitter(-200.f, 200.f);
  const float floorLevels[4] = {0.f, 120.f, 240.f, 480.f};

  for(size_t i = 0; i < n; ++i) {
    const float x = xzDist(rng);
    const float y = (i % 3u == 0u) ? floorLevels[i % 4u] : yJitter(rng);
    const float z = xzDist(rng);
    const bool  dyn = mixed && ((i % 10u) == 0u);
    vobs.emplace_back(world, x, y, z, dyn);
    }

  TestSpaceIndex beforeIdx, afterIdx;
  for(auto& v : vobs) {
    beforeIdx.add(&v);
    afterIdx.add(&v);
    }

  // Warm vector capacities before measuring.
  SpaceIndexContract::baselineBuildIndex(beforeIdx);
  SpaceIndexContract::buildIndex(afterIdx);
  const size_t beforeIndexCapBytes   = SpaceIndexContract::index(beforeIdx).capacity() * sizeof(PlacedObject*);
  const size_t beforeDynamicCapBytes = SpaceIndexContract::dynamic(beforeIdx).capacity() * sizeof(PlacedObject*);
  const size_t afterIndexCapBytes    = SpaceIndexContract::index(afterIdx).capacity() * sizeof(PlacedObject*);
  const size_t afterDynamicCapBytes  = SpaceIndexContract::dynamic(afterIdx).capacity() * sizeof(PlacedObject*);

  // Instrumented comparison count pass on identical copies of static `index`.
  uint64_t beforeComparisons       = 0;
  uint64_t afterComparisons        = 0;
  uint64_t beforeDelFindCmp        = 0;
  uint64_t afterDelFindCmp         = 0;
  {
    std::vector<PlacedObject*> baseCopy;
    std::vector<PlacedObject*> optCopy;
    baseCopy.reserve(n);
    optCopy.reserve(n);
    for(auto& v : vobs) {
      if(!v.isDynamic()) {
        baseCopy.push_back(&v);
        optCopy.push_back(&v);
        }
      }
    SpaceIndexContract::baselineSortSubtreeInstrumented(baseCopy.data(), baseCopy.size(), 0, beforeComparisons);
    SpaceIndexContract::optimizedNthSubtreeInstrumented(optCopy.data(), optCopy.size(), 0, afterComparisons);
    CHECK(afterComparisons < beforeComparisons);
  }

  // Ensure middle target is static so del_first_find rebuilds and traverses KD-tree consistently.
  size_t midSlot = n / 2;
  while(midSlot < n && vobs[midSlot].isDynamic())
    ++midSlot;
  CHECK(midSlot < n);
  PlacedObject* const target = &vobs[midSlot];
  CHECK(SpaceIndexContract::arr(beforeIdx)[midSlot] == target);
  CHECK(SpaceIndexContract::arr(afterIdx)[midSlot] == target);
  {
    std::vector<PlacedObject*> arrCopy = SpaceIndexContract::arr(afterIdx);
    if(midSlot < arrCopy.size()) {
      arrCopy[midSlot] = arrCopy.back();
      arrCopy.pop_back();
      }
    std::vector<PlacedObject*> baseDelCopy;
    std::vector<PlacedObject*> optDelCopy;
    baseDelCopy.reserve(arrCopy.size());
    optDelCopy.reserve(arrCopy.size());
    for(PlacedObject* v : arrCopy) {
      if(!v->isDynamic()) {
        baseDelCopy.push_back(v);
        optDelCopy.push_back(v);
        }
      }
    SpaceIndexContract::baselineSortSubtreeInstrumented(baseDelCopy.data(), baseDelCopy.size(), 0, beforeDelFindCmp);
    SpaceIndexContract::optimizedNthSubtreeInstrumented(optDelCopy.data(), optDelCopy.size(), 0, afterDelFindCmp);
    CHECK(afterDelFindCmp < beforeDelFindCmp);
  }

  const Tempest::Vec3 queryPos{0.f, 120.f, 0.f};
  constexpr float     queryRadius = 1500.f;
  size_t              visitCount  = 0;
  auto                countCb     = [](const void* ctx, PlacedObject*) {
    auto* c = const_cast<size_t*>(reinterpret_cast<const size_t*>(ctx));
    ++(*c);
    };

  struct OpMetrics final {
    const char* name;
    TimingStats beforeTime;
    TimingStats afterTime;
    uint64_t    beforeRebuilds = 0;
    uint64_t    afterRebuilds  = 0;
    uint64_t    beforeAllocCnt = 0;
    uint64_t    beforeAllocByt = 0;
    uint64_t    afterAllocCnt  = 0;
    uint64_t    afterAllocByt  = 0;
    };

  auto runOp = [&](const char* opName,
                   auto&& beforeFn,
                   auto&& beforePrep,
                   auto&& afterFn,
                   auto&& afterPrep,
                   uint64_t expectedRebuilds) {
    for(size_t w = 0; w < warmup; ++w) {
      beforePrep();
      (void)beforeFn();
      afterPrep();
      (void)afterFn();
      }

    std::vector<double> beforeUs, afterUs;
    beforeUs.reserve(rounds);
    afterUs.reserve(rounds);
    for(size_t r = 0; r < rounds; ++r) {
      if((r & 1u) == 0u) {
        beforePrep();
        beforeUs.push_back(beforeFn());
        afterPrep();
        afterUs.push_back(afterFn());
        } else {
        afterPrep();
        afterUs.push_back(afterFn());
        beforePrep();
        beforeUs.push_back(beforeFn());
        }
      }

    OpMetrics m{};
    m.name       = opName;
    m.beforeTime = summarizeTimingsUs(beforeUs);
    m.afterTime  = summarizeTimingsUs(afterUs);

    // Separate probe & transient allocation pass (outside timing loop).
    {
      beforePrep();
      SpaceIndexContract::BuildProbeGuard pg;
      {
        ScopedAllocCounter ac(m.beforeAllocCnt, m.beforeAllocByt);
        (void)beforeFn();
      }
      m.beforeRebuilds = pg.probe.rebuilds;
    }
    {
      afterPrep();
      SpaceIndexContract::BuildProbeGuard pg;
      {
        ScopedAllocCounter ac(m.afterAllocCnt, m.afterAllocByt);
        (void)afterFn();
      }
      m.afterRebuilds = pg.probe.rebuilds;
    }

    CHECK(m.beforeRebuilds == expectedRebuilds);
    CHECK(m.afterRebuilds == expectedRebuilds);
    CHECK(m.beforeRebuilds == m.afterRebuilds);
    CHECK(m.beforeAllocCnt == 0 && m.beforeAllocByt == 0);
    CHECK(m.afterAllocCnt == 0 && m.afterAllocByt == 0);

    const uint64_t bCmp = (std::string_view(opName) == "build")
                            ? beforeComparisons
                            : ((std::string_view(opName) == "del_first_find") ? beforeDelFindCmp : 0u);
    const uint64_t aCmp = (std::string_view(opName) == "build")
                            ? afterComparisons
                            : ((std::string_view(opName) == "del_first_find") ? afterDelFindCmp : 0u);

    std::printf("BENCH %s_%s N=%zu rounds=%zu "
                "before_median_us=%.3f before_p95_us=%.3f "
                "after_median_us=%.3f after_p95_us=%.3f "
                "before_comparisons=%llu after_comparisons=%llu "
                "before_rebuilds=%llu after_rebuilds=%llu "
                "before_temp_alloc_count=%llu before_temp_alloc_bytes=%llu "
                "after_temp_alloc_count=%llu after_temp_alloc_bytes=%llu "
                "index_cap_bytes=%zu dynamic_cap_bytes=%zu\n",
                label, m.name, n, rounds,
                m.beforeTime.medianUs, m.beforeTime.p95Us,
                m.afterTime.medianUs, m.afterTime.p95Us,
                static_cast<unsigned long long>(bCmp),
                static_cast<unsigned long long>(aCmp),
                static_cast<unsigned long long>(m.beforeRebuilds),
                static_cast<unsigned long long>(m.afterRebuilds),
                static_cast<unsigned long long>(m.beforeAllocCnt),
                static_cast<unsigned long long>(m.beforeAllocByt),
                static_cast<unsigned long long>(m.afterAllocCnt),
                static_cast<unsigned long long>(m.afterAllocByt),
                afterIndexCapBytes, afterDynamicCapBytes);
    std::fflush(stdout);
    };

  // 1. build: invalidate() + buildIndex().
  runOp(
    "build",
    [&]() -> double {
      const auto t0 = Clock::now();
      std::atomic_signal_fence(std::memory_order_acq_rel);
      SpaceIndexContract::baselineBuildIndex(beforeIdx);
      std::atomic_signal_fence(std::memory_order_acq_rel);
      const auto t1 = Clock::now();
      benchCountSink = SpaceIndexContract::index(beforeIdx).size();
      return std::chrono::duration<double, std::micro>(t1 - t0).count();
      },
    [&]() { beforeIdx.invalidate(); },
    [&]() -> double {
      const auto t0 = Clock::now();
      std::atomic_signal_fence(std::memory_order_acq_rel);
      SpaceIndexContract::buildIndex(afterIdx);
      std::atomic_signal_fence(std::memory_order_acq_rel);
      const auto t1 = Clock::now();
      benchCountSink = SpaceIndexContract::index(afterIdx).size();
      return std::chrono::duration<double, std::micro>(t1 - t0).count();
      },
    [&]() { afterIdx.invalidate(); },
    1u);

  // Also explicitly verify zero transient heap allocations inside 3-arg buildIndex(PlacedObject**, size_t, uint8_t).
  {
    SpaceIndexContract::buildIndex(afterIdx);
    auto& tree = SpaceIndexContract::index(afterIdx);
    uint64_t subAllocCnt = 0;
    uint64_t subAllocByt = 0;
    {
      ScopedAllocCounter ac(subAllocCnt, subAllocByt);
      SpaceIndexContract::buildIndex(afterIdx, tree.data(), tree.size(), 0);
    }
    CHECK(subAllocCnt == 0 && subAllocByt == 0);
  }

  // 2. del: del(target) (restoring exact arr slot + rebuilding index/dynamic outside timed region).
  runOp(
    "del",
    [&]() -> double {
      const auto t0 = Clock::now();
      std::atomic_signal_fence(std::memory_order_acq_rel);
      beforeIdx.del(target);
      std::atomic_signal_fence(std::memory_order_acq_rel);
      const auto t1 = Clock::now();
      benchCountSink = beforeIdx.version();
      return std::chrono::duration<double, std::micro>(t1 - t0).count();
      },
    [&]() {
      if(beforeIdx.size() < n) {
        SpaceIndexContract::restoreAtSlot(beforeIdx, target, midSlot);
        SpaceIndexContract::baselineBuildIndex(beforeIdx);
        }
      },
    [&]() -> double {
      const auto t0 = Clock::now();
      std::atomic_signal_fence(std::memory_order_acq_rel);
      afterIdx.del(target);
      std::atomic_signal_fence(std::memory_order_acq_rel);
      const auto t1 = Clock::now();
      benchCountSink = afterIdx.version();
      return std::chrono::duration<double, std::micro>(t1 - t0).count();
      },
    [&]() {
      if(afterIdx.size() < n) {
        SpaceIndexContract::restoreAtSlot(afterIdx, target, midSlot);
        SpaceIndexContract::buildIndex(afterIdx);
        }
      },
    0u);
  if(beforeIdx.size() < n) {
    SpaceIndexContract::restoreAtSlot(beforeIdx, target, midSlot);
    SpaceIndexContract::baselineBuildIndex(beforeIdx);
    }
  if(afterIdx.size() < n) {
    SpaceIndexContract::restoreAtSlot(afterIdx, target, midSlot);
    SpaceIndexContract::buildIndex(afterIdx);
    }

  // 3. del_first_find: del(target) followed by find(queryPos, R, ...).
  runOp(
    "del_first_find",
    [&]() -> double {
      visitCount = 0;
      const auto t0 = Clock::now();
      std::atomic_signal_fence(std::memory_order_acq_rel);
      beforeIdx.del(target);
      SpaceIndexContract::baselineFind(beforeIdx, queryPos, queryRadius, &visitCount, countCb);
      std::atomic_signal_fence(std::memory_order_acq_rel);
      const auto t1 = Clock::now();
      benchCountSink = visitCount;
      return std::chrono::duration<double, std::micro>(t1 - t0).count();
      },
    [&]() {
      if(beforeIdx.size() < n) {
        SpaceIndexContract::restoreAtSlot(beforeIdx, target, midSlot);
        SpaceIndexContract::baselineBuildIndex(beforeIdx);
        }
      },
    [&]() -> double {
      visitCount = 0;
      const auto t0 = Clock::now();
      std::atomic_signal_fence(std::memory_order_acq_rel);
      afterIdx.del(target);
      SpaceIndexContract::find(afterIdx, queryPos, queryRadius, &visitCount, countCb);
      std::atomic_signal_fence(std::memory_order_acq_rel);
      const auto t1 = Clock::now();
      benchCountSink = visitCount;
      return std::chrono::duration<double, std::micro>(t1 - t0).count();
      },
    [&]() {
      if(afterIdx.size() < n) {
        SpaceIndexContract::restoreAtSlot(afterIdx, target, midSlot);
        SpaceIndexContract::buildIndex(afterIdx);
        }
      },
    1u);
  if(beforeIdx.size() < n) {
    SpaceIndexContract::restoreAtSlot(beforeIdx, target, midSlot);
    SpaceIndexContract::baselineBuildIndex(beforeIdx);
    }
  if(afterIdx.size() < n) {
    SpaceIndexContract::restoreAtSlot(afterIdx, target, midSlot);
    SpaceIndexContract::buildIndex(afterIdx);
    }

  // 4. warm_find: find() on already-built index (zero rebuilds).
  runOp(
    "warm_find",
    [&]() -> double {
      visitCount = 0;
      const auto t0 = Clock::now();
      std::atomic_signal_fence(std::memory_order_acq_rel);
      SpaceIndexContract::baselineFind(beforeIdx, queryPos, queryRadius, &visitCount, countCb);
      std::atomic_signal_fence(std::memory_order_acq_rel);
      const auto t1 = Clock::now();
      benchCountSink = visitCount;
      return std::chrono::duration<double, std::micro>(t1 - t0).count();
      },
    [&]() {},
    [&]() -> double {
      visitCount = 0;
      const auto t0 = Clock::now();
      std::atomic_signal_fence(std::memory_order_acq_rel);
      SpaceIndexContract::find(afterIdx, queryPos, queryRadius, &visitCount, countCb);
      std::atomic_signal_fence(std::memory_order_acq_rel);
      const auto t1 = Clock::now();
      benchCountSink = visitCount;
      return std::chrono::duration<double, std::micro>(t1 - t0).count();
      },
    [&]() {},
    0u);

  CHECK(beforeIndexCapBytes == afterIndexCapBytes);
  CHECK(beforeDynamicCapBytes == afterDynamicCapBytes);
  }

void runPairedBenchmarks(World& world) {
  runPairedDatasetBench(world, "1k_static",  1000,  false, 8,  60);
  runPairedDatasetBench(world, "1k_mixed",   1000,  true,  8,  60);
  runPairedDatasetBench(world, "10k_static", 10000, false, 5,  30);
  runPairedDatasetBench(world, "10k_mixed",  10000, true,  5,  30);
  }

} // namespace

int main() {
  // Touch TLS alloc tracker early before any measured scopes.
  g_allocTracker.active = false;

  const fs::path     repoRoot(MODKIT_REPO_ROOT);
  const TempDirGuard tmpGuard{fs::temp_directory_path() / "gothic_world_spaceindex_contract"};

  try {
    prepareStandalonePackage(repoRoot, tmpGuard.path);

    const std::string gameArg = tmpGuard.path.string();
    const std::string coreArg = (repoRoot / "assets" / "engine-core").string();
    const char*       argv[]  = {
      "gothic-world-spaceindex-contract",
      "--game", gameArg.c_str(),
      "--engine-core", coreArg.c_str(),
      "-nomenu",
      "-nointro",
      };

    CommandLine cmd(int(sizeof(argv) / sizeof(argv[0])), argv);
    CHECK(cmd.isStandaloneGame());
    CHECK(cmd.rootPath().empty());

    Resources resources;
    Gothic    gothic;
    gothic.setupGlobalScripts();
    CHECK(gothic.isStandaloneGame());

    {
      auto session = std::make_unique<GameSession>("meadow.zen", gothic.createStandaloneRules());
      auto* world  = session->world();
      CHECK(world != nullptr);
      if(world != nullptr) {
        testLayoutAndInvariants(*world);
        testEquivalenceMatrix(*world);
        runPairedBenchmarks(*world);
        }
    }

    testConsumersNonTied(gothic);
    testConsumersTiedAudit(gothic);
    }
  catch(const std::exception& e) {
    std::fprintf(stderr, "UNCAUGHT EXCEPTION: %s\n", e.what());
    ++failCount;
    }

  if(failCount != 0) {
    std::fprintf(stderr, "gothic-world-spaceindex-contract: %d failure(s)\n", failCount);
    return 1;
    }
  std::printf("gothic-world-spaceindex-contract: ALL PASSED\n");
  return 0;
  }
