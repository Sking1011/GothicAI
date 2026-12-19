#include "asset/modeltypes.h"
#include "graphics/mesh/pose.h"
#include "graphics/mesh/reach.h"
#include "graphics/mesh/skeleton.h"
#include "graphics/mesh/xsoma_pose.h"

#include <algorithm>
#include <atomic>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <string_view>
#include <thread>
#include <type_traits>
#include <vector>

static_assert(std::is_copy_constructible_v<Reach> && std::is_copy_assignable_v<Reach>,
              "Reach must preserve value copy semantics");
static_assert(std::is_nothrow_move_constructible_v<Reach> && std::is_nothrow_move_assignable_v<Reach>,
              "Reach must support nothrow move semantics");

struct ReachRigContract final {
  static const void* rigPtr(const Reach& r) { return r.rig.get(); }
  };

namespace {

void require(bool condition, const char* message) {
  if(condition)
    return;
  std::fprintf(stderr, "FAIL: %s\n", message);
  std::exit(EXIT_FAILURE);
  }

Tempest::Matrix4x4 makeOffset(float x, float y, float z) {
  auto m = Tempest::Matrix4x4::mkIdentity();
  m.translate(x, y, z);
  return m;
  }

asset::Mat4 toAssetMat4(const Tempest::Matrix4x4& m) {
  asset::Mat4 out{};
  const float* d = m.data();
  for(unsigned col = 0; col < 4; ++col)
    out.columns[col] = {d[col * 4 + 0], d[col * 4 + 1], d[col * 4 + 2], d[col * 4 + 3]};
  return out;
  }

bool matricesExact(const Tempest::Matrix4x4& a, const Tempest::Matrix4x4& b) {
  return std::memcmp(a.data(), b.data(), 16 * sizeof(float)) == 0;
  }

bool matrixFinite(const Tempest::Matrix4x4& m) {
  for(size_t i = 0; i < 16; ++i)
    if(!std::isfinite(m.data()[i]))
      return false;
  return true;
  }

bool probesExact(const Reach::Probe& a, const Reach::Probe& b) {
  return a.valid == b.valid && a.weight == b.weight && a.planted == b.planted &&
         a.gap == b.gap && a.slip == b.slip && a.elbow == b.elbow && a.wrist == b.wrist &&
         a.armLength == b.armLength && a.curl == b.curl &&
         a.forearmTwistDeg == b.forearmTwistDeg && a.clavicleDeg == b.clavicleDeg &&
         a.torsoYawDeg == b.torsoYawDeg && a.torsoPitchDeg == b.torsoPitchDeg &&
         a.pelvisDropCm == b.pelvisDropCm && a.pelvisBackCm == b.pelvisBackCm &&
         a.leadArm == b.leadArm && a.waistActive == b.waistActive &&
         a.combatPullW == b.combatPullW && a.combatPullDeg == b.combatPullDeg;
  }

Tempest::Vec3 posOf(const Tempest::Matrix4x4& m) {
  return {m.at(3, 0), m.at(3, 1), m.at(3, 2)};
  }

Skeleton makeReachSkeleton(size_t totalBones, std::string_view name, bool withArms = true, bool withTwist = false) {
  asset::ModelHierarchy src{};
  auto addNode = [&](int16_t parent, const char* nodeName, float x, float y, float z) -> int16_t {
    asset::ModelHierarchyNode n{};
    n.parent_index = parent;
    n.name         = nodeName;
    n.transform    = toAssetMat4(makeOffset(x, y, z));
    src.nodes.push_back(std::move(n));
    return int16_t(src.nodes.size() - 1);
    };

  const int16_t root   = addNode(-1, "BIP01", 0.f, 95.f, 0.f);
  const int16_t pelvis = addNode(root, "BIP01 PELVIS", 0.f, 0.f, 0.f);
  const int16_t spine  = addNode(pelvis, "BIP01 SPINE", 0.f, 14.f, 0.f);
  const int16_t spine1 = addNode(spine, "BIP01 SPINE1", 0.f, 14.f, 0.f);
  const int16_t spine2 = addNode(spine1, "BIP01 SPINE2", 0.f, 14.f, 0.f);
  const int16_t neck   = addNode(spine2, "BIP01 NECK", 0.f, 14.f, 0.f);
  (void)addNode(neck, "BIP01 HEAD", 0.f, 12.f, 0.f);

  const int16_t lThigh = addNode(pelvis, "BIP01 L THIGH", -10.f, -4.f, 0.f);
  const int16_t lCalf  = addNode(lThigh, "BIP01 L CALF", 0.f, -44.f, 0.f);
  (void)addNode(lCalf, "BIP01 L FOOT", 0.f, -44.f, 0.f);

  const int16_t rThigh = addNode(pelvis, "BIP01 R THIGH", 10.f, -4.f, 0.f);
  const int16_t rCalf  = addNode(rThigh, "BIP01 R CALF", 0.f, -44.f, 0.f);
  (void)addNode(rCalf, "BIP01 R FOOT", 0.f, -44.f, 0.f);

  if(withArms) {
    const int16_t lClav  = addNode(spine2, "BIP01 L CLAVICLE", -6.f, 10.f, 0.f);
    const int16_t lUpper = addNode(lClav,  "BIP01 L UPPERARM", -12.f, -2.f, 0.f);
    const int16_t lFore  = addNode(lUpper, "BIP01 L FOREARM",  -28.f, -4.f, 4.f);
    const int16_t lHand  = addNode(lFore,  "BIP01 L HAND",     -26.f, -4.f, 4.f);
    (void)addNode(lHand, "BIP01 L FINGER0", -9.f, -2.f, 2.f);

    const int16_t rClav  = addNode(spine2, "BIP01 R CLAVICLE", 6.f, 10.f, 0.f);
    const int16_t rUpper = addNode(rClav,  "BIP01 R UPPERARM", 12.f, -2.f, 0.f);
    const int16_t rFore  = addNode(rUpper, "BIP01 R FOREARM",  28.f, -4.f, 4.f);
    const int16_t rHand  = addNode(rFore,  "BIP01 R HAND",     26.f, -4.f, 4.f);
    (void)addNode(rHand, "BIP01 R FINGER0", 9.f, -2.f, 2.f);

    if(withTwist) {
      (void)addNode(lFore, "BIP01 L FOREARM_TWIST", -13.f, -2.f, 2.f);
      (void)addNode(rFore, "BIP01 R FOREARM_TWIST",  13.f, -2.f, 2.f);
      }
    }

  while(src.nodes.size() < totalBones) {
    asset::ModelHierarchyNode extra{};
    extra.parent_index = spine2;
    extra.name         = "EXTRA_BONE_" + std::to_string(src.nodes.size());
    extra.transform    = toAssetMat4(makeOffset(0.f, 1.f, 0.f));
    src.nodes.push_back(std::move(extra));
    }

  src.bbox.min       = {-35.f, 0.f, -35.f};
  src.bbox.max       = { 35.f, 180.f, 35.f};
  src.collision_bbox = src.bbox;
  return Skeleton(src, nullptr, name);
  }

void testFootprintAndSharing() {
  // Previously Reach embedded 21 std::vector<size_t> subtrees inline (~1040 B + 21 heap allocs per Pose).
  require(sizeof(Reach) <= 512, "sizeof(Reach) must stay compact without 21 inline std::vector subtrees");

  const Skeleton skel45  = makeReachSkeleton(45, "REACH_RIG_45.MDS", true, false);
  const Skeleton skel65  = makeReachSkeleton(65, "REACH_RIG_65_TWIST.MDS", true, true);
  const Skeleton skelBad = makeReachSkeleton(20, "REACH_RIG_NOARMS.MDS", false, false);

  // Lazy cache: 0 cached bytes before first Reach::setSkeleton.
  require(skel45.reachRigCache().cachedBytes() == 0, "fresh Skeleton must not allocate Reach::Rig before first bind");
  require(skel65.reachRigCache().cachedBytes() == 0, "fresh 65-bone Skeleton must start with 0 cached bytes");
  const size_t baseCpu45 = skel45.probeCpuBytes();

  Reach r1;
  require(!r1.isValid() && ReachRigContract::rigPtr(r1) == nullptr, "default Reach must be unbound");
  require(r1.upperBone(0) == size_t(-1) && r1.chestBone() == size_t(-1) && r1.footBone(0) == size_t(-1),
          "unbound Reach getters must return sentinel");
  require(r1.armLength() == 0.f && r1.weight() == 0.f, "unbound Reach metrics must be zero");

  r1.setSkeleton(&skel45);
  require(r1.isValid() && ReachRigContract::rigPtr(r1) != nullptr, "45-bone humanoid must build valid Reach::Rig");
  require(r1.armLength() > 40.f, "45-bone humanoid must compute positive arm length");
  const size_t rigBytes45 = skel45.reachRigCache().cachedBytes();
  require(rigBytes45 > 0 && rigBytes45 < 2048, "flat uint16_t Reach::Rig for 45 bones must be compact (< 2 KiB)");
  require(skel45.probeCpuBytes() == baseCpu45 + rigBytes45, "Skeleton::probeCpuBytes must account for cached Reach::Rig");

  // Sharing across multiple Reach and Pose instances: exact same Rig pointer, 0 extra cache bytes.
  Reach r2;
  r2.setSkeleton(&skel45);
  require(ReachRigContract::rigPtr(r2) == ReachRigContract::rigPtr(r1),
          "second Reach bound to same Skeleton must share the exact same immutable Rig");

  Pose p1, p2;
  p1.setSkeleton(&skel45);
  p2.setSkeleton(&skel45);
  require(ReachRigContract::rigPtr(p1.reachIk()) == ReachRigContract::rigPtr(r1),
          "Pose::reachIk() must share the Skeleton's cached Reach::Rig");
  require(ReachRigContract::rigPtr(p2.reachIk()) == ReachRigContract::rigPtr(r1),
          "multiple Pose instances must share the exact same Reach::Rig");
  require(skel45.reachRigCache().cachedBytes() == rigBytes45,
          "repeated binds must not grow cached Rig memory");

  // 65-bone skeleton with forearm twist bones.
  Reach r65;
  r65.setSkeleton(&skel65);
  require(r65.isValid(), "65-bone twist humanoid must bind cleanly");
  require(r65.clavicleBone(0) < 65 && r65.clavicleBone(1) < 65, "clavicles must resolve");
  require(r65.foreTwistBone(0) < 65 && r65.foreTwistBone(1) < 65, "native forearm twist bones must resolve");
  require(r65.chestBone() < 65 && r65.footBone(0) < 65 && r65.footBone(1) < 65, "chest and feet must resolve");
  const size_t rigBytes65 = skel65.reachRigCache().cachedBytes();
  require(rigBytes65 > 0 && rigBytes65 < 2560, "flat Reach::Rig for 65 bones must stay compact");

  // Incompatible skeleton: 0 heap bytes even in cache!
  Reach rBad;
  rBad.setSkeleton(&skelBad);
  require(!rBad.isValid() && ReachRigContract::rigPtr(rBad) == nullptr, "armless skeleton must remain invalid");
  require(skelBad.reachRigCache().cachedBytes() == 0, "incompatible skeleton must allocate 0 cached Rig bytes");
  require(rBad.upperBone(0) == size_t(-1) && rBad.chestBone() == size_t(-1) && rBad.footBone(0) == size_t(-1),
          "incompatible skeleton must return sentinel bone IDs");

  std::printf("Reach footprint: sizeof(Reach)=%zu B, sizeof(Pose)=%zu B, sizeof(XsomaPose)=%zu B, "
              "shared Rig45=%zu B, Rig65=%zu B\n",
              sizeof(Reach), sizeof(Pose), sizeof(XsomaPose), rigBytes45, rigBytes65);
  }

void testRebindCopyMoveAndLifetime() {
  const Skeleton skel45  = makeReachSkeleton(45, "REACH_LIFE_45.MDS", true, false);
  const Skeleton skel65  = makeReachSkeleton(65, "REACH_LIFE_65.MDS", true, true);
  const Skeleton skelBad = makeReachSkeleton(20, "REACH_LIFE_BAD.MDS", false, false);

  Reach r;
  r.setSkeleton(&skel45);
  const void* rig45Ptr = ReachRigContract::rigPtr(r);

  Reach::Input in{};
  in.dt            = 60;
  in.active        = true;
  in.v2            = true;
  in.toward        = {0.f, 0.f, 1.f};
  in.facing        = {0.f, 0.f, 1.f};
  in.approachSpeed = 300.f;
  in.stopping      = true;
  in.free          = {true, true};
  in.target[0]     = {true, true, {-20.f, 130.f, 40.f}, {0.f, 0.f, -1.f}};
  in.target[1]     = {true, true, { 20.f, 130.f, 40.f}, {0.f, 0.f, -1.f}};
  require(r.update(in), "active v2 wall-stop update must request pose rebuild");
  require(r.isActive() && r.weight() > 0.f, "Reach must become active");

  // Value copy shares Rig pointer, isolates dynamic state.
  Reach rCopy(r);
  require(ReachRigContract::rigPtr(rCopy) == rig45Ptr, "Reach copy must share immutable Rig pointer");
  require(rCopy.weight() == r.weight() && rCopy.isActive(), "Reach copy must preserve dynamic state");
  rCopy.setSkeleton(nullptr);
  require(!rCopy.isValid() && r.isValid() && r.isActive(), "clearing copy must not affect original");

  // Move transfers Rig without reallocating.
  Reach rCopy2 = r;
  Reach rMoved(std::move(rCopy2));
  require(ReachRigContract::rigPtr(rMoved) == rig45Ptr && rMoved.isActive(), "move ctor must preserve Rig and state");
  require(!rCopy2.isValid() && ReachRigContract::rigPtr(rCopy2) == nullptr, "moved-from Reach must release Rig");

  // Rebind resets stale dynamic state cleanly.
  r.setSkeleton(&skel65);
  require(r.isValid() && !r.isActive() && r.weight() == 0.f, "rebind to new skeleton must clear dynamic state");
  require(ReachRigContract::rigPtr(r) != rig45Ptr, "rebind must point to new skeleton's Rig");

  r.setSkeleton(&skelBad);
  require(!r.isValid() && ReachRigContract::rigPtr(r) == nullptr, "rebind to invalid skeleton must clear Rig");

  // Temporary Skeleton lifetime safety (shared_ptr<const Rig> survives Skeleton destruction).
  Reach survivor;
  std::vector<Tempest::Matrix4x4> tmpBind;
  {
    const Skeleton tmpSkel = makeReachSkeleton(45, "REACH_TEMP.MDS", true, false);
    survivor.setSkeleton(&tmpSkel);
    tmpBind = tmpSkel.tr;
    require(survivor.isValid(), "survivor must bind to temporary Skeleton");
    }
  require(survivor.isValid() && survivor.armLength() > 40.f, "Rig must stay alive after temporary Skeleton dies");
  require(survivor.update(in), "survivor must update cleanly after Skeleton destruction");
  survivor.apply(tmpBind.data(), tmpBind.size());
  for(const auto& m : tmpBind)
    require(matrixFinite(m), "survivor apply must produce finite matrices");

  // Skeleton copy starts with fresh cache; Skeleton move transfers cache.
  Skeleton skelCopy = skel45;
  require(skelCopy.reachRigCache().cachedBytes() == 0, "copied Skeleton must start with uninitialized Rig cache");
  Reach rFromCopy;
  rFromCopy.setSkeleton(&skelCopy);
  require(rFromCopy.isValid() && ReachRigContract::rigPtr(rFromCopy) != rig45Ptr,
          "copied Skeleton must build its own independent cached Rig");
  const void* copyRigPtr = ReachRigContract::rigPtr(rFromCopy);

  Skeleton skelMoved = std::move(skelCopy);
  require(skelCopy.reachRigCache().cachedBytes() == 0, "moved-from Skeleton must reset cache");
  Reach rFromMoved;
  rFromMoved.setSkeleton(&skelMoved);
  require(ReachRigContract::rigPtr(rFromMoved) == copyRigPtr, "moved Skeleton must retain cached Rig");

  // Skeleton copy assignment must invalidate the destination's previously cached Rig.
  Skeleton skelAssigned = skelBad;
  Reach rAssigned;
  rAssigned.setSkeleton(&skelAssigned);
  require(!rAssigned.isValid(), "destination initially bound to incompatible skeleton must be invalid");
  skelAssigned = skel65;
  require(skelAssigned.reachRigCache().cachedBytes() == 0, "copy assignment must clear destination Rig cache");
  rAssigned.setSkeleton(&skelAssigned);
  require(rAssigned.isValid() && rAssigned.foreTwistBone(0) < 65,
          "re-binding after Skeleton copy assignment must build Rig for the new skeleton");
  const Reach kept65 = rAssigned;
  const void* assigned65Ptr = ReachRigContract::rigPtr(kept65);
  skelAssigned = skel45;
  require(skelAssigned.reachRigCache().cachedBytes() == 0,
          "copy assignment over a valid cached Rig must invalidate it");
  rAssigned.setSkeleton(&skelAssigned);
  require(rAssigned.isValid() && ReachRigContract::rigPtr(rAssigned) != assigned65Ptr &&
          rAssigned.foreTwistBone(0) == size_t(-1) && kept65.foreTwistBone(0) < 65,
          "re-binding after overwriting valid Skeleton must reflect the assigned 45-bone skeleton");
  }

void testConcurrentFirstBind() {
  const Skeleton freshSkel = makeReachSkeleton(65, "REACH_CONCURRENT_65.MDS", true, true);
  constexpr size_t NumThreads = 8;
  std::atomic<bool> go{false};
  std::vector<Reach> results(NumThreads);
  std::vector<std::thread> threads;
  threads.reserve(NumThreads);
  for(size_t t = 0; t < NumThreads; ++t) {
    threads.emplace_back([&, t]() {
      while(!go.load(std::memory_order_acquire)) {}
      results[t].setSkeleton(&freshSkel);
      });
    }
  go.store(true, std::memory_order_release);
  for(auto& th : threads)
    th.join();

  const void* expected = ReachRigContract::rigPtr(results[0]);
  require(expected != nullptr, "concurrent first bind must build a valid Rig");
  for(size_t t = 0; t < NumThreads; ++t) {
    require(results[t].isValid(), "every thread must observe a valid Reach");
    require(ReachRigContract::rigPtr(results[t]) == expected,
            "all concurrent threads must converge to the exact same shared Rig pointer");
    }
  }

void testV1V2FunctionalParity() {
  const Skeleton skel = makeReachSkeleton(65, "REACH_FUNC_65.MDS", true, true);

  // Two independent Reach instances sharing the same Skeleton must produce bit-for-bit identical poses.
  auto runScenario = [&](const Reach::Input& in, int steps, Reach::Probe& outProbe, std::vector<Tempest::Matrix4x4>& outTr) {
    Reach a, b;
    a.setSkeleton(&skel);
    b.setSkeleton(&skel);
    require(ReachRigContract::rigPtr(a) == ReachRigContract::rigPtr(b), "both instances must share Rig");
    auto trA = skel.tr;
    auto trB = skel.tr;
    for(int s = 0; s < steps; ++s) {
      a.update(in);
      b.update(in);
      trA = skel.tr;
      trB = skel.tr;
      a.apply(trA.data(), trA.size());
      b.apply(trB.data(), trB.size());
      }
    for(size_t i = 0; i < trA.size(); ++i) {
      require(matrixFinite(trA[i]), "Reach apply must produce finite transforms");
      require(matricesExact(trA[i], trB[i]), "shared immutable Rig must yield bit-for-bit identical output across instances");
      }
    Reach::Probe pb;
    a.probe(outProbe);
    b.probe(pb);
    require(probesExact(outProbe, pb), "probes must match bit-for-bit");
    outTr = std::move(trA);
    };

  // 1) v1 wall reach
  {
    Reach::Input in{};
    in.dt        = 32;
    in.active    = true;
    in.v2        = false;
    in.toward    = {0.f, 0.f, 1.f};
    in.facing    = {0.f, 0.f, 1.f};
    in.free      = {true, true};
    in.target[0] = {true, true, {-22.f, 130.f, 35.f}, {0.f, 0.f, -1.f}};
    in.target[1] = {true, true, { 22.f, 130.f, 35.f}, {0.f, 0.f, -1.f}};
    Reach::Probe pr;
    std::vector<Tempest::Matrix4x4> tr;
    runScenario(in, 6, pr, tr);
    require(pr.valid && pr.weight[0] > 0.5f && pr.weight[1] > 0.5f, "v1 reach must raise both arms");
    require(pr.elbow[0] > 0.f && pr.elbow[1] > 0.f, "v1 reach must report elbow angle");
    }

  // 2) v2 sprint wall-stop (pelvis brake + foot re-pin + torso + clavicle + forearm twist + finger curl)
  {
    Reach::Input in{};
    in.dt            = 25;
    in.active        = true;
    in.v2            = true;
    in.toward        = {0.f, 0.f, 1.f};
    in.facing        = {0.f, 0.f, 1.f};
    in.approachSpeed = 320.f;
    in.stopping      = true;
    in.free          = {true, true};
    in.target[0]     = {true, true, {-18.f, 128.f, 32.f}, {0.f, 0.f, -1.f}};
    in.target[1]     = {true, true, { 18.f, 128.f, 32.f}, {0.f, 0.f, -1.f}};
    Reach::Probe pr;
    std::vector<Tempest::Matrix4x4> tr;
    runScenario(in, 4, pr, tr);
    require(pr.pelvisDropCm > 0.f && pr.pelvisBackCm > 0.f, "v2 sprint stop must activate pelvis brake");
    require(std::fabs(pr.torsoPitchDeg) > 0.1f, "v2 sprint stop must pitch upper torso");
    Reach ref;
    ref.setSkeleton(&skel);
    const auto f0Before = posOf(skel.tr[ref.footBone(0)]);
    const auto f0After  = posOf(tr[ref.footBone(0)]);
    const float footDrift = std::sqrt((f0After.x - f0Before.x) * (f0After.x - f0Before.x) +
                                      (f0After.y - f0Before.y) * (f0After.y - f0Before.y) +
                                      (f0After.z - f0Before.z) * (f0After.z - f0Before.z));
    require(footDrift < 1.f, "v2 pelvis brake must keep feet pinned via 2-bone leg IK");
    }

  // 3) v2 waist table reach
  {
    Reach::Input in{};
    in.dt            = 30;
    in.active        = true;
    in.v2            = true;
    in.waist         = true;
    in.waistHeight   = 80.f;
    in.approachSpeed = 260.f;
    in.toward        = {0.f, 0.f, 1.f};
    in.facing        = {0.f, 0.f, 1.f};
    in.free          = {true, true};
    in.target[0]     = {true, true, {-20.f, 80.f, 30.f}, {0.f, 1.f, 0.f}};
    in.target[1]     = {true, true, { 20.f, 80.f, 30.f}, {0.f, 1.f, 0.f}};
    Reach::Probe pr;
    std::vector<Tempest::Matrix4x4> tr;
    runScenario(in, 6, pr, tr);
    require(pr.waistActive && pr.torsoPitchDeg > 1.f, "v2 waist reach must engage forward spine lean");
    }

  // 4) v2 combat stance pullback + instant 0 ms combatBusy release
  {
    Reach r;
    r.setSkeleton(&skel);
    Reach::Input in{};
    in.dt           = 50;
    in.v2           = true;
    in.toward       = {0.f, 0.f, 1.f};
    in.facing       = {0.f, 0.f, 1.f};
    in.combatStance = Reach::CombatStance::W1H;
    in.combatWall   = 1.f;
    for(int s = 0; s < 4; ++s) {
      r.update(in);
      auto tr = skel.tr;
      r.apply(tr.data(), tr.size());
      }
    Reach::Probe pr;
    r.probe(pr);
    require(pr.combatPullW > 0.5f && pr.combatPullDeg[1] > 0.f, "v2 1H combat wall proximity must pull back weapon arm");
    in.combatBusy = true;
    r.update(in);
    r.probe(pr);
    require(pr.combatPullW == 0.f && pr.combatPullDeg[1] == 0.f, "combatBusy must drop pullback in 0 ms");
    }
  }

void testBindLatencyBenchmark() {
  using Clock = std::chrono::steady_clock;
  auto bench = [](size_t bones, bool withTwist, const char* label) {
    constexpr size_t Rounds = 25;
    constexpr size_t Batch  = 200;
    std::vector<double> coldNs;
    std::vector<double> warmNs;
    std::vector<double> copyNs;
    coldNs.reserve(Rounds);
    warmNs.reserve(Rounds);
    copyNs.reserve(Rounds);

    const Skeleton warmSkel = makeReachSkeleton(bones, label, true, withTwist);
    Reach primer;
    primer.setSkeleton(&warmSkel);

    for(size_t r = 0; r < Rounds; ++r) {
      // Cold first bind on a fresh Skeleton (measures 1x buildRig)
      const Skeleton coldSkel = makeReachSkeleton(bones, label, true, withTwist);
      Reach coldReach;
      const auto t0 = Clock::now();
      coldReach.setSkeleton(&coldSkel);
      const auto t1 = Clock::now();
      require(coldReach.isValid(), "cold bind must succeed");
      coldNs.push_back(double(std::chrono::duration_cast<std::chrono::nanoseconds>(t1 - t0).count()));

      // Warm cached bind (Batch iterations)
      Reach warmReach;
      const auto t2 = Clock::now();
      for(size_t i = 0; i < Batch; ++i)
        warmReach.setSkeleton(&warmSkel);
      const auto t3 = Clock::now();
      require(warmReach.isValid(), "warm bind must succeed");
      warmNs.push_back(double(std::chrono::duration_cast<std::chrono::nanoseconds>(t3 - t2).count()) / double(Batch));

      // Value copy of bound Reach (Batch iterations)
      Reach dst;
      const auto t4 = Clock::now();
      for(size_t i = 0; i < Batch; ++i)
        dst = warmReach;
      const auto t5 = Clock::now();
      require(dst.isValid(), "copy must preserve validity");
      copyNs.push_back(double(std::chrono::duration_cast<std::chrono::nanoseconds>(t5 - t4).count()) / double(Batch));
      }

    auto pct = [](std::vector<double>& v, double p) {
      std::sort(v.begin(), v.end());
      const size_t idx = std::min(v.size() - 1, size_t(p * double(v.size() - 1)));
      return v[idx];
      };
    std::printf("Reach bind [%s]: cold_first p50=%.1f ns (p95=%.1f ns) | "
                "warm_cached p50=%.1f ns (p95=%.1f ns) | copy p50=%.1f ns (p95=%.1f ns)\n",
                label,
                pct(coldNs, 0.50), pct(coldNs, 0.95),
                pct(warmNs, 0.50), pct(warmNs, 0.95),
                pct(copyNs, 0.50), pct(copyNs, 0.95));
    };

  bench(45, false, "rig45");
  bench(65, true,  "rig65_twist");
  }

} // namespace

int main() {
  testFootprintAndSharing();
  testRebindCopyMoveAndLifetime();
  testConcurrentFirstBind();
  testV1V2FunctionalParity();
  testBindLatencyBenchmark();
  std::printf("Reach rig contract: all checks passed\n");
  return 0;
  }
