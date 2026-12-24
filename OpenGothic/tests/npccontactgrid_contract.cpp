// Headless CPU-only contract test, white-box invariant audit, 1-to-1 differential
// parity vs BaselineNpcContactGrid (std::unordered_map<uint64_t, std::vector<size_t>>),
// global operator new zero-alloc invariants, live DynamicWorld / NpcBodyList::del
// integration (with and without OPENGOTHIC_NPC_PAIR_BOUNDS_FIRST=0), and paired
// A/B/B/A microbenchmarks for:
//   - NpcContactGrid flat power-of-2 open-addressed CellBucket table + intrusive SlotNode lists
//   - NpcBodyList::del O(1) activeSlot/frozen tombstone deletion & amortized compaction
// (zero Gothic II assets, zero GPU/window).

#include "physics/npccontactgrid.h"
#include "physics/dynamicworld.h"
#include "graphics/mesh/skeleton.h"
#include "asset/modeltypes.h"
#include "asset/worldmesh.h"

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
#include <limits>
#include <memory>
#include <new>
#include <random>
#include <string>
#include <string_view>
#include <type_traits>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>

#if defined(_WIN32)
#include <malloc.h>
#else
#include <sys/wait.h>
#include <unistd.h>
#endif

static_assert(sizeof(NpcContactGrid::CellBucket) == 16,
              "NpcContactGrid::CellBucket must stay 16 bytes");
static_assert(sizeof(NpcContactGrid::SlotNode) == 16,
              "NpcContactGrid::SlotNode must stay 16 bytes");
static_assert(std::is_trivially_copyable_v<NpcContactGrid::CellBucket>,
              "NpcContactGrid::CellBucket must be trivially copyable");
static_assert(std::is_trivially_copyable_v<NpcContactGrid::SlotNode>,
              "NpcContactGrid::SlotNode must be trivially copyable");

namespace {

#if defined(__SANITIZE_ADDRESS__)
#  define GOTHIC_NPCCONTACTGRID_HAS_ASAN 1
#elif defined(__has_feature)
#  if __has_feature(address_sanitizer)
#    define GOTHIC_NPCCONTACTGRID_HAS_ASAN 1
#  else
#    define GOTHIC_NPCCONTACTGRID_HAS_ASAN 0
#  endif
#else
#  define GOTHIC_NPCCONTACTGRID_HAS_ASAN 0
#endif

constexpr bool kAllocCountingEnabled = (GOTHIC_NPCCONTACTGRID_HAS_ASAN == 0);

struct AllocTrackerState final {
  bool     active = false;
  uint64_t count  = 0;
  uint64_t bytes  = 0;
  };

thread_local AllocTrackerState g_allocTracker{};

#if !GOTHIC_NPCCONTACTGRID_HAS_ASAN
void* trackedMallocNoThrow(std::size_t size) noexcept {
  if(size == 0)
    size = 1;
  void* p = std::malloc(size);
  if(p != nullptr && g_allocTracker.active) {
    ++g_allocTracker.count;
    g_allocTracker.bytes += static_cast<uint64_t>(size);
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
  const std::size_t align = std::max(static_cast<std::size_t>(al), sizeof(void*));
  void* p = nullptr;
#if defined(_WIN32)
  p = _aligned_malloc(size, align);
#else
  const std::size_t rounded = ((size + align - 1) / align) * align;
  p = std::aligned_alloc(align, rounded);
#endif
  if(p != nullptr && g_allocTracker.active) {
    ++g_allocTracker.count;
    g_allocTracker.bytes += static_cast<uint64_t>(size);
    }
  return p;
  }

void* trackedAlignedMalloc(std::size_t size, std::align_val_t al) {
  void* p = trackedAlignedMallocNoThrow(size, al);
  if(p == nullptr)
    throw std::bad_alloc();
  return p;
  }

void trackedFree(void* p) noexcept {
  std::free(p);
  }

void trackedAlignedFree(void* p) noexcept {
#if defined(_WIN32)
  _aligned_free(p);
#else
  std::free(p);
#endif
  }
#endif

struct ScopedAllocCounter final {
  bool prevActive = false;
  uint64_t prevCount = 0;
  uint64_t prevBytes = 0;

  ScopedAllocCounter() noexcept {
    prevActive = g_allocTracker.active;
    prevCount  = g_allocTracker.count;
    prevBytes  = g_allocTracker.bytes;
    g_allocTracker.active = true;
    g_allocTracker.count  = 0;
    g_allocTracker.bytes  = 0;
    }

  ~ScopedAllocCounter() noexcept {
    g_allocTracker.active = prevActive;
    g_allocTracker.count  = prevCount;
    g_allocTracker.bytes  = prevBytes;
    }

  uint64_t count() const noexcept { return g_allocTracker.count; }
  uint64_t bytes() const noexcept { return g_allocTracker.bytes; }
  };

int g_failCount = 0;

void expect(bool cond, const char* what, int line) {
  if(!cond) {
    std::fprintf(stderr, "FAIL line %d: %s\n", line, what);
    ++g_failCount;
    }
  }

#define CHECK(expr) expect(bool(expr), #expr, __LINE__)

using Clock = std::chrono::steady_clock;

} // namespace

#if !GOTHIC_NPCCONTACTGRID_HAS_ASAN
void* operator new(std::size_t size) { return trackedMalloc(size); }
void* operator new[](std::size_t size) { return trackedMalloc(size); }
void* operator new(std::size_t size, const std::nothrow_t&) noexcept { return trackedMallocNoThrow(size); }
void* operator new[](std::size_t size, const std::nothrow_t&) noexcept { return trackedMallocNoThrow(size); }
void* operator new(std::size_t size, std::align_val_t al) { return trackedAlignedMalloc(size, al); }
void* operator new[](std::size_t size, std::align_val_t al) { return trackedAlignedMalloc(size, al); }
void* operator new(std::size_t size, std::align_val_t al, const std::nothrow_t&) noexcept { return trackedAlignedMallocNoThrow(size, al); }
void* operator new[](std::size_t size, std::align_val_t al, const std::nothrow_t&) noexcept { return trackedAlignedMallocNoThrow(size, al); }

void operator delete(void* p) noexcept { trackedFree(p); }
void operator delete[](void* p) noexcept { trackedFree(p); }
void operator delete(void* p, std::size_t) noexcept { trackedFree(p); }
void operator delete[](void* p, std::size_t) noexcept { trackedFree(p); }
void operator delete(void* p, const std::nothrow_t&) noexcept { trackedFree(p); }
void operator delete[](void* p, const std::nothrow_t&) noexcept { trackedFree(p); }
void operator delete(void* p, std::align_val_t) noexcept { trackedAlignedFree(p); }
void operator delete[](void* p, std::align_val_t) noexcept { trackedAlignedFree(p); }
void operator delete(void* p, std::size_t, std::align_val_t) noexcept { trackedAlignedFree(p); }
void operator delete[](void* p, std::size_t, std::align_val_t) noexcept { trackedAlignedFree(p); }
void operator delete(void* p, std::align_val_t, const std::nothrow_t&) noexcept { trackedAlignedFree(p); }
void operator delete[](void* p, std::align_val_t, const std::nothrow_t&) noexcept { trackedAlignedFree(p); }
#endif

// White-box invariant verifier via `friend struct NpcContactGridContractAccess;`.
struct NpcContactGridContractAccess final {
  static void verifyInvariants(const NpcContactGrid& g, const char* context) {
    auto fail = [&](const char* detail) {
      std::fprintf(stderr, "INVARIANT FAIL [%s]: %s (nodes=%zu, occupied=%zu, table=%zu)\n",
                   context, detail, g.nodes.size(), g.occupied, g.table.size());
      ++g_failCount;
      };

    if(g.nodes.empty()) {
      if(g.occupied != 0)
        fail("nodes.empty() must imply occupied == 0");
      for(const auto& b : g.table) {
        if(b.head != NpcContactGrid::Invalid) {
          fail("nodes.empty() must have all table buckets Invalid");
          break;
          }
        }
      return;
      }

    const size_t cap = g.table.size();
    if(cap < NpcContactGrid::MinTableCapacity || (cap & (cap - 1u)) != 0u) {
      fail("non-empty grid table.size() must be power of 2 >= 64");
      return;
      }
    if(g.occupied == 0 || g.occupied * 2u > cap) {
      fail("occupied must be in [1, table.size()/2]");
      return;
      }

    const size_t mask = cap - 1u;
    size_t bucketCount = 0;
    std::unordered_set<uint64_t> seenKeys;
    seenKeys.reserve(g.occupied);
    std::vector<uint8_t> seenSlot(g.nodes.size(), 0u);
    size_t totalVisitedSlots = 0;

    for(size_t idx = 0; idx < cap; ++idx) {
      const auto& b = g.table[idx];
      if(b.head == NpcContactGrid::Invalid)
        continue;
      ++bucketCount;
      if(!seenKeys.insert(b.key).second) {
        fail("duplicate cell key in open-addressed table");
        return;
        }
      // Verify Knuth Algorithm R: key must be reachable from its natural slot with zero Invalid holes.
      const size_t found = g.findBucket(b.key);
      if(found != idx) {
        fail("bucket key not reachable at its own slot via linear probe (Knuth-R violation)");
        return;
        }
      size_t probe = static_cast<size_t>(NpcContactGrid::hashKey(b.key)) & mask;
      size_t steps = 0;
      while(probe != idx) {
        if(g.table[probe].head == NpcContactGrid::Invalid) {
          fail("Invalid hole along probe chain before bucket");
          return;
          }
        probe = (probe + 1u) & mask;
        if(++steps > cap) {
          fail("probe loop exceeded table capacity");
          return;
          }
        }

      // Walk intrusive doubly-linked list for this cell.
      uint32_t prev = NpcContactGrid::Invalid;
      uint32_t cur  = b.head;
      size_t chainLen = 0;
      while(cur != NpcContactGrid::Invalid) {
        if(size_t(cur) >= g.nodes.size()) {
          fail("slot index in cell chain out of range");
          return;
          }
        if(seenSlot[cur] != 0u) {
          fail("slot visited more than once (cycle or multi-cell membership)");
          return;
          }
        const auto& node = g.nodes[cur];
        if(node.key != b.key) {
          fail("SlotNode::key disagrees with owning CellBucket::key");
          return;
          }
        if(node.prev != prev) {
          fail("doubly-linked prev pointer mismatch");
          return;
          }
        seenSlot[cur] = 1u;
        ++totalVisitedSlots;
        ++chainLen;
        if(chainLen > g.nodes.size()) {
          fail("chain length exceeds nodes.size()");
          return;
          }
        prev = cur;
        cur  = node.next;
        }
      }

    if(bucketCount != g.occupied)
      fail("actual non-empty bucket count != occupied");
    if(totalVisitedSlots != g.nodes.size())
      fail("total slots reachable from buckets != nodes.size()");
    }
  };

namespace {

// Exact pre-optimization baseline oracle (verbatim original NpcContactGrid).
class BaselineNpcContactGrid final {
  public:
    static constexpr int CellSize = 512;

    void add(float x, float z) {
      const auto k = key(cell(x), cell(z));
      buckets[k].push_back(keys.size());
      keys.push_back(k);
      }

    void move(size_t slot, float x, float z) {
      const auto k = key(cell(x), cell(z));
      if(keys[slot] == k)
        return;
      remove(slot);
      buckets[k].push_back(slot);
      keys[slot] = k;
      }

    void eraseSwap(size_t slot) {
      remove(slot);
      const size_t last = keys.size() - 1;
      if(slot != last) {
        auto& bucket = buckets.at(keys[last]);
        *std::find(bucket.begin(), bucket.end(), last) = slot;
        keys[slot] = keys[last];
        }
      keys.pop_back();
      }

    void candidates(float x, float z, float radius, std::vector<size_t>& out) const {
      candidatesBox(x - radius, x + radius, z - radius, z + radius, out);
      }

    void candidatesBox(float loX, float hiX, float loZ, float hiZ, std::vector<size_t>& out) const {
      out.clear();
      const int x0 = cell(loX - 1.f), x1 = cell(hiX + 1.f), z0 = cell(loZ - 1.f), z1 = cell(hiZ + 1.f);
      for(int iz = z0; iz <= z1; ++iz)
        for(int ix = x0; ix <= x1; ++ix)
          if(auto it = buckets.find(key(ix, iz)); it != buckets.end())
            out.insert(out.end(), it->second.begin(), it->second.end());
      std::sort(out.begin(), out.end());
      }

    size_t estimatedMemoryBytes() const noexcept {
      // Conservative estimate on 64-bit libstdc++/libc++:
      // unordered_map bucket pointer array + per-node (~48 B: next ptr + hash + key + vector{24B})
      // + each vector's heap buffer + keys vector.
      size_t bytes = keys.capacity() * sizeof(uint64_t);
      bytes += buckets.bucket_count() * sizeof(void*);
      for(const auto& kv : buckets)
        bytes += 48u + kv.second.capacity() * sizeof(size_t);
      return bytes;
      }

  private:
    static int cell(float cm) { return int(std::floor(cm / CellSize)); }
    static uint64_t key(int x, int z) { return (uint64_t(uint32_t(x)) << 32) | uint32_t(z); }

    void remove(size_t slot) {
      const auto it = buckets.find(keys[slot]);
      auto& bucket = it->second;
      *std::find(bucket.begin(), bucket.end(), slot) = bucket.back();
      bucket.pop_back();
      if(bucket.empty())
        buckets.erase(it);
      }

    std::unordered_map<uint64_t, std::vector<size_t>> buckets;
    std::vector<uint64_t> keys;
  };

void checkCandidatesParity(const NpcContactGrid& fast, const BaselineNpcContactGrid& base,
                           float loX, float hiX, float loZ, float hiZ,
                           std::vector<size_t>& outFast, std::vector<size_t>& outBase) {
  fast.candidatesBox(loX, hiX, loZ, hiZ, outFast);
  base.candidatesBox(loX, hiX, loZ, hiZ, outBase);
  CHECK(outFast == outBase);
  for(size_t i = 1; i < outFast.size(); ++i)
    CHECK(outFast[i - 1] < outFast[i]);
  }

void testEmptyAndBoundaries() {
  NpcContactGrid fast;
  BaselineNpcContactGrid base;
  std::vector<size_t> outF, outB;

  NpcContactGridContractAccess::verifyInvariants(fast, "initial-empty");
  CHECK(fast.size() == 0);
  CHECK(fast.occupiedCells() == 0);
  CHECK(fast.tableCapacity() == 0);
  CHECK(fast.memoryBytes() == 0);

  if(kAllocCountingEnabled) {
    ScopedAllocCounter ac;
    fast.candidates(0.f, 0.f, 1000.f, outF);
    fast.candidatesBox(-5000.f, 5000.f, -5000.f, 5000.f, outF);
    CHECK(ac.count() == 0);
    }
  checkCandidatesParity(fast, base, -5000.f, 5000.f, -5000.f, 5000.f, outF, outB);

  // Boundary coordinates around 0, +/-512, +/-1024, large +/- coordinates.
  const float coords[][2] = {
    {0.f, 0.f},
    {-0.001f, -0.001f},
    {511.999f, 511.999f},
    {512.f, 512.f},
    {-512.f, -512.f},
    {-512.001f, -512.001f},
    {1024.f, -1024.f},
    {-500000.f, 500000.f},
    {500000.f, -500000.f},
    };
  for(const auto& c : coords) {
    fast.add(c[0], c[1]);
    base.add(c[0], c[1]);
    NpcContactGridContractAccess::verifyInvariants(fast, "boundary-add");
    }

  // Exact +/-1 cm boundary expansion checks.
  checkCandidatesParity(fast, base, 512.5f, 512.5f, 512.5f, 512.5f, outF, outB);
  checkCandidatesParity(fast, base, 513.0f, 513.0f, 513.0f, 513.0f, outF, outB);
  checkCandidatesParity(fast, base, 511.0f, 511.0f, 511.0f, 511.0f, outF, outB);
  checkCandidatesParity(fast, base, 510.9f, 510.9f, 510.9f, 510.9f, outF, outB);
  checkCandidatesParity(fast, base, -1.f, 1.f, -1.f, 1.f, outF, outB);
  checkCandidatesParity(fast, base, -513.f, -511.f, -513.f, -511.f, outF, outB);
  checkCandidatesParity(fast, base, 100.f, -100.f, 100.f, -100.f, outF, outB); // inverted box
  checkCandidatesParity(fast, base, 100.5f, 100.0f, 100.5f, 100.0f, outF, outB); // slightly inverted, +/-1 overlaps
  checkCandidatesParity(fast, base, -600000.f, 600000.f, -600000.f, 600000.f, outF, outB);

  // Move to same cell (no-op) and across cells including key == 0 (cell 0,0).
  fast.move(0, 100.f, 100.f);
  base.move(0, 100.f, 100.f);
  NpcContactGridContractAccess::verifyInvariants(fast, "same-cell-move");
  fast.move(0, -100.f, -100.f);
  base.move(0, -100.f, -100.f);
  NpcContactGridContractAccess::verifyInvariants(fast, "cross-cell-move-from-zero");
  checkCandidatesParity(fast, base, -1000.f, 1000.f, -1000.f, 1000.f, outF, outB);

  // Erase every element down to empty and re-insert.
  while(fast.size() > 0) {
    fast.eraseSwap(0);
    base.eraseSwap(0);
    NpcContactGridContractAccess::verifyInvariants(fast, "drain-to-empty");
    checkCandidatesParity(fast, base, -600000.f, 600000.f, -600000.f, 600000.f, outF, outB);
    }
  CHECK(fast.occupiedCells() == 0);
  fast.add(0.f, 0.f);
  base.add(0.f, 0.f);
  NpcContactGridContractAccess::verifyInvariants(fast, "reinsert-after-drain");
  checkCandidatesParity(fast, base, -10.f, 10.f, -10.f, 10.f, outF, outB);
  }

void testAllEraseSwapTopologies() {
  std::vector<size_t> outF, outB;

  // Topology 1: sole element (s == last == 0).
  {
    NpcContactGrid fast;
    BaselineNpcContactGrid base;
    fast.add(10.f, 10.f);
    base.add(10.f, 10.f);
    fast.eraseSwap(0);
    base.eraseSwap(0);
    NpcContactGridContractAccess::verifyInvariants(fast, "topo1-sole");
    checkCandidatesParity(fast, base, -600.f, 600.f, -600.f, 600.f, outF, outB);
  }

  // Topology 2: 2 elements in SAME cell — both orders: head->s->last and head->last->s.
  // Remember add() prepends to head, so adding 0 then 1 yields chain: head -> 1 -> 0.
  {
    // Case 2a: erase slot 0 (tail), last=1 is head (head -> last -> s).
    NpcContactGrid fast;
    BaselineNpcContactGrid base;
    fast.add(10.f, 10.f); base.add(10.f, 10.f); // slot 0
    fast.add(20.f, 20.f); base.add(20.f, 20.f); // slot 1 (head)
    fast.eraseSwap(0);
    base.eraseSwap(0);
    NpcContactGridContractAccess::verifyInvariants(fast, "topo2a-head-last-s");
    checkCandidatesParity(fast, base, -600.f, 600.f, -600.f, 600.f, outF, outB);
    fast.eraseSwap(0);
    base.eraseSwap(0);
    NpcContactGridContractAccess::verifyInvariants(fast, "topo2a-drain");
  }
  {
    // Case 2b: make chain head -> 0 -> 1 (by moving 0 out & back), then erase slot 0 (head -> s -> last).
    NpcContactGrid fast;
    BaselineNpcContactGrid base;
    fast.add(10.f, 10.f); base.add(10.f, 10.f); // slot 0
    fast.add(20.f, 20.f); base.add(20.f, 20.f); // slot 1 (head)
    fast.move(0, 1000.f, 1000.f); base.move(0, 1000.f, 1000.f);
    fast.move(0, 10.f, 10.f);     base.move(0, 10.f, 10.f); // now head -> 0 -> 1
    fast.eraseSwap(0);
    base.eraseSwap(0);
    NpcContactGridContractAccess::verifyInvariants(fast, "topo2b-head-s-last");
    checkCandidatesParity(fast, base, -600.f, 600.f, -600.f, 600.f, outF, outB);
  }

  // Topology 3 & 4: 4 elements in SAME cell, s & last adjacent in both directions, plus non-adjacent.
  // Adding 0, 1, 2, 3 in same cell produces chain: head -> 3 -> 2 -> 1 -> 0.
  for(size_t eraseIdx = 0; eraseIdx < 4; ++eraseIdx) {
    NpcContactGrid fast;
    BaselineNpcContactGrid base;
    for(int i = 0; i < 4; ++i) {
      fast.add(10.f + float(i), 10.f);
      base.add(10.f + float(i), 10.f);
      }
    fast.eraseSwap(eraseIdx);
    base.eraseSwap(eraseIdx);
    NpcContactGridContractAccess::verifyInvariants(fast, "topo3-same-cell-4");
    checkCandidatesParity(fast, base, -600.f, 600.f, -600.f, 600.f, outF, outB);
    }

  // Topology 5: 5 elements in SAME cell, move slot 2 to head -> head -> 2 -> 4 -> 3 -> 1 -> 0,
  // erase slot 2 (head -> s -> last -> tail).
  {
    NpcContactGrid fast;
    BaselineNpcContactGrid base;
    for(int i = 0; i < 5; ++i) {
      fast.add(10.f, 10.f);
      base.add(10.f, 10.f);
      }
    fast.move(2, 2000.f, 2000.f); base.move(2, 2000.f, 2000.f);
    fast.move(2, 10.f, 10.f);     base.move(2, 10.f, 10.f); // head -> 2 -> 4 -> 3 -> 1 -> 0
    fast.eraseSwap(2);
    base.eraseSwap(2);
    NpcContactGridContractAccess::verifyInvariants(fast, "topo5-head-s-last-tail");
    checkCandidatesParity(fast, base, -600.f, 600.f, -600.f, 600.f, outF, outB);
  }

  // Topology 6: s and last in DIFFERENT cells (head/mid/tail/sole combinations).
  {
    NpcContactGrid fast;
    BaselineNpcContactGrid base;
    // Cell A: slots 0, 1, 2 (head -> 2 -> 1 -> 0)
    // Cell B: slots 3, 4, 5 (head -> 5 -> 4 -> 3)
    for(int i = 0; i < 3; ++i) { fast.add(10.f, 10.f); base.add(10.f, 10.f); }
    for(int i = 0; i < 3; ++i) { fast.add(1000.f, 1000.f); base.add(1000.f, 1000.f); }
    // Erase mid of A (slot 1), last=5 is head of B.
    fast.eraseSwap(1); base.eraseSwap(1);
    NpcContactGridContractAccess::verifyInvariants(fast, "topo6-diff-cells-1");
    checkCandidatesParity(fast, base, -600.f, 2000.f, -600.f, 2000.f, outF, outB);
    // Erase head of A (slot 2), last=4 is head of B.
    fast.eraseSwap(2); base.eraseSwap(2);
    NpcContactGridContractAccess::verifyInvariants(fast, "topo6-diff-cells-2");
    checkCandidatesParity(fast, base, -600.f, 2000.f, -600.f, 2000.f, outF, outB);
    // Erase tail of A (slot 0), last=3 is sole of B (now moved to slot 0).
    fast.eraseSwap(0); base.eraseSwap(0);
    NpcContactGridContractAccess::verifyInvariants(fast, "topo6-diff-cells-3");
    checkCandidatesParity(fast, base, -600.f, 2000.f, -600.f, 2000.f, outF, outB);
  }
  }

void testKnuthRChurnAndDifferentialFuzz() {
  // Part 1: Heavy single-occupancy cell churn (forces dense Knuth-R backward shifts & wrap-around).
  {
    NpcContactGrid fast;
    BaselineNpcContactGrid base;
    std::vector<size_t> outF, outB;
    for(int i = 0; i < 1000; ++i) {
      const float x = float(i % 40) * 512.f + 10.f;
      const float z = float(i / 40) * 512.f + 10.f;
      fast.add(x, z);
      base.add(x, z);
      }
    NpcContactGridContractAccess::verifyInvariants(fast, "knuth-r-fill-1000");

    // Erase every even slot from high to low.
    for(int i = 998; i >= 0; i -= 2) {
      fast.eraseSwap(size_t(i));
      base.eraseSwap(size_t(i));
      }
    NpcContactGridContractAccess::verifyInvariants(fast, "knuth-r-erase-half");
    checkCandidatesParity(fast, base, 0.f, 25000.f, 0.f, 25000.f, outF, outB);

    // Move remaining 500 slots into completely disjoint negative cells, then erase 480.
    for(size_t i = 0; i < fast.size(); ++i) {
      const float x = -float((i % 25) + 1) * 512.f - 5.f;
      const float z = -float((i / 25) + 1) * 512.f - 5.f;
      fast.move(i, x, z);
      base.move(i, x, z);
      }
    NpcContactGridContractAccess::verifyInvariants(fast, "knuth-r-move-500");
    checkCandidatesParity(fast, base, -20000.f, 25000.f, -20000.f, 25000.f, outF, outB);

    for(int i = 0; i < 480; ++i) {
      fast.eraseSwap(0);
      base.eraseSwap(0);
      }
    NpcContactGridContractAccess::verifyInvariants(fast, "knuth-r-drain-480");
    checkCandidatesParity(fast, base, -20000.f, 25000.f, -20000.f, 25000.f, outF, outB);
  }

  // Part 2: 100,000-op randomized differential fuzz vs BaselineNpcContactGrid.
  {
    NpcContactGrid fast;
    BaselineNpcContactGrid base;
    std::mt19937 rng(0x5A17C0DEu);
    std::uniform_real_distribution<float> posDist(-6000.f, 6000.f);
    std::uniform_real_distribution<float> smallStep(-300.f, 300.f);
    std::uniform_real_distribution<float> radDist(0.f, 1100.f);
    std::vector<std::pair<float, float>> coords;
    std::vector<size_t> outF, outB;

    constexpr int kOps = 100000;
    for(int op = 0; op < kOps; ++op) {
      const uint32_t roll = static_cast<uint32_t>(rng() % 100u);
      if(coords.empty() || (roll < 30u && coords.size() < 400u)) {
        const float x = posDist(rng);
        const float z = posDist(rng);
        fast.add(x, z);
        base.add(x, z);
        coords.emplace_back(x, z);
        }
      else if(roll < 60u) {
        const size_t s = rng() % coords.size();
        // Mix small (often same-cell) and large (cross-cell) moves.
        const bool big = (rng() % 3u) == 0u;
        const float x = big ? posDist(rng) : (coords[s].first + smallStep(rng));
        const float z = big ? posDist(rng) : (coords[s].second + smallStep(rng));
        fast.move(s, x, z);
        base.move(s, x, z);
        coords[s] = {x, z};
        }
      else if(roll < 82u) {
        const size_t s = rng() % coords.size();
        fast.eraseSwap(s);
        base.eraseSwap(s);
        coords[s] = coords.back();
        coords.pop_back();
        }
      else {
        const float cx = posDist(rng);
        const float cz = posDist(rng);
        const float r  = radDist(rng);
        fast.candidates(cx, cz, r, outF);
        base.candidates(cx, cz, r, outB);
        if(outF != outB) {
          std::fprintf(stderr, "FUZZ FAIL at op=%d: fast.size=%zu base.size=%zu\n",
                       op, outF.size(), outB.size());
          ++g_failCount;
          return;
          }
        }
      if((op & 4095) == 4095)
        NpcContactGridContractAccess::verifyInvariants(fast, "fuzz-checkpoint");
      }
    NpcContactGridContractAccess::verifyInvariants(fast, "fuzz-final");
  }
  }

void testZeroAllocAndCrowdedTableCap() {
  // 1. Crowded square: 10,000 NPCs in 32 cells must keep tableCapacity() == 64 (1 KB in L1!).
  {
    NpcContactGrid grid;
    for(int i = 0; i < 10000; ++i) {
      const int cellIdx = i & 31;
      const float x = float(cellIdx & 7) * 512.f + float(i % 500);
      const float z = float(cellIdx >> 3) * 512.f + float((i * 7) % 500);
      grid.add(x, z);
      }
    NpcContactGridContractAccess::verifyInvariants(grid, "crowded-10k-32cells");
    CHECK(grid.size() == 10000);
    CHECK(grid.occupiedCells() == 32);
    CHECK(grid.tableCapacity() == 64);

    // Steady-state moves (same-cell & cross-cell within the 32 cells), eraseSwap+add churn,
    // and candidatesBox with reused output buffer must do ZERO heap allocations.
    std::vector<size_t> out;
    out.reserve(10000);
    grid.candidatesBox(0.f, 4096.f, 0.f, 2048.f, out);
    CHECK(out.size() == 10000);

    if(kAllocCountingEnabled) {
      ScopedAllocCounter ac;
      for(int i = 0; i < 2000; ++i) {
        const size_t s = size_t((i * 13) % 10000);
        const int targetCell = (i * 5) & 31;
        const float x = float(targetCell & 7) * 512.f + 123.f;
        const float z = float(targetCell >> 3) * 512.f + 456.f;
        grid.move(s, x, z);
        }
      for(int i = 0; i < 1000; ++i) {
        const size_t s = size_t((i * 29) % 10000);
        grid.eraseSwap(s);
        const int targetCell = (i * 11) & 31;
        grid.add(float(targetCell & 7) * 512.f + 200.f,
                 float(targetCell >> 3) * 512.f + 200.f);
        }
      for(int i = 0; i < 50; ++i) {
        const float x = float(i & 7) * 512.f + 250.f;
        const float z = float((i >> 3) & 3) * 512.f + 250.f;
        grid.candidates(x, z, 250.f, out);
        }
      CHECK(ac.count() == 0);
      if(ac.count() != 0) {
        std::fprintf(stderr, "Expected 0 allocs in steady-state NpcContactGrid, got %llu (%llu B)\n",
                     static_cast<unsigned long long>(ac.count()),
                     static_cast<unsigned long long>(ac.bytes()));
        }
      }
    NpcContactGridContractAccess::verifyInvariants(grid, "crowded-10k-post-churn");
  }
  }

// Live DynamicWorld + NpcBodyList::del integration test (both cells enabled and disabled).
void testDynamicWorldNpcBodyList(bool cellsEnabled) {
  asset::ModelHierarchy hierarchy{};
  hierarchy.collision_bbox.min = {-25.f, 0.f, -25.f};
  hierarchy.collision_bbox.max = {25.f, 180.f, 25.f};
  Skeleton shape(hierarchy, nullptr, "NPCCONTACTGRID_CONTRACT_SHAPE");

  DynamicWorld world(nullptr, asset::WorldMesh{});

  // 1. Exact frozen NPC replacement scenario (mirrors physics_contract_npc.cpp).
  {
    auto first  = world.addGhostObj(&shape);
    auto middle = world.addGhostObj(&shape);
    auto last   = world.addGhostObj(&shape);
    first.setPosition({0.f, 0.f, 0.f});
    middle.setPosition({200.f, 0.f, 0.f});
    last.setPosition({400.f, 0.f, 0.f});
    int idFirst = 1, idMid = 2, idLast = 3;
    auto* npcFirst = reinterpret_cast<Npc*>(&idFirst);
    auto* npcMid   = reinterpret_cast<Npc*>(&idMid);
    auto* npcLast  = reinterpret_cast<Npc*>(&idLast);
    first.setUserPointer(npcFirst);
    middle.setUserPointer(npcMid);
    last.setUserPointer(npcLast);

    world.tick(0);
    world.tick(0); // freeze all three

    // Replace first (calls del on frozen[0]), then move last.
    first = world.addGhostObj(&shape);
    first.setUserPointer(npcFirst);
    first.setPosition({-600.f, 0.f, 0.f});
    last.setPosition({1000.f, 0.f, 0.f});

    CHECK(world.rayNpc({900.f, 90.f, 0.f}, {1100.f, 90.f, 0.f}, nullptr).npcHit == npcLast);
    CHECK(world.rayNpc({100.f, 90.f, 0.f}, {300.f, 90.f, 0.f}, nullptr).npcHit == npcMid);
    CHECK(world.rayNpc({-700.f, 90.f, 0.f}, {-500.f, 90.f, 0.f}, nullptr).npcHit == npcFirst);
    CHECK(world.rayNpc({-50.f, 90.f, 0.f}, {50.f, 90.f, 0.f}, nullptr).npcHit == nullptr);
  }

  // 2. Active & frozen suspendBody / resumeBody / setPosition / ~NpcItem lifecycle.
  {
    constexpr int kCount = 24;
    std::vector<DynamicWorld::NpcItem> items;
    std::vector<int> tokens(kCount, 0);
    items.reserve(kCount);
    for(int i = 0; i < kCount; ++i) {
      items.push_back(world.addGhostObj(&shape));
      items.back().setUserPointer(reinterpret_cast<Npc*>(&tokens[size_t(i)]));
      items.back().setPosition({float(i) * 300.f, 0.f, float(i % 5) * 300.f});
      }
    // Move active items (exercises implSetPosition with cells!=nullptr and cells==nullptr).
    for(int i = 0; i < kCount; ++i)
      items[size_t(i)].setPosition({float(i) * 300.f + 600.f, 0.f, float(i % 5) * 300.f + 600.f});

    // Suspend half while active, resume quarter.
    for(int i = 0; i < kCount; i += 2)
      items[size_t(i)].suspendBody();
    for(int i = 0; i < kCount; i += 4)
      items[size_t(i)].resumeBody();

    // Freeze everything.
    world.tick(0);
    world.tick(0);

    // Move one frozen NPC out of order to set frozenSorted=false, then delete neighbors.
    items[3].setPosition({10000.f, 0.f, 0.f});
    items[1].suspendBody();
    items[5].suspendBody();
    items[7].setLogical(true);
    CHECK(!items[7].hasBody() && items[7].isLogical());
    CHECK(world.rayNpc({9900.f, 90.f, 0.f}, {10100.f, 90.f, 0.f}, nullptr).npcHit ==
          reinterpret_cast<Npc*>(&tokens[3]));
    world.tick(0);
    CHECK(world.rayNpc({9900.f, 90.f, 0.f}, {10100.f, 90.f, 0.f}, nullptr).npcHit ==
          reinterpret_cast<Npc*>(&tokens[3]));
  }

  // 3. Mass freeze-then-delete (2,000 frozen NPCs): exercises amortized compaction (>64 && >=50%)
  //    and full tombstone drain (frozenTombstones == frozen.size()).
  {
    constexpr int kMass = 2000;
    std::vector<DynamicWorld::NpcItem> crowd;
    std::vector<int> tokens(kMass, 0);
    crowd.reserve(kMass);
    for(int i = 0; i < kMass; ++i) {
      crowd.push_back(world.addGhostObj(&shape));
      crowd.back().setUserPointer(reinterpret_cast<Npc*>(&tokens[size_t(i)]));
      crowd.back().setPosition({float(i) * 150.f, 0.f, 0.f});
      }
    world.tick(0);
    world.tick(0); // all 2,000 now frozen & sorted

    // Delete first 1,800 frozen NPCs (triggers multiple compactFrozenTombstones() passes).
    const auto t0 = Clock::now();
    for(int i = 0; i < 1800; ++i)
      crowd[size_t(i)].suspendBody();
    const double usMassDel = std::chrono::duration<double, std::micro>(Clock::now() - t0).count();

    // Survivors [1800..1999] must remain intact and queryable (including moving a survivor).
    const float survX = float(1900) * 150.f;
    CHECK(world.rayNpc({survX - 60.f, 90.f, 0.f}, {survX + 60.f, 90.f, 0.f}, nullptr).npcHit ==
          reinterpret_cast<Npc*>(&tokens[1900]));
    // Deleted NPC must not be hit.
    const float delX = float(500) * 150.f;
    CHECK(world.rayNpc({delX - 60.f, 90.f, 0.f}, {delX + 60.f, 90.f, 0.f}, nullptr).npcHit == nullptr);

    // Move a surviving frozen NPC after compaction to confirm its cached body->frozen index is exact.
    crowd[1900].setPosition({-2500.f, 0.f, 0.f});
    CHECK(world.rayNpc({-2560.f, 90.f, 0.f}, {-2440.f, 90.f, 0.f}, nullptr).npcHit ==
          reinterpret_cast<Npc*>(&tokens[1900]));

    // Delete remaining 200 to drain frozen completely.
    for(int i = 1800; i < kMass; ++i)
      crowd[size_t(i)].suspendBody();
    world.tick(0);

    // Re-add one NPC after full drain to ensure clean state.
    crowd[0].resumeBody();
    crowd[0].setPosition({4200.f, 0.f, 0.f});
    CHECK(world.rayNpc({4140.f, 90.f, 0.f}, {4260.f, 90.f, 0.f}, nullptr).npcHit ==
          reinterpret_cast<Npc*>(&tokens[0]));

    std::printf("DynamicWorld NpcBodyList::del (%s): 1800/2000 frozen suspendBody in %.1f us (%.2f us/npc)\n",
                cellsEnabled ? "cells=ON" : "cells=OFF", usMassDel, usMassDel / 1800.0);
  }
  }

struct BenchStats final {
  double p50 = 0.0;
  double p95 = 0.0;
  };

BenchStats summarize(std::vector<double> samples) {
  std::sort(samples.begin(), samples.end());
  const size_t n = samples.size();
  BenchStats s;
  s.p50 = samples[n / 2];
  s.p95 = samples[(n * 95) / 100];
  return s;
  }

volatile uint64_t g_sink = 0;

inline void mixSink(uint64_t v) noexcept {
  g_sink = g_sink ^ v;
  }

template <class FnA, class FnB>
void runPairedABBA(const char* label, int rounds, FnA&& runBase, FnB&& runFast) {
  // Warmup
  mixSink(runBase());
  mixSink(runFast());

  std::vector<double> baseUs, fastUs;
  baseUs.reserve(size_t(rounds) * 2u);
  fastUs.reserve(size_t(rounds) * 2u);

  for(int r = 0; r < rounds; ++r) {
    auto measure = [](auto&& fn) {
      const auto t0 = Clock::now();
      const uint64_t acc = fn();
      const auto t1 = Clock::now();
      mixSink(acc);
      return std::chrono::duration<double, std::micro>(t1 - t0).count();
      };
    // A B B A
    baseUs.push_back(measure(runBase));
    fastUs.push_back(measure(runFast));
    fastUs.push_back(measure(runFast));
    baseUs.push_back(measure(runBase));
    }

  const auto bs = summarize(std::move(baseUs));
  const auto fs = summarize(std::move(fastUs));
  const double ratio = (fs.p50 > 0.0) ? (bs.p50 / fs.p50) : 0.0;
  std::printf("BENCH %-34s base p50=%8.1f us (p95=%8.1f) | opt p50=%8.1f us (p95=%8.1f) | speedup=%5.2fx\n",
              label, bs.p50, bs.p95, fs.p50, fs.p95, ratio);
  }

void runBenchmarks() {
  std::puts("=== Synthetic paired A/B/B/A microbenchmarks (isolated NpcContactGrid, not full-frame) ===");

  // Footprint comparison at N=10,000 spread (50x50 cells) & crowded (32 cells).
  {
    std::mt19937 rng(0x12345678u);
    std::uniform_real_distribution<float> spreadDist(0.f, 25600.f);
    NpcContactGrid fastSpread, fastCrowded;
    BaselineNpcContactGrid baseSpread, baseCrowded;
    for(int i = 0; i < 10000; ++i) {
      const float sx = spreadDist(rng), sz = spreadDist(rng);
      fastSpread.add(sx, sz);
      baseSpread.add(sx, sz);
      const int c = i & 31;
      const float cx = float(c & 7) * 512.f + float(i % 500);
      const float cz = float(c >> 3) * 512.f + float((i * 7) % 500);
      fastCrowded.add(cx, cz);
      baseCrowded.add(cx, cz);
      }
    std::printf("MEMORY spread_10k  (cells=%zu): base~=%zu B (%.1f B/npc) | opt=%zu B (%.1f B/npc)\n",
                fastSpread.occupiedCells(),
                baseSpread.estimatedMemoryBytes(), double(baseSpread.estimatedMemoryBytes()) / 10000.0,
                fastSpread.memoryBytes(), double(fastSpread.memoryBytes()) / 10000.0);
    std::printf("MEMORY crowded_10k (cells=%zu, table=%zu): base~=%zu B (%.1f B/npc) | opt=%zu B (%.1f B/npc)\n",
                fastCrowded.occupiedCells(), fastCrowded.tableCapacity(),
                baseCrowded.estimatedMemoryBytes(), double(baseCrowded.estimatedMemoryBytes()) / 10000.0,
                fastCrowded.memoryBytes(), double(fastCrowded.memoryBytes()) / 10000.0);
  }

  for(const int n : {1000, 10000, 50000}) {
    std::mt19937 rng(0xBEEF0000u + uint32_t(n));
    const float span = (n == 1000) ? 12000.f : (n == 10000 ? 32000.f : 64000.f);
    std::uniform_real_distribution<float> dist(0.f, span);

    std::vector<std::pair<float, float>> initPos(static_cast<size_t>(n));
    NpcContactGrid fastGrid;
    BaselineNpcContactGrid baseGrid;
    for(int i = 0; i < n; ++i) {
      initPos[size_t(i)] = {dist(rng), dist(rng)};
      fastGrid.add(initPos[size_t(i)].first, initPos[size_t(i)].second);
      baseGrid.add(initPos[size_t(i)].first, initPos[size_t(i)].second);
      }

    // 1. candidatesBox_spread: 500 radius=120cm queries.
    constexpr int kQueries = 500;
    std::vector<std::pair<float, float>> qPos(kQueries);
    for(int i = 0; i < kQueries; ++i)
      qPos[size_t(i)] = initPos[size_t(rng() % uint32_t(n))];
    std::vector<size_t> scratch;
    scratch.reserve(1024);

    char label[64];
    std::snprintf(label, sizeof(label), "candidatesBox_spread_N%d", n);
    runPairedABBA(label, 8,
      [&]() -> uint64_t {
        uint64_t acc = 0;
        for(const auto& q : qPos) {
          baseGrid.candidates(q.first, q.second, 120.f, scratch);
          acc += scratch.size();
          }
        return acc;
        },
      [&]() -> uint64_t {
        uint64_t acc = 0;
        for(const auto& q : qPos) {
          fastGrid.candidates(q.first, q.second, 120.f, scratch);
          acc += scratch.size();
          }
        return acc;
        });

    // 2. move_cross_cell_churn: 10% of NPCs cross cell boundaries per tick (toggling +/-600 cm).
    const int kMoveCount = std::max(100, n / 10);
    std::vector<size_t> moveSlots(static_cast<size_t>(kMoveCount));
    for(int i = 0; i < kMoveCount; ++i)
      moveSlots[size_t(i)] = size_t((uint64_t(i) * 2654435761ull) % uint64_t(n));
    int phaseBase = 0, phaseFast = 0;

    std::snprintf(label, sizeof(label), "move_cross_cell_N%d", n);
    runPairedABBA(label, 8,
      [&]() -> uint64_t {
        const float shift = (phaseBase++ & 1) ? 0.f : 600.f;
        for(size_t s : moveSlots)
          baseGrid.move(s, initPos[s].first + shift, initPos[s].second + shift);
        return uint64_t(moveSlots.size());
        },
      [&]() -> uint64_t {
        const float shift = (phaseFast++ & 1) ? 0.f : 600.f;
        for(size_t s : moveSlots)
          fastGrid.move(s, initPos[s].first + shift, initPos[s].second + shift);
        return uint64_t(moveSlots.size());
        });
    }

  // 3. Crowded market square (2,048 NPCs in 4 cells = 512/cell): 512 freeze/thaw eraseSwap+add churn.
  //    Highlights O(K^2) std::find in std::vector buckets vs O(K) intrusive unlink.
  {
    constexpr int kCrowd = 2048;
    constexpr int kChurn = 512;
    NpcContactGrid fastCrowd;
    BaselineNpcContactGrid baseCrowd;
    for(int i = 0; i < kCrowd; ++i) {
      const float x = float(i & 1) * 512.f + float(i % 400);
      const float z = float((i >> 1) & 1) * 512.f + float((i * 3) % 400);
      fastCrowd.add(x, z);
      baseCrowd.add(x, z);
      }

    runPairedABBA("eraseSwap_add_crowded_2048_4cells", 8,
      [&]() -> uint64_t {
        for(int i = 0; i < kChurn; ++i) {
          const size_t s = size_t((i * 7) % kCrowd);
          baseCrowd.eraseSwap(s);
          baseCrowd.add(float(i & 1) * 512.f + 100.f, float((i >> 1) & 1) * 512.f + 100.f);
          }
        return kChurn;
        },
      [&]() -> uint64_t {
        for(int i = 0; i < kChurn; ++i) {
          const size_t s = size_t((i * 7) % kCrowd);
          fastCrowd.eraseSwap(s);
          fastCrowd.add(float(i & 1) * 512.f + 100.f, float((i >> 1) & 1) * 512.f + 100.f);
          }
        return kChurn;
        });
  }
  }

} // namespace

int main(int argc, char** argv) {
  if(argc >= 2 && std::string_view(argv[1]) == "--no-cells-smoke") {
    testDynamicWorldNpcBodyList(false);
    if(g_failCount != 0) {
      std::fprintf(stderr, "gothic-npccontactgrid-contract (--no-cells-smoke): %d failure(s)\n", g_failCount);
      return EXIT_FAILURE;
      }
    std::puts("PASS gothic-npccontactgrid-contract (--no-cells-smoke)");
    return EXIT_SUCCESS;
    }

#if !defined(_WIN32)
  // Spawn isolated re-exec child at the top of main() before any DynamicWorld/Jolt threads
  // are created so static-init npcPairBoundsFirst sees OPENGOTHIC_NPC_PAIR_BOUNDS_FIRST=0.
  if(argv != nullptr && argv[0] != nullptr) {
    std::fflush(nullptr);
    const pid_t pid = fork();
    CHECK(pid >= 0);
    if(pid == 0) {
      setenv("OPENGOTHIC_NPC_PAIR_BOUNDS_FIRST", "0", 1);
      char arg1[] = "--no-cells-smoke";
      char* childArgv[] = { argv[0], arg1, nullptr };
      execv(argv[0], childArgv);
      _exit(127);
      }
    if(pid > 0) {
      int status = 0;
      CHECK(waitpid(pid, &status, 0) == pid && WIFEXITED(status) && WEXITSTATUS(status) == 0);
      }
    }
#endif

  testEmptyAndBoundaries();
  testAllEraseSwapTopologies();
  testKnuthRChurnAndDifferentialFuzz();
  testZeroAllocAndCrowdedTableCap();
  testDynamicWorldNpcBodyList(true);

  runBenchmarks();

  if(g_failCount != 0) {
    std::fprintf(stderr, "gothic-npccontactgrid-contract: %d failure(s)\n", g_failCount);
    return EXIT_FAILURE;
    }
  std::puts("PASS gothic-npccontactgrid-contract");
  return EXIT_SUCCESS;
  }
