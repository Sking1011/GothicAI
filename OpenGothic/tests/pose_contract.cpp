#include "asset/modeltypes.h"
#include "game/serialize.h"
#include "graphics/mesh/animationsolver.h"
#include "graphics/mesh/pose.h"
#include "graphics/mesh/skeleton.h"

#include <Tempest/MemReader>
#include <Tempest/MemWriter>

#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <limits>
#include <string>
#include <string_view>
#include <type_traits>
#include <vector>

static_assert(std::is_copy_constructible_v<Pose> && std::is_copy_assignable_v<Pose>,
              "Pose must preserve value copy semantics");
static_assert(std::is_nothrow_move_constructible_v<Pose> && std::is_nothrow_move_assignable_v<Pose>,
              "Pose must support nothrow move semantics");

namespace {

void require(bool condition, const char* message) {
  if(condition)
    return;
  std::fprintf(stderr, "FAIL: %s\n", message);
  std::exit(EXIT_FAILURE);
  }

Tempest::Matrix4x4 makeTransform(float x, float y, float z, float yawDeg = 0.f) {
  auto m = Tempest::Matrix4x4::mkIdentity();
  m.translate(x, y, z);
  if(yawDeg != 0.f)
    m.rotateOY(yawDeg);
  return m;
  }

bool matricesExact(const Tempest::Matrix4x4& a, const Tempest::Matrix4x4& b) {
  return std::memcmp(a.data(), b.data(), 16 * sizeof(float)) == 0;
  }

bool matricesNear(const Tempest::Matrix4x4& a, const Tempest::Matrix4x4& b, float eps = 1e-3f) {
  for(size_t i = 0; i < 16; ++i) {
    if(!std::isfinite(a.data()[i]) || !std::isfinite(b.data()[i]))
      return false;
    if(std::fabs(a.data()[i] - b.data()[i]) > eps)
      return false;
    }
  return true;
  }

Skeleton makeSkeleton(size_t boneCount, std::string_view name) {
  asset::ModelHierarchy src{};
  src.nodes.reserve(boneCount);
  for(size_t i = 0; i < boneCount; ++i) {
    asset::ModelHierarchyNode node{};
    node.parent_index = i == 0 ? int16_t(-1) : int16_t((i - 1) / 2);
    if(i == 0)
      node.name = "BIP01";
    else if(i == 1)
      node.name = "ZS_RIGHTHAND";
    else if(i == 2)
      node.name = "ZS_LEFTHAND";
    else
      node.name = "BONE_" + std::to_string(i);

    auto local = makeTransform(float(i % 5) * 4.f, float(i + 1) * 3.f, float(i % 3) * 2.f, float(i) * 5.f);
    const float* d = local.data();
    for(unsigned col = 0; col < 4; ++col)
      node.transform.columns[col] = {d[col * 4 + 0], d[col * 4 + 1], d[col * 4 + 2], d[col * 4 + 3]};
    src.nodes.push_back(std::move(node));
    }
  src.bbox.min = {-30.f, 0.f, -30.f};
  src.bbox.max = {30.f, 180.f, 30.f};
  src.collision_bbox = src.bbox;
  return Skeleton(src, nullptr, name);
  }

void testFootprintAndSlabSizing() {
  // Previously Pose embedded 4 fixed [255] bone arrays (~30.8 KiB) plus inline ragdoll vectors (~36 KiB total).
  require(sizeof(Pose) < 8192, "sizeof(Pose) must stay compact without inline [MaxSkeletalNodes] arrays");

  Pose pose;
  require(pose.boneCount() == 0, "empty Pose must report 0 bones");
  require(pose.boneSlabBytes() == 0, "empty Pose must allocate 0 bone slab bytes");
  require(pose.transform() == nullptr, "empty Pose transform() must be null");
  require(!pose.hasRagdollStateAllocated(), "empty Pose must not allocate ragdoll state");
  require(!pose.hasRagdollPose() && !pose.isRagdollBlending(), "empty Pose must not report ragdoll activity");
  require(matricesExact(pose.rootBone(), Tempest::Matrix4x4::mkIdentity()),
          "empty Pose rootBone() must safely return identity");
  require(matricesExact(pose.bone(0), Tempest::Matrix4x4::mkIdentity()),
          "out-of-range Pose::bone() must safely return identity");

  const Skeleton smallSkel = makeSkeleton(6, "POSE_CONTRACT_SMALL.MDS");
  pose.setSkeleton(&smallSkel);
  require(pose.boneCount() == 6, "6-bone skeleton must report 6 bones");
  require(pose.boneSlabBytes() > 0 && pose.boneSlabBytes() <= 1024,
          "6-bone slab must fit within 1 KiB");
  require(!pose.hasRagdollStateAllocated(), "ordinary skeleton setup must not allocate ragdoll state");
  require((reinterpret_cast<uintptr_t>(pose.transform()) % 16u) == 0u,
          "bone transform slab must be 16-byte aligned for SIMD");

  const Skeleton humanSkel = makeSkeleton(45, "POSE_CONTRACT_HUMAN45.MDS");
  pose.setSkeleton(&humanSkel);
  require(pose.boneCount() == 45, "45-bone skeleton must report 45 bones");
  require(pose.boneSlabBytes() > 0 && pose.boneSlabBytes() <= 6144,
          "45-bone slab must stay under 6 KiB (vs ~30.8 KiB fixed [255] arrays)");
  require(!pose.hasRagdollStateAllocated(), "45-bone skeleton setup must not allocate ragdoll state");

  // Switching to nullptr must release the slab completely.
  pose.setSkeleton(nullptr);
  require(pose.boneCount() == 0, "clearing skeleton must reset boneCount to 0");
  require(pose.boneSlabBytes() == 0, "clearing skeleton must free bone slab memory");
  require(pose.transform() == nullptr, "clearing skeleton must null transform()");

  std::printf("Pose footprint: sizeof(Pose)=%zu B, 45-bone slab=%zu B\n",
              sizeof(Pose),
              [&] {
                Pose p;
                p.setSkeleton(&humanSkel);
                return p.boneSlabBytes();
              }());
  }

void testCopyMoveSemantics() {
  const Skeleton skel = makeSkeleton(45, "POSE_CONTRACT_COPY.MDS");
  Pose orig;
  orig.setSkeleton(&skel);
  const auto objA = makeTransform(120.f, 45.f, -310.f, 37.f);
  orig.setObjectMatrix(objA, true);
  const uint64_t revA = orig.revision();
  require(revA > 0, "setObjectMatrix(sync=true) must bump revision");

  Pose copy(orig);
  require(copy.boneCount() == orig.boneCount(), "copy ctor must preserve boneCount");
  require(copy.boneSlabBytes() == orig.boneSlabBytes(), "copy ctor must preserve slab byte size");
  require(copy.transform() != orig.transform(), "copy ctor must allocate independent bone slab");
  for(size_t i = 0; i < orig.boneCount(); ++i)
    require(matricesExact(copy.bone(i), orig.bone(i)), "copy ctor must match bone transforms bit-for-bit");

  const auto objB = makeTransform(-500.f, 12.f, 820.f, 140.f);
  copy.setObjectMatrix(objB, true);
  require(!matricesExact(copy.bone(0), orig.bone(0)), "mutating copy must diverge from original");
  require(orig.revision() == revA, "mutating copy must not touch original revision");

  // Copy assignment reuses existing allocation when capacity suffices.
  const Tempest::Matrix4x4* copyPtrBefore = copy.transform();
  copy = orig;
  require(copy.transform() == copyPtrBefore, "copy assignment of same bone count must reuse slab allocation");
  for(size_t i = 0; i < orig.boneCount(); ++i)
    require(matricesExact(copy.bone(i), orig.bone(i)), "copy assignment must restore transforms bit-for-bit");

  // Move transfers ownership without reallocating.
  const Tempest::Matrix4x4* movedPtr = copy.transform();
  Pose moved(std::move(copy));
  require(moved.transform() == movedPtr, "move ctor must transfer bone slab pointer");
  require(copy.boneSlabBytes() == 0 && copy.boneCount() == 0, "moved-from Pose must hold 0 slab bytes and 0 bones");
  copy.setSkeleton(&skel);
  require(copy.boneCount() == skel.tr.size() && copy.transform() != nullptr,
          "moved-from Pose must support re-attaching the same skeleton");

  Pose moveAssigned;
  moveAssigned = std::move(moved);
  require(moveAssigned.transform() == movedPtr, "move assignment must transfer bone slab pointer");
  require(moved.boneSlabBytes() == 0, "move-assigned-from Pose must hold 0 slab bytes");
  for(size_t i = 0; i < orig.boneCount(); ++i)
    require(matricesExact(moveAssigned.bone(i), orig.bone(i)), "moved Pose must retain exact transforms");
  }

void testLazyRagdollAndZeroLeak() {
  const Skeleton skel = makeSkeleton(45, "POSE_CONTRACT_RAGDOLL.MDS");
  const Skeleton otherSkel = makeSkeleton(6, "POSE_CONTRACT_OTHER.MDS");

  Pose pose;
  pose.setSkeleton(&skel);
  const auto object = makeTransform(12400.f, 320.f, -8900.f, 65.f);
  pose.setObjectMatrix(object, true);
  pose.update(1000, true);
  require(!pose.hasRagdollStateAllocated(), "active pose without ragdoll must keep ragdoll state unallocated");

  // Invalid inputs must not allocate ragdoll state.
  std::vector<Tempest::Matrix4x4> worldBones(pose.transform(), pose.transform() + pose.boneCount());
  require(!pose.setRagdollPose(&otherSkel, worldBones, {0, 1}), "mismatched skeleton must be rejected");
  require(!pose.hasRagdollStateAllocated(), "rejected setRagdollPose must not leave ragdoll state allocated");
  require(!pose.setRagdollPose(&skel, worldBones, {}), "empty physical bone list must be rejected");
  require(!pose.hasRagdollStateAllocated(), "empty bone list must not allocate ragdoll state");
  require(!pose.setRagdollPose(&skel, worldBones, {0}, std::numeric_limits<float>::quiet_NaN()),
          "NaN weight must be rejected");
  require(!pose.hasRagdollStateAllocated(), "NaN weight must not allocate ragdoll state");

  // Shift mapped bones slightly and step multiple ragdoll frames (reusing originScratch).
  std::vector<Tempest::Matrix4x4> shifted = worldBones;
  shifted[0].translate(0.f, -25.f, 0.f);
  shifted[1].translate(12.f, -18.f, 4.f);
  shifted[3].translate(-8.f, -22.f, 10.f);

  require(pose.setRagdollPose(&skel, shifted, {0, 1, 3}, 1.f), "valid ragdoll pose must be accepted");
  require(pose.hasRagdollPose() && pose.hasRagdollStateAllocated(), "ragdoll state must be allocated while active");
  for(uint64_t tick = 1016; tick <= 1080; tick += 16) {
    pose.update(tick, true);
    require(matricesNear(pose.bone(0), shifted[0], 1e-3f), "mapped bone 0 must match physical target");
    require(matricesNear(pose.bone(1), shifted[1], 1e-3f), "mapped bone 1 must match physical target");
    require(matricesNear(pose.bone(3), shifted[3], 1e-3f), "mapped bone 3 must match physical target");
    }

  // Deep copy while ragdolled keeps independent ragdoll state.
  Pose ragCopy(pose);
  require(ragCopy.hasRagdollPose() && ragCopy.hasRagdollStateAllocated(), "copied ragdoll Pose must keep ragdoll state");
  ragCopy.clearRagdollPose(false);
  require(!ragCopy.hasRagdollPose() && !ragCopy.hasRagdollStateAllocated(),
          "clearRagdollPose(false) must immediately free ragdoll state");
  require(pose.hasRagdollPose() && pose.hasRagdollStateAllocated(),
          "clearing copied Pose ragdoll must not affect original");

  // Transition back to animation and verify ragdoll state is freed once recovery finishes.
  pose.clearRagdollPose(true, 1096);
  require(!pose.hasRagdollPose() && pose.isRagdollBlending() && pose.hasRagdollStateAllocated(),
          "blendFromPhysical must transition into ragdoll recovery");
  for(uint64_t tick = 1112; tick <= 2200 && pose.isRagdollBlending(); tick += 16)
    pose.update(tick, true);
  require(!pose.isRagdollBlending(), "ragdoll recovery must converge to completion");
  require(!pose.hasRagdollStateAllocated(), "completed ragdoll recovery must free ragdoll state");
  }

void testSaveLoadRoundTrip() {
  const Skeleton skel = makeSkeleton(45, "POSE_CONTRACT_SAVE.MDS");
  AnimationSolver solver;
  solver.setSkeleton(&skel);

  Pose orig;
  orig.setSkeleton(&skel);
  const auto object = makeTransform(420.f, 80.f, -150.f, 22.f);
  orig.setObjectMatrix(object, true);
  orig.update(2000, true);

  std::vector<Tempest::Matrix4x4> shifted(orig.transform(), orig.transform() + orig.boneCount());
  shifted[0].translate(0.f, -15.f, 0.f);
  shifted[2].translate(6.f, -10.f, -5.f);
  require(orig.setRagdollPose(&skel, shifted, {0, 2}, 1.f), "ragdoll pose for save test must succeed");
  orig.update(2016, true);
  orig.clearRagdollPose(true, 2032);
  orig.update(2048, true);
  require(orig.isRagdollBlending(), "save fixture must be mid-recovery");

  std::vector<uint8_t> bytes;
  {
    Tempest::MemWriter writer(bytes);
    Serialize out(writer);
    out.setEntry("visual");
    orig.save(out);
    out.setEntry("ragdoll-recovery");
    orig.saveRagdollRecovery(out);
    }

  Pose loaded;
  loaded.setSkeleton(&skel);
  loaded.setObjectMatrix(object, true);
  {
    Tempest::MemReader reader(bytes);
    Serialize in(reader);
    require(in.setEntry("visual"), "saved visual entry must exist");
    loaded.load(in, solver);
    require(loaded.boneCount() == orig.boneCount(), "loaded Pose must preserve bone count");
    require(loaded.boneSlabBytes() == orig.boneSlabBytes(), "loaded Pose must keep compact bone slab size");
    for(size_t i = 0; i < orig.boneCount(); ++i)
      require(matricesExact(loaded.bone(i), orig.bone(i)), "loaded Pose transforms must match saved Pose bit-for-bit");
    loaded.update(2048, true);
    require(in.setEntry("ragdoll-recovery"), "saved ragdoll-recovery entry must exist");
    loaded.loadRagdollRecovery(in);
    }

  require(loaded.isRagdollBlending() && loaded.hasRagdollStateAllocated(),
          "loaded recovery must restore ragdoll blending state");
  for(uint64_t tick = 2064; tick <= 3200; tick += 16) {
    orig.update(tick, true);
    loaded.update(tick, true);
    for(size_t i = 0; i < orig.boneCount(); ++i)
      require(matricesNear(loaded.bone(i), orig.bone(i), 1e-3f),
              "reloaded recovery must track original bone transforms");
    if(!orig.isRagdollBlending() && !loaded.isRagdollBlending())
      break;
    }
  require(!orig.isRagdollBlending() && !loaded.isRagdollBlending(), "both recoveries must finish");
  require(!orig.hasRagdollStateAllocated() && !loaded.hasRagdollStateAllocated(),
          "both poses must free ragdoll state after recovery finishes");

  // Non-returning save must not allocate ragdoll state on load.
  std::vector<uint8_t> idleBytes;
  {
    Tempest::MemWriter writer(idleBytes);
    Serialize out(writer);
    out.setEntry("ragdoll-recovery");
    loaded.saveRagdollRecovery(out);
    }
  Pose idle;
  idle.setSkeleton(&skel);
  {
    Tempest::MemReader reader(idleBytes);
    Serialize in(reader);
    require(in.setEntry("ragdoll-recovery"), "idle recovery entry must exist");
    idle.loadRagdollRecovery(in);
    }
  require(!idle.isRagdollBlending() && !idle.hasRagdollStateAllocated(),
          "loading non-returning recovery must leave ragdoll state unallocated");
  }

} // namespace

int main() {
  testFootprintAndSlabSizing();
  testCopyMoveSemantics();
  testLazyRagdollAndZeroLeak();
  testSaveLoadRoundTrip();
  std::printf("Pose contract: all checks passed\n");
  return 0;
  }
