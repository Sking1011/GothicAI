// Headless contract test, Baseline parity/error oracle, allocation invariants,
// and paired A/B/B/A microbenchmarks for WorldData::read / WorldData::parseZen
// and gothicglb::utf8ToBytes (zero Gothic II files, zero GPU/window).

#include "worlddata.h"
#include "definitionjson.h"
#include "gothicglb.h"

#include <rapidjson/document.h>
#include <rapidjson/error/en.h>

#include <algorithm>
#include <array>
#include <atomic>
#include <bit>
#include <chrono>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <functional>
#include <limits>
#include <memory>
#include <new>
#include <optional>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <type_traits>
#include <typeinfo>
#include <unordered_map>
#include <utility>
#include <variant>
#include <vector>

#if defined(_WIN32)
#include <malloc.h>
#endif

#if defined(__has_feature)
#  if __has_feature(address_sanitizer)
#    define GOTHIC_WORLDDATA_READ_HAS_ASAN 1
#  endif
#endif
#if !defined(GOTHIC_WORLDDATA_READ_HAS_ASAN) && defined(__SANITIZE_ADDRESS__)
#  define GOTHIC_WORLDDATA_READ_HAS_ASAN 1
#endif
#if !defined(GOTHIC_WORLDDATA_READ_HAS_ASAN)
#  define GOTHIC_WORLDDATA_READ_HAS_ASAN 0
#endif

namespace {

constexpr bool kCanCountAllocs = (GOTHIC_WORLDDATA_READ_HAS_ASAN == 0);

#if !GOTHIC_WORLDDATA_READ_HAS_ASAN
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
  const std::size_t align = std::max(static_cast<std::size_t>(al), sizeof(void*));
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
    g_allocTracker.count = 0;
    g_allocTracker.bytes = 0;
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
#else
struct ScopedAllocCounter final {
  uint64_t& outCount;
  uint64_t& outBytes;

  ScopedAllocCounter(uint64_t& countDst, uint64_t& bytesDst) noexcept
    : outCount(countDst), outBytes(bytesDst) {
    outCount = 0;
    outBytes = 0;
    }

  ~ScopedAllocCounter() noexcept = default;
  ScopedAllocCounter(const ScopedAllocCounter&)            = delete;
  ScopedAllocCounter& operator=(const ScopedAllocCounter&) = delete;
  };
#endif

} // namespace

#if !GOTHIC_WORLDDATA_READ_HAS_ASAN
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
#endif

namespace {

namespace fs = std::filesystem;
using Clock = std::chrono::steady_clock;

volatile uint64_t benchSink = 0;
int g_failCount = 0;

void checkImpl(bool cond, const char* expr, int line) {
  if(!cond) {
    std::fprintf(stderr, "FAIL line %d: %s\n", line, expr);
    ++g_failCount;
    }
  }

#define CHECK(expr) checkImpl(bool(expr), #expr, __LINE__)

template<class T>
inline void doNotOptimize(const T& value) {
#if defined(__clang__) || defined(__GNUC__)
  asm volatile("" : : "g"(&value) : "memory");
#else
  std::atomic_signal_fence(std::memory_order_seq_cst);
  (void)value;
#endif
  }

struct TempDirGuard final {
  fs::path path;
  explicit TempDirGuard(std::string_view prefix) {
    const auto stamp = std::chrono::steady_clock::now().time_since_epoch().count();
    path = fs::temp_directory_path() / (std::string(prefix) + "-" + std::to_string(stamp));
    fs::create_directories(path);
    }
  ~TempDirGuard() {
    std::error_code ec;
    fs::remove_all(path, ec);
    }
  TempDirGuard(const TempDirGuard&)            = delete;
  TempDirGuard& operator=(const TempDirGuard&) = delete;
  };

std::vector<uint8_t> toBytes(std::string_view s) {
  return {reinterpret_cast<const uint8_t*>(s.data()), reinterpret_cast<const uint8_t*>(s.data() + s.size())};
  }

void writeFileText(const fs::path& file, std::string_view text) {
  gothicglb::writeFile(file, text.data(), text.size());
  }

void writeFileBytes(const fs::path& file, const std::vector<uint8_t>& bytes) {
  gothicglb::writeFile(file, bytes.data(), bytes.size());
  }

// ============================================================================
// Faithful pre-edit Baseline oracle (gothicglb::utf8ToBytes + WorldData::read/parseZen)
// ============================================================================
namespace Baseline {

using namespace asset;
using Json = rapidjson::Value;

#if defined(__GNUC__) || defined(__clang__)
[[gnu::noinline]]
#endif
std::string utf8ToBytes(std::string_view s) {
  std::string out;
  for(size_t i = 0; i < s.size(); ++i) {
    const auto c = static_cast<unsigned char>(s[i]);
    if(c < 0x80) {
      out.push_back(char(c));
      continue;
      }
    if((c & 0xE0) == 0xC0 && i + 1 < s.size()) {
      const unsigned cp = ((c & 0x1Fu) << 6) | (static_cast<unsigned char>(s[i + 1]) & 0x3Fu);
      if(cp < 0x100) {
        out.push_back(char(cp));
        ++i;
        continue;
        }
      }
    return std::string(s);
    }
  return out;
  }

#if defined(__GNUC__) || defined(__clang__)
[[gnu::noinline]]
#endif
std::string jsonToString(const Json& v, const char* name) {
  if(!v.IsString())
    gothicglb::reject(std::string(name) + " must be a string");
  return utf8ToBytes(std::string_view(v.GetString(), v.GetStringLength()));
  }

[[noreturn]] void fail(const std::string& reason) {
  throw std::runtime_error("world data: " + reason);
  }
void require(bool ok, const std::string& reason) { if(!ok) fail(reason); }
const Json& member(const Json& obj, const char* name) {
  require(obj.IsObject() && obj.HasMember(name), std::string("missing field ") + name);
  return obj[name];
  }
void array(const Json& v) { require(v.IsArray(), "expected array"); }
void array(const Json& v, size_t count) {
  array(v);
  require(v.Size() == count, "expected array of " + std::to_string(count) + " elements");
  }

template<class E> const std::vector<std::pair<E, const char*>>& enumNames();

template<> const std::vector<std::pair<ShadowType, const char*>>& enumNames<ShadowType>() {
  static const std::vector<std::pair<ShadowType, const char*>> names = {
    {ShadowType::NONE, "NONE"},
    {ShadowType::BLOB, "BLOB"},
    };
  return names;
  }

template<> const std::vector<std::pair<VisualType, const char*>>& enumNames<VisualType>() {
  static const std::vector<std::pair<VisualType, const char*>> names = {
    {VisualType::DECAL, "DECAL"},
    {VisualType::MESH, "MESH"},
    {VisualType::MULTI_RESOLUTION_MESH, "MULTI_RESOLUTION_MESH"},
    {VisualType::PARTICLE_EFFECT, "PARTICLE_EFFECT"},
    {VisualType::AI_CAMERA, "AI_CAMERA"},
    {VisualType::MODEL, "MODEL"},
    {VisualType::MORPH_MESH, "MORPH_MESH"},
    {VisualType::UNKNOWN, "UNKNOWN"},
    };
  return names;
  }

template<> const std::vector<std::pair<SpriteAlignment, const char*>>& enumNames<SpriteAlignment>() {
  static const std::vector<std::pair<SpriteAlignment, const char*>> names = {
    {SpriteAlignment::NONE, "NONE"},
    {SpriteAlignment::YAW, "YAW"},
    {SpriteAlignment::FULL, "FULL"},
    };
  return names;
  }

template<> const std::vector<std::pair<AnimationType, const char*>>& enumNames<AnimationType>() {
  static const std::vector<std::pair<AnimationType, const char*>> names = {
    {AnimationType::NONE, "NONE"},
    {AnimationType::WIND, "WIND"},
    {AnimationType::WIND_ALT, "WIND_ALT"},
    };
  return names;
  }

template<> const std::vector<std::pair<VirtualObjectType, const char*>>& enumNames<VirtualObjectType>() {
  static const std::vector<std::pair<VirtualObjectType, const char*>> names = {
    {VirtualObjectType::UNKNOWN, "UNKNOWN"},
    {VirtualObjectType::zCVob, "zCVob"},
    {VirtualObjectType::zCVobLevelCompo, "zCVobLevelCompo"},
    {VirtualObjectType::oCItem, "oCItem"},
    {VirtualObjectType::oCNpc, "oCNpc"},
    {VirtualObjectType::zCMoverController, "zCMoverController"},
    {VirtualObjectType::zCVobScreenFX, "zCVobScreenFX"},
    {VirtualObjectType::zCVobStair, "zCVobStair"},
    {VirtualObjectType::zCPFXController, "zCPFXController"},
    {VirtualObjectType::zCVobAnimate, "zCVobAnimate"},
    {VirtualObjectType::zCVobLensFlare, "zCVobLensFlare"},
    {VirtualObjectType::zCVobLight, "zCVobLight"},
    {VirtualObjectType::zCVobSpot, "zCVobSpot"},
    {VirtualObjectType::zCVobStartpoint, "zCVobStartpoint"},
    {VirtualObjectType::zCMessageFilter, "zCMessageFilter"},
    {VirtualObjectType::zCCodeMaster, "zCCodeMaster"},
    {VirtualObjectType::zCTriggerWorldStart, "zCTriggerWorldStart"},
    {VirtualObjectType::zCCSCamera, "zCCSCamera"},
    {VirtualObjectType::zCCamTrj_KeyFrame, "zCCamTrj_KeyFrame"},
    {VirtualObjectType::oCTouchDamage, "oCTouchDamage"},
    {VirtualObjectType::zCTriggerUntouch, "zCTriggerUntouch"},
    {VirtualObjectType::zCEarthquake, "zCEarthquake"},
    {VirtualObjectType::oCMOB, "oCMOB"},
    {VirtualObjectType::oCMobInter, "oCMobInter"},
    {VirtualObjectType::oCMobBed, "oCMobBed"},
    {VirtualObjectType::oCMobFire, "oCMobFire"},
    {VirtualObjectType::oCMobLadder, "oCMobLadder"},
    {VirtualObjectType::oCMobSwitch, "oCMobSwitch"},
    {VirtualObjectType::oCMobWheel, "oCMobWheel"},
    {VirtualObjectType::oCMobContainer, "oCMobContainer"},
    {VirtualObjectType::oCMobDoor, "oCMobDoor"},
    {VirtualObjectType::zCTrigger, "zCTrigger"},
    {VirtualObjectType::zCTriggerList, "zCTriggerList"},
    {VirtualObjectType::oCTriggerScript, "oCTriggerScript"},
    {VirtualObjectType::oCTriggerChangeLevel, "oCTriggerChangeLevel"},
    {VirtualObjectType::oCCSTrigger, "oCCSTrigger"},
    {VirtualObjectType::zCMover, "zCMover"},
    {VirtualObjectType::zCVobSound, "zCVobSound"},
    {VirtualObjectType::zCVobSoundDaytime, "zCVobSoundDaytime"},
    {VirtualObjectType::oCZoneMusic, "oCZoneMusic"},
    {VirtualObjectType::oCZoneMusicDefault, "oCZoneMusicDefault"},
    {VirtualObjectType::zCZoneZFog, "zCZoneZFog"},
    {VirtualObjectType::zCZoneZFogDefault, "zCZoneZFogDefault"},
    {VirtualObjectType::zCZoneVobFarPlane, "zCZoneVobFarPlane"},
    {VirtualObjectType::zCZoneVobFarPlaneDefault, "zCZoneVobFarPlaneDefault"},
    };
  return names;
  }

template<> const std::vector<std::pair<CameraMotion, const char*>>& enumNames<CameraMotion>() {
  static const std::vector<std::pair<CameraMotion, const char*>> names = {
    {CameraMotion::UNDEFINED, "UNDEFINED"},
    {CameraMotion::SMOOTH, "SMOOTH"},
    {CameraMotion::LINEAR, "LINEAR"},
    {CameraMotion::STEP, "STEP"},
    {CameraMotion::SLOW, "SLOW"},
    {CameraMotion::FAST, "FAST"},
    {CameraMotion::CUSTOM, "CUSTOM"},
    };
  return names;
  }

template<> const std::vector<std::pair<CameraCoordinateReference, const char*>>& enumNames<CameraCoordinateReference>() {
  static const std::vector<std::pair<CameraCoordinateReference, const char*>> names = {
    {CameraCoordinateReference::WORLD, "WORLD"},
    {CameraCoordinateReference::OBJECT, "OBJECT"},
    };
  return names;
  }

template<> const std::vector<std::pair<CameraLerpType, const char*>>& enumNames<CameraLerpType>() {
  static const std::vector<std::pair<CameraLerpType, const char*>> names = {
    {CameraLerpType::UNDEFINED, "UNDEFINED"},
    {CameraLerpType::PATH, "PATH"},
    {CameraLerpType::PATH_IGNORE_ROLL, "PATH_IGNORE_ROLL"},
    {CameraLerpType::PATH_ROTATION_SAMPLES, "PATH_ROTATION_SAMPLES"},
    };
  return names;
  }

template<> const std::vector<std::pair<CameraLoop, const char*>>& enumNames<CameraLoop>() {
  static const std::vector<std::pair<CameraLoop, const char*>> names = {
    {CameraLoop::NONE, "NONE"},
    {CameraLoop::RESTART, "RESTART"},
    {CameraLoop::PINGPONG, "PINGPONG"},
    };
  return names;
  }

template<> const std::vector<std::pair<LightType, const char*>>& enumNames<LightType>() {
  static const std::vector<std::pair<LightType, const char*>> names = {
    {LightType::POINT, "POINT"},
    {LightType::SPOT, "SPOT"},
    {LightType::RESERVED0, "RESERVED0"},
    {LightType::RESERVED1, "RESERVED1"},
    };
  return names;
  }

template<> const std::vector<std::pair<LightQuality, const char*>>& enumNames<LightQuality>() {
  static const std::vector<std::pair<LightQuality, const char*>> names = {
    {LightQuality::HIGH, "HIGH"},
    {LightQuality::MEDIUM, "MEDIUM"},
    {LightQuality::LOW, "LOW"},
    };
  return names;
  }

template<> const std::vector<std::pair<MessageFilterAction, const char*>>& enumNames<MessageFilterAction>() {
  static const std::vector<std::pair<MessageFilterAction, const char*>> names = {
    {MessageFilterAction::NONE, "NONE"},
    {MessageFilterAction::TRIGGER, "TRIGGER"},
    {MessageFilterAction::UNTRIGGER, "UNTRIGGER"},
    {MessageFilterAction::ENABLE, "ENABLE"},
    {MessageFilterAction::DISABLE, "DISABLE"},
    {MessageFilterAction::TOGGLE, "TOGGLE"},
    };
  return names;
  }

template<> const std::vector<std::pair<MoverMessageType, const char*>>& enumNames<MoverMessageType>() {
  static const std::vector<std::pair<MoverMessageType, const char*>> names = {
    {MoverMessageType::FIXED_DIRECT, "FIXED_DIRECT"},
    {MoverMessageType::FIXED_ORDER, "FIXED_ORDER"},
    {MoverMessageType::NEXT, "NEXT"},
    {MoverMessageType::PREVIOUS, "PREVIOUS"},
    };
  return names;
  }

template<> const std::vector<std::pair<TouchCollisionType, const char*>>& enumNames<TouchCollisionType>() {
  static const std::vector<std::pair<TouchCollisionType, const char*>> names = {
    {TouchCollisionType::NONE, "NONE"},
    {TouchCollisionType::BOX, "BOX"},
    {TouchCollisionType::POINT, "POINT"},
    };
  return names;
  }

template<> const std::vector<std::pair<VNpc::NewsId, const char*>>& enumNames<VNpc::NewsId>() {
  static const std::vector<std::pair<VNpc::NewsId, const char*>> names = {
    {VNpc::NewsId::MURDER, "MURDER"},
    {VNpc::NewsId::ATTACK, "ATTACK"},
    {VNpc::NewsId::THEFT, "THEFT"},
    {VNpc::NewsId::DEFEAT, "DEFEAT"},
    {VNpc::NewsId::NERVE, "NERVE"},
    {VNpc::NewsId::INTERFERE, "INTERFERE"},
    {VNpc::NewsId::HAS_DEFEATED, "HAS_DEFEATED"},
    };
  return names;
  }

template<> const std::vector<std::pair<VNpc::NewsSpread, const char*>>& enumNames<VNpc::NewsSpread>() {
  static const std::vector<std::pair<VNpc::NewsSpread, const char*>> names = {
    {VNpc::NewsSpread::DONT_SPREAD, "DONT_SPREAD"},
    {VNpc::NewsSpread::FRIENDLY_TOWARDS_VICTIM, "FRIENDLY_TOWARDS_VICTIM"},
    {VNpc::NewsSpread::FRIENDLY_TOWARDS_WITNESS, "FRIENDLY_TOWARDS_WITNESS"},
    {VNpc::NewsSpread::FRIENDLY_TOWARDS_OFFENDER, "FRIENDLY_TOWARDS_OFFENDER"},
    {VNpc::NewsSpread::SAME_GUILD_VICTIM, "SAME_GUILD_VICTIM"},
    };
  return names;
  }

template<> const std::vector<std::pair<SoundMaterialType, const char*>>& enumNames<SoundMaterialType>() {
  static const std::vector<std::pair<SoundMaterialType, const char*>> names = {
    {SoundMaterialType::WOOD, "WOOD"},
    {SoundMaterialType::STONE, "STONE"},
    {SoundMaterialType::METAL, "METAL"},
    {SoundMaterialType::LEATHER, "LEATHER"},
    {SoundMaterialType::CLAY, "CLAY"},
    {SoundMaterialType::GLASS, "GLASS"},
    };
  return names;
  }

template<> const std::vector<std::pair<SoundMode, const char*>>& enumNames<SoundMode>() {
  static const std::vector<std::pair<SoundMode, const char*>> names = {
    {SoundMode::LOOP, "LOOP"},
    {SoundMode::ONCE, "ONCE"},
    {SoundMode::RANDOM, "RANDOM"},
    };
  return names;
  }

template<> const std::vector<std::pair<SoundTriggerVolumeType, const char*>>& enumNames<SoundTriggerVolumeType>() {
  static const std::vector<std::pair<SoundTriggerVolumeType, const char*>> names = {
    {SoundTriggerVolumeType::SPHERICAL, "SPHERICAL"},
    {SoundTriggerVolumeType::ELLIPSOIDAL, "ELLIPSOIDAL"},
    };
  return names;
  }

template<> const std::vector<std::pair<MoverBehavior, const char*>>& enumNames<MoverBehavior>() {
  static const std::vector<std::pair<MoverBehavior, const char*>> names = {
    {MoverBehavior::TOGGLE, "TOGGLE"},
    {MoverBehavior::TRIGGER_CONTROL, "TRIGGER_CONTROL"},
    {MoverBehavior::OPEN_TIME, "OPEN_TIME"},
    {MoverBehavior::LOOP, "LOOP"},
    {MoverBehavior::SINGLE_KEYS, "SINGLE_KEYS"},
    };
  return names;
  }

template<> const std::vector<std::pair<MoverLerpType, const char*>>& enumNames<MoverLerpType>() {
  static const std::vector<std::pair<MoverLerpType, const char*>> names = {
    {MoverLerpType::LINEAR, "LINEAR"},
    {MoverLerpType::CURVE, "CURVE"},
    };
  return names;
  }

template<> const std::vector<std::pair<MoverSpeedType, const char*>>& enumNames<MoverSpeedType>() {
  static const std::vector<std::pair<MoverSpeedType, const char*>> names = {
    {MoverSpeedType::CONSTANT, "CONSTANT"},
    {MoverSpeedType::SLOW_START_END, "SLOW_START_END"},
    {MoverSpeedType::SLOW_START, "SLOW_START"},
    {MoverSpeedType::SLOW_END, "SLOW_END"},
    {MoverSpeedType::SEGMENT_SLOW_START_END, "SEGMENT_SLOW_START_END"},
    {MoverSpeedType::SEGMENT_SLOW_START, "SEGMENT_SLOW_START"},
    {MoverSpeedType::SEGMENT_SLOW_END, "SEGMENT_SLOW_END"},
    };
  return names;
  }

template<> const std::vector<std::pair<TriggerBatchMode, const char*>>& enumNames<TriggerBatchMode>() {
  static const std::vector<std::pair<TriggerBatchMode, const char*>> names = {
    {TriggerBatchMode::ALL, "ALL"},
    {TriggerBatchMode::NEXT, "NEXT"},
    {TriggerBatchMode::RANDOM, "RANDOM"},
    };
  return names;
  }

template<> const std::vector<std::pair<AlphaFunction, const char*>>& enumNames<AlphaFunction>() {
  static const std::vector<std::pair<AlphaFunction, const char*>> names = {
    {AlphaFunction::DEFAULT, "DEFAULT"},
    {AlphaFunction::NONE, "NONE"},
    {AlphaFunction::BLEND, "BLEND"},
    {AlphaFunction::ADD, "ADD"},
    {AlphaFunction::SUBTRACT, "SUBTRACT"},
    {AlphaFunction::MULTIPLY, "MULTIPLY"},
    {AlphaFunction::MULTIPLY_ALT, "MULTIPLY_ALT"},
    };
  return names;
  }

template<> const std::vector<std::pair<ObjectType, const char*>>& enumNames<ObjectType>() {
  static const std::vector<std::pair<ObjectType, const char*>> names = {
    {ObjectType::zCVob, "zCVob"},
    {ObjectType::zCVobLevelCompo, "zCVobLevelCompo"},
    {ObjectType::oCItem, "oCItem"},
    {ObjectType::oCNpc, "oCNpc"},
    {ObjectType::zCMoverController, "zCMoverController"},
    {ObjectType::zCVobScreenFX, "zCVobScreenFX"},
    {ObjectType::zCVobStair, "zCVobStair"},
    {ObjectType::zCPFXController, "zCPFXController"},
    {ObjectType::zCVobAnimate, "zCVobAnimate"},
    {ObjectType::zCVobLensFlare, "zCVobLensFlare"},
    {ObjectType::zCVobLight, "zCVobLight"},
    {ObjectType::zCVobSpot, "zCVobSpot"},
    {ObjectType::zCVobStartpoint, "zCVobStartpoint"},
    {ObjectType::zCMessageFilter, "zCMessageFilter"},
    {ObjectType::zCCodeMaster, "zCCodeMaster"},
    {ObjectType::zCTriggerWorldStart, "zCTriggerWorldStart"},
    {ObjectType::zCCSCamera, "zCCSCamera"},
    {ObjectType::zCCamTrj_KeyFrame, "zCCamTrj_KeyFrame"},
    {ObjectType::oCTouchDamage, "oCTouchDamage"},
    {ObjectType::zCTriggerUntouch, "zCTriggerUntouch"},
    {ObjectType::zCEarthquake, "zCEarthquake"},
    {ObjectType::oCMOB, "oCMOB"},
    {ObjectType::oCMobInter, "oCMobInter"},
    {ObjectType::oCMobBed, "oCMobBed"},
    {ObjectType::oCMobFire, "oCMobFire"},
    {ObjectType::oCMobLadder, "oCMobLadder"},
    {ObjectType::oCMobSwitch, "oCMobSwitch"},
    {ObjectType::oCMobWheel, "oCMobWheel"},
    {ObjectType::oCMobContainer, "oCMobContainer"},
    {ObjectType::oCMobDoor, "oCMobDoor"},
    {ObjectType::zCTrigger, "zCTrigger"},
    {ObjectType::zCTriggerList, "zCTriggerList"},
    {ObjectType::oCTriggerScript, "oCTriggerScript"},
    {ObjectType::oCTriggerChangeLevel, "oCTriggerChangeLevel"},
    {ObjectType::oCCSTrigger, "oCCSTrigger"},
    {ObjectType::zCMover, "zCMover"},
    {ObjectType::zCVobSound, "zCVobSound"},
    {ObjectType::zCVobSoundDaytime, "zCVobSoundDaytime"},
    {ObjectType::oCZoneMusic, "oCZoneMusic"},
    {ObjectType::oCZoneMusicDefault, "oCZoneMusicDefault"},
    {ObjectType::zCZoneZFog, "zCZoneZFog"},
    {ObjectType::zCZoneZFogDefault, "zCZoneZFogDefault"},
    {ObjectType::zCZoneVobFarPlane, "zCZoneVobFarPlane"},
    {ObjectType::zCZoneVobFarPlaneDefault, "zCZoneVobFarPlaneDefault"},
    {ObjectType::ignored, "ignored"},
    {ObjectType::unknown, "unknown"},
    {ObjectType::oCNpcTalent, "oCNpcTalent"},
    {ObjectType::zCEventManager, "zCEventManager"},
    {ObjectType::zCDecal, "zCDecal"},
    {ObjectType::zCMesh, "zCMesh"},
    {ObjectType::zCProgMeshProto, "zCProgMeshProto"},
    {ObjectType::zCParticleFX, "zCParticleFX"},
    {ObjectType::zCAICamera, "zCAICamera"},
    {ObjectType::zCModel, "zCModel"},
    {ObjectType::zCMorphMesh, "zCMorphMesh"},
    {ObjectType::oCAIHuman, "oCAIHuman"},
    {ObjectType::oCAIVobMove, "oCAIVobMove"},
    {ObjectType::oCCSPlayer, "oCCSPlayer"},
    {ObjectType::zCSkyControler_Outdoor, "zCSkyControler_Outdoor"},
    {ObjectType::oCWorld, "oCWorld"},
    {ObjectType::zCWayNet, "zCWayNet"},
    {ObjectType::zCWaypoint, "zCWaypoint"},
    {ObjectType::zCMaterial, "zCMaterial"},
    {ObjectType::oCSavegameInfo, "oCSavegameInfo"},
    {ObjectType::oCCSManager, "oCCSManager"},
    {ObjectType::zCCSPoolItem, "zCCSPoolItem"},
    {ObjectType::zCCSBlock, "zCCSBlock"},
    {ObjectType::zCCutscene, "zCCutscene"},
    {ObjectType::zCCSCutsceneContext, "zCCSCutsceneContext"},
    {ObjectType::oCMsgConversation, "oCMsgConversation"},
    {ObjectType::zCCSAtomicBlock, "zCCSAtomicBlock"},
    {ObjectType::zCCSLib, "zCCSLib"},
    {ObjectType::zCCSProps, "zCCSProps"},
    };
  return names;
  }

template<> const std::vector<std::pair<BspTreeType, const char*>>& enumNames<BspTreeType>() {
  static const std::vector<std::pair<BspTreeType, const char*>> names = {
    {BspTreeType::INDOOR, "INDOOR"},
    {BspTreeType::OUTDOOR, "OUTDOOR"},
    };
  return names;
  }

template<class IO> void fields(IO& io, Aabb& v) {
  io("min", v.min);
  io("max", v.max);
  }

template<class IO> void fields(IO& io, MoverKeyframe& v) {
  io("position", v.position);
  io("rotation", v.rotation);
  }

template<class IO> void fields(IO& io, RigidBody& v) {
  io("vel", v.vel);
  io("mode", v.mode);
  io("gravity_enabled", v.gravity_enabled);
  io("gravity_scale", v.gravity_scale);
  io("slide_direction", v.slide_direction);
  }

template<class IO> void fields(IO& io, Visual& v) {
  io("type", v.type);
  io("name", v.name);
  }

template<class IO> void fields(IO& io, VisualDecal& v) {
  fields(io, static_cast<Visual&>(v));
  io("dimension", v.dimension);
  io("offset", v.offset);
  io("two_sided", v.two_sided);
  io("alpha_func", v.alpha_func);
  io("texture_anim_fps", v.texture_anim_fps);
  io("alpha_weight", v.alpha_weight);
  io("ignore_daylight", v.ignore_daylight);
  }

template<class IO> void fields(IO& io, VirtualObject& v) {
  io("type", v.type);
  io("id", v.id);
  io("bbox", v.bbox);
  io("position", v.position);
  io("rotation", v.rotation);
  io("show_visual", v.show_visual);
  io("sprite_camera_facing_mode", v.sprite_camera_facing_mode);
  io("cd_static", v.cd_static);
  io("cd_dynamic", v.cd_dynamic);
  io("vob_static", v.vob_static);
  io("dynamic_shadows", v.dynamic_shadows);
  io("physics_enabled", v.physics_enabled);
  io("anim_mode", v.anim_mode);
  io("bias", v.bias);
  io("ambient", v.ambient);
  io("anim_strength", v.anim_strength);
  io("far_clip_scale", v.far_clip_scale);
  io("preset_name", v.preset_name);
  io("vob_name", v.vob_name);
  io("visual_name", v.visual_name);
  io("associated_visual_type", v.associated_visual_type);
  io("visual_decal", v.visual_decal);
  io("visual", v.visual);
  io("ai", v.ai);
  io("event_manager", v.event_manager);
  io("sleep_mode", v.sleep_mode);
  io("next_on_timer", v.next_on_timer);
  io("rigid_body", v.rigid_body);
  io("children", v.children);
  }

template<class IO> void fields(IO& io, EventManager& v) {
  io("cleared", v.cleared);
  io("active", v.active);
  io("cutscene", v.cutscene);
  }

template<class IO> void fields(IO& io, AiHuman& v) {
  io("water_level", v.water_level);
  io("floor_y", v.floor_y);
  io("water_y", v.water_y);
  io("ceil_y", v.ceil_y);
  io("feet_y", v.feet_y);
  io("head_y", v.head_y);
  io("fall_dist_y", v.fall_dist_y);
  io("fall_start_y", v.fall_start_y);
  io("npc", v.npc);
  io("walk_mode", v.walk_mode);
  io("weapon_mode", v.weapon_mode);
  io("wmode_ast", v.wmode_ast);
  io("wmode_select", v.wmode_select);
  io("change_weapon", v.change_weapon);
  io("action_mode", v.action_mode);
  }

template<class IO> void fields(IO& io, AiMove& v) {
  io("vob", v.vob);
  io("owner", v.owner);
  }

template<class IO> void fields(IO& io, VCameraTrajectoryFrame& v) {
  fields(io, static_cast<VirtualObject&>(v));
  io("time", v.time);
  io("roll_angle", v.roll_angle);
  io("fov_scale", v.fov_scale);
  io("motion_type", v.motion_type);
  io("motion_type_fov", v.motion_type_fov);
  io("motion_type_roll", v.motion_type_roll);
  io("motion_type_time_scale", v.motion_type_time_scale);
  io("tension", v.tension);
  io("cam_bias", v.cam_bias);
  io("continuity", v.continuity);
  io("time_scale", v.time_scale);
  io("time_fixed", v.time_fixed);
  io("original_pose", v.original_pose);
  }

template<class IO> void fields(IO& io, VCutsceneCamera& v) {
  fields(io, static_cast<VirtualObject&>(v));
  io("trajectory_for", v.trajectory_for);
  io("target_trajectory_for", v.target_trajectory_for);
  io("loop_mode", v.loop_mode);
  io("lerp_mode", v.lerp_mode);
  io("ignore_for_vob_rotation", v.ignore_for_vob_rotation);
  io("ignore_for_vob_rotation_target", v.ignore_for_vob_rotation_target);
  io("adapt", v.adapt);
  io("ease_first", v.ease_first);
  io("ease_last", v.ease_last);
  io("total_duration", v.total_duration);
  io("auto_focus_vob", v.auto_focus_vob);
  io("auto_player_movable", v.auto_player_movable);
  io("auto_untrigger_last", v.auto_untrigger_last);
  io("auto_untrigger_last_delay", v.auto_untrigger_last_delay);
  io("position_count", v.position_count);
  io("target_count", v.target_count);
  io("trajectory_frames", v.trajectory_frames);
  io("target_frames", v.target_frames);
  io("paused", v.paused);
  io("started", v.started);
  io("goto_time_mode", v.goto_time_mode);
  io("cs_time", v.cs_time);
  }

template<class IO> void fields(IO& io, LightPreset& v) {
  io("preset", v.preset);
  io("light_type", v.light_type);
  io("range", v.range);
  io("color", v.color);
  io("cone_angle", v.cone_angle);
  io("is_static", v.is_static);
  io("quality", v.quality);
  io("lensflare_fx", v.lensflare_fx);
  io("on", v.on);
  io("range_animation_scale", v.range_animation_scale);
  io("range_animation_fps", v.range_animation_fps);
  io("range_animation_smooth", v.range_animation_smooth);
  io("color_animation_list", v.color_animation_list);
  io("color_animation_fps", v.color_animation_fps);
  io("color_animation_smooth", v.color_animation_smooth);
  io("can_move", v.can_move);
  }

template<class IO> void fields(IO& io, VLight& v) {
  fields(io, static_cast<VirtualObject&>(v));
  fields(io, static_cast<LightPreset&>(v));
  }

template<class IO> void fields(IO& io, VAnimate& v) {
  fields(io, static_cast<VirtualObject&>(v));
  io("start_on", v.start_on);
  io("s_is_running", v.s_is_running);
  }

template<class IO> void fields(IO& io, VItem& v) {
  fields(io, static_cast<VirtualObject&>(v));
  io("instance", v.instance);
  io("s_amount", v.s_amount);
  io("s_flags", v.s_flags);
  }

template<class IO> void fields(IO& io, VLensFlare& v) {
  fields(io, static_cast<VirtualObject&>(v));
  io("fx", v.fx);
  }

template<class IO> void fields(IO& io, VParticleEffectController& v) {
  fields(io, static_cast<VirtualObject&>(v));
  io("pfx_name", v.pfx_name);
  io("kill_when_done", v.kill_when_done);
  io("initially_running", v.initially_running);
  }

template<class IO> void fields(IO& io, VMessageFilter& v) {
  fields(io, static_cast<VirtualObject&>(v));
  io("target", v.target);
  io("on_trigger", v.on_trigger);
  io("on_untrigger", v.on_untrigger);
  }

template<class IO> void fields(IO& io, VCodeMaster& v) {
  fields(io, static_cast<VirtualObject&>(v));
  io("target", v.target);
  io("ordered", v.ordered);
  io("first_false_is_failure", v.first_false_is_failure);
  io("failure_target", v.failure_target);
  io("untriggered_cancels", v.untriggered_cancels);
  io("slaves", v.slaves);
  io("s_num_triggered_slaves", v.s_num_triggered_slaves);
  }

template<class IO> void fields(IO& io, VMoverController& v) {
  fields(io, static_cast<VirtualObject&>(v));
  io("target", v.target);
  io("message", v.message);
  io("key", v.key);
  }

template<class IO> void fields(IO& io, VTouchDamage& v) {
  fields(io, static_cast<VirtualObject&>(v));
  io("damage", v.damage);
  io("barrier", v.barrier);
  io("blunt", v.blunt);
  io("edge", v.edge);
  io("fire", v.fire);
  io("fly", v.fly);
  io("magic", v.magic);
  io("point", v.point);
  io("fall", v.fall);
  io("repeat_delay_sec", v.repeat_delay_sec);
  io("volume_scale", v.volume_scale);
  io("collision", v.collision);
  }

template<class IO> void fields(IO& io, VEarthquake& v) {
  fields(io, static_cast<VirtualObject&>(v));
  io("radius", v.radius);
  io("duration", v.duration);
  io("amplitude", v.amplitude);
  }

template<class IO> void fields(IO& io, VNpc::Talent& v) {
  io("talent", v.talent);
  io("value", v.value);
  io("skill", v.skill);
  }

template<class IO> void fields(IO& io, VNpc::Slot& v) {
  io("used", v.used);
  io("name", v.name);
  io("item", v.item);
  io("in_inventory", v.in_inventory);
  }

template<class IO> void fields(IO& io, VNpc::News& v) {
  io("told", v.told);
  io("spread_time", v.spread_time);
  io("spread_type", v.spread_type);
  io("news_id", v.news_id);
  io("gossip", v.gossip);
  io("guild_victim", v.guild_victim);
  io("witness_name", v.witness_name);
  io("offender_name", v.offender_name);
  io("victim_name", v.victim_name);
  }

template<class IO> void fields(IO& io, VNpc& v) {
  fields(io, static_cast<VirtualObject&>(v));
  io("npc_instance", v.npc_instance);
  io("model_scale", v.model_scale);
  io("model_fatness", v.model_fatness);
  io("overlays", v.overlays);
  io("flags", v.flags);
  io("guild", v.guild);
  io("guild_true", v.guild_true);
  io("level", v.level);
  io("xp", v.xp);
  io("xp_next_level", v.xp_next_level);
  io("lp", v.lp);
  io("talents", v.talents);
  io("fight_tactic", v.fight_tactic);
  io("fight_mode", v.fight_mode);
  io("wounded", v.wounded);
  io("mad", v.mad);
  io("mad_time", v.mad_time);
  io("player", v.player);
  io("attributes", v.attributes);
  io("hit_chance", v.hit_chance);
  io("missions", v.missions);
  io("start_ai_state", v.start_ai_state);
  io("aivar", v.aivar);
  io("script_waypoint", v.script_waypoint);
  io("attitude", v.attitude);
  io("attitude_temp", v.attitude_temp);
  io("name_nr", v.name_nr);
  io("move_lock", v.move_lock);
  io("packed", v.packed);
  io("news", v.news);
  io("items", v.items);
  io("slots", v.slots);
  io("current_state_valid", v.current_state_valid);
  io("current_state_name", v.current_state_name);
  io("current_state_index", v.current_state_index);
  io("current_state_is_routine", v.current_state_is_routine);
  io("next_state_valid", v.next_state_valid);
  io("next_state_name", v.next_state_name);
  io("next_state_index", v.next_state_index);
  io("next_state_is_routine", v.next_state_is_routine);
  io("last_ai_state", v.last_ai_state);
  io("has_routine", v.has_routine);
  io("routine_changed", v.routine_changed);
  io("routine_overlay", v.routine_overlay);
  io("routine_overlay_count", v.routine_overlay_count);
  io("walkmode_routine", v.walkmode_routine);
  io("weaponmode_routine", v.weaponmode_routine);
  io("start_new_routine", v.start_new_routine);
  io("ai_state_driven", v.ai_state_driven);
  io("ai_state_pos", v.ai_state_pos);
  io("current_routine", v.current_routine);
  io("respawn", v.respawn);
  io("respawn_time", v.respawn_time);
  io("protection", v.protection);
  io("bs_interruptable_override", v.bs_interruptable_override);
  io("npc_type", v.npc_type);
  io("spell_mana", v.spell_mana);
  io("carry_vob", v.carry_vob);
  io("enemy", v.enemy);
  }

template<class IO> void fields(IO& io, VMovableObject& v) {
  fields(io, static_cast<VirtualObject&>(v));
  io("name", v.name);
  io("hp", v.hp);
  io("damage", v.damage);
  io("movable", v.movable);
  io("takable", v.takable);
  io("focus_override", v.focus_override);
  io("material", v.material);
  io("visual_destroyed", v.visual_destroyed);
  io("owner", v.owner);
  io("owner_guild", v.owner_guild);
  io("destroyed", v.destroyed);
  }

template<class IO> void fields(IO& io, VInteractiveObject& v) {
  fields(io, static_cast<VMovableObject&>(v));
  io("state_count", v.state_count);
  io("target", v.target);
  io("item", v.item);
  io("condition_function", v.condition_function);
  io("on_state_change_function", v.on_state_change_function);
  io("rewind", v.rewind);
  }

template<class IO> void fields(IO& io, VFire& v) {
  fields(io, static_cast<VInteractiveObject&>(v));
  io("slot", v.slot);
  io("vob_tree", v.vob_tree);
  }

template<class IO> void fields(IO& io, VContainer& v) {
  fields(io, static_cast<VInteractiveObject&>(v));
  io("locked", v.locked);
  io("key", v.key);
  io("pick_string", v.pick_string);
  io("contents", v.contents);
  io("s_items", v.s_items);
  }

template<class IO> void fields(IO& io, VDoor& v) {
  fields(io, static_cast<VInteractiveObject&>(v));
  io("locked", v.locked);
  io("key", v.key);
  io("pick_string", v.pick_string);
  }

template<class IO> void fields(IO& io, VSound& v) {
  fields(io, static_cast<VirtualObject&>(v));
  io("volume", v.volume);
  io("mode", v.mode);
  io("random_delay", v.random_delay);
  io("random_delay_var", v.random_delay_var);
  io("initially_playing", v.initially_playing);
  io("ambient3d", v.ambient3d);
  io("obstruction", v.obstruction);
  io("cone_angle", v.cone_angle);
  io("volume_type", v.volume_type);
  io("radius", v.radius);
  io("sound_name", v.sound_name);
  io("s_is_running", v.s_is_running);
  io("s_is_allowed_to_run", v.s_is_allowed_to_run);
  }

template<class IO> void fields(IO& io, VSoundDaytime& v) {
  fields(io, static_cast<VSound&>(v));
  io("start_time", v.start_time);
  io("end_time", v.end_time);
  io("sound_name2", v.sound_name2);
  }

template<class IO> void fields(IO& io, VTrigger& v) {
  fields(io, static_cast<VirtualObject&>(v));
  io("flags", v.flags);
  io("filter_flags", v.filter_flags);
  io("target", v.target);
  io("start_enabled", v.start_enabled);
  io("send_untrigger", v.send_untrigger);
  io("react_to_on_trigger", v.react_to_on_trigger);
  io("react_to_on_touch", v.react_to_on_touch);
  io("react_to_on_damage", v.react_to_on_damage);
  io("respond_to_object", v.respond_to_object);
  io("respond_to_pc", v.respond_to_pc);
  io("respond_to_npc", v.respond_to_npc);
  io("vob_target", v.vob_target);
  io("max_activation_count", v.max_activation_count);
  io("retrigger_delay_sec", v.retrigger_delay_sec);
  io("damage_threshold", v.damage_threshold);
  io("fire_delay_sec", v.fire_delay_sec);
  io("s_next_time_triggerable", v.s_next_time_triggerable);
  io("s_count_can_be_activated", v.s_count_can_be_activated);
  io("s_other_vob", v.s_other_vob);
  io("s_is_enabled", v.s_is_enabled);
  }

template<class IO> void fields(IO& io, VMover& v) {
  fields(io, static_cast<VTrigger&>(v));
  io("behavior", v.behavior);
  io("touch_blocker_damage", v.touch_blocker_damage);
  io("stay_open_time_sec", v.stay_open_time_sec);
  io("locked", v.locked);
  io("auto_link", v.auto_link);
  io("auto_rotate", v.auto_rotate);
  io("speed", v.speed);
  io("lerp_mode", v.lerp_mode);
  io("speed_mode", v.speed_mode);
  io("keyframes", v.keyframes);
  io("sfx_open_start", v.sfx_open_start);
  io("sfx_open_end", v.sfx_open_end);
  io("sfx_transitioning", v.sfx_transitioning);
  io("sfx_close_start", v.sfx_close_start);
  io("sfx_close_end", v.sfx_close_end);
  io("sfx_lock", v.sfx_lock);
  io("sfx_unlock", v.sfx_unlock);
  io("sfx_use_locked", v.sfx_use_locked);
  io("s_act_key_pos_delta", v.s_act_key_pos_delta);
  io("s_act_keyframe_f", v.s_act_keyframe_f);
  io("s_act_keyframe", v.s_act_keyframe);
  io("s_next_keyframe", v.s_next_keyframe);
  io("s_move_speed_unit", v.s_move_speed_unit);
  io("s_advance_dir", v.s_advance_dir);
  io("s_mover_state", v.s_mover_state);
  io("s_trigger_event_count", v.s_trigger_event_count);
  io("s_stay_open_time_dest", v.s_stay_open_time_dest);
  }

template<class IO> void fields(IO& io, VTriggerList::Target& v) {
  io("name", v.name);
  io("delay", v.delay);
  }

template<class IO> void fields(IO& io, VTriggerList& v) {
  fields(io, static_cast<VTrigger&>(v));
  io("mode", v.mode);
  io("targets", v.targets);
  io("s_act_target", v.s_act_target);
  io("s_send_on_trigger", v.s_send_on_trigger);
  }

template<class IO> void fields(IO& io, VTriggerScript& v) {
  fields(io, static_cast<VTrigger&>(v));
  io("function", v.function);
  }

template<class IO> void fields(IO& io, VTriggerChangeLevel& v) {
  fields(io, static_cast<VTrigger&>(v));
  io("level_name", v.level_name);
  io("start_vob", v.start_vob);
  }

template<class IO> void fields(IO& io, VTriggerWorldStart& v) {
  fields(io, static_cast<VirtualObject&>(v));
  io("target", v.target);
  io("fire_once", v.fire_once);
  io("s_has_fired", v.s_has_fired);
  }

template<class IO> void fields(IO& io, VTriggerUntouch& v) {
  fields(io, static_cast<VirtualObject&>(v));
  io("target", v.target);
  }

template<class IO> void fields(IO& io, VZoneMusic& v) {
  fields(io, static_cast<VirtualObject&>(v));
  io("enabled", v.enabled);
  io("priority", v.priority);
  io("ellipsoid", v.ellipsoid);
  io("reverb", v.reverb);
  io("volume", v.volume);
  io("loop", v.loop);
  io("s_local_enabled", v.s_local_enabled);
  io("s_day_entrance_done", v.s_day_entrance_done);
  io("s_night_entrance_done", v.s_night_entrance_done);
  }

template<class IO> void fields(IO& io, VZoneFarPlane& v) {
  fields(io, static_cast<VirtualObject&>(v));
  io("vob_far_plane_z", v.vob_far_plane_z);
  io("inner_range_percentage", v.inner_range_percentage);
  }

template<class IO> void fields(IO& io, VZoneFog& v) {
  fields(io, static_cast<VirtualObject&>(v));
  io("range_center", v.range_center);
  io("inner_range_percentage", v.inner_range_percentage);
  io("color", v.color);
  io("fade_out_sky", v.fade_out_sky);
  io("override_color", v.override_color);
  }

template<class IO> void fields(IO& io, ConversationMessageEvent& v) {
  io("type", v.type);
  io.subtitle(v.text);
  io("name", v.name);
  io("high_priority", v.high_priority);
  io("used", v.used);
  io("deleted", v.deleted);
  }

template<class IO> void fields(IO& io, CutsceneAtomicBlock& v) {
  io("message", v.message);
  io("synchronized", v.synchronized);
  }

template<class IO> void fields(IO& io, CutsceneBlock& v) {
  io("name", v.name);
  io("block", v.block);
  }

template<class IO> void fields(IO& io, Cutscene& v) {
  fields(io, static_cast<CutsceneBlock&>(v));
  }

template<class IO> void fields(IO& io, CutsceneProps& v) {
  io("name", v.name);
  io("global", v.global);
  io("loop", v.loop);
  io("has_to_be_triggered", v.has_to_be_triggered);
  io("distance", v.distance);
  io("range", v.range);
  io("locked_block_count", v.locked_block_count);
  io("run_behaviour", v.run_behaviour);
  io("run_behaviour_value", v.run_behaviour_value);
  io("stage_name", v.stage_name);
  io("script_function_on_stop", v.script_function_on_stop);
  }

template<class IO> void fields(IO& io, CutsceneContext& v) {
  fields(io, static_cast<Cutscene&>(v));
  io("props", v.props);
  io("role_count", v.role_count);
  io("role_vob_count", v.role_vob_count);
  io("npc", v.npc);
  io("main_role", v.main_role);
  io("is_cutscene", v.is_cutscene);
  io("reference", v.reference);
  io("actual_block", v.actual_block);
  io("alt_stage", v.alt_stage);
  io("stage", v.stage);
  io("was_triggered", v.was_triggered);
  }

template<class IO> void fields(IO& io, WayPoint& v) {
  io("name", v.name);
  io("water_depth", v.water_depth);
  io("under_water", v.under_water);
  io("position", v.position);
  io("direction", v.direction);
  io("free_point", v.free_point);
  }

template<class IO> void fields(IO& io, WorldChunkSource& v) {
  io("world", v.world);
  io("size", v.size);
  io("crc32", v.crc32);
  }

template<class IO> void fields(IO& io, BspSector& v) {
  io("name", v.name);
  io("node_indices", v.node_indices);
  io("portal_polygon_indices", v.portal_polygon_indices);
  }

template<class IO> void fields(IO& io, WayNet& v) {
  io("points", v.points);
  std::vector<std::array<uint32_t, 2>> edges;
  io("edges", edges);
  for(const auto& e : edges) {
    require(e[0] < v.points.size() && e[1] < v.points.size(), "waypoint edge outside points");
    v.edges.emplace_back(v.points[e[0]], v.points[e[1]]);
    }
  }

#define BASELINE_WORLD_DATA_OBJECTS(X) \
  X(oCNpcTalent, VNpc::Talent) \
  X(zCEventManager, EventManager) \
  X(zCDecal, VisualDecal) \
  X(zCMesh, VisualMesh) \
  X(zCProgMeshProto, VisualMultiResolutionMesh) \
  X(zCParticleFX, VisualParticleEffect) \
  X(zCAICamera, VisualCamera) \
  X(zCModel, VisualModel) \
  X(zCMorphMesh, VisualMorphMesh) \
  X(oCAIHuman, AiHuman) \
  X(oCAIVobMove, AiMove) \
  X(zCVobLevelCompo, VLevel) \
  X(zCVobStartpoint, VStartPoint) \
  X(zCVobStair, VStair) \
  X(zCVobSpot, VSpot) \
  X(zCVob, VirtualObject) \
  X(zCVobScreenFX, VScreenEffect) \
  X(zCCSCamera, VCutsceneCamera) \
  X(zCCamTrj_KeyFrame, VCameraTrajectoryFrame) \
  X(zCVobAnimate, VAnimate) \
  X(zCZoneVobFarPlane, VZoneFarPlane) \
  X(zCZoneVobFarPlaneDefault, VZoneFarPlaneDefault) \
  X(zCZoneZFogDefault, VZoneFogDefault) \
  X(zCZoneZFog, VZoneFog) \
  X(zCVobLensFlare, VLensFlare) \
  X(oCItem, VItem) \
  X(zCTrigger, VTrigger) \
  X(oCCSTrigger, VCutsceneTrigger) \
  X(oCMOB, VMovableObject) \
  X(oCMobInter, VInteractiveObject) \
  X(oCMobLadder, VLadder) \
  X(oCMobSwitch, VSwitch) \
  X(oCMobWheel, VWheel) \
  X(oCMobBed, VBed) \
  X(oCMobFire, VFire) \
  X(oCMobContainer, VContainer) \
  X(oCMobDoor, VDoor) \
  X(zCPFXController, VParticleEffectController) \
  X(zCVobLight, VLight) \
  X(zCVobSound, VSound) \
  X(zCVobSoundDaytime, VSoundDaytime) \
  X(oCZoneMusic, VZoneMusic) \
  X(oCZoneMusicDefault, VZoneMusicDefault) \
  X(zCMessageFilter, VMessageFilter) \
  X(zCCodeMaster, VCodeMaster) \
  X(zCTriggerList, VTriggerList) \
  X(oCTriggerScript, VTriggerScript) \
  X(zCMover, VMover) \
  X(oCTriggerChangeLevel, VTriggerChangeLevel) \
  X(zCTriggerWorldStart, VTriggerWorldStart) \
  X(oCTouchDamage, VTouchDamage) \
  X(zCTriggerUntouch, VTriggerUntouch) \
  X(zCEarthquake, VEarthquake) \
  X(zCMoverController, VMoverController) \
  X(oCNpc, VNpc) \
  X(zCCutscene, Cutscene) \
  X(zCCSCutsceneContext, CutsceneContext) \
  X(zCCSBlock, CutsceneBlock) \
  X(zCCSAtomicBlock, CutsceneAtomicBlock) \
  X(oCMsgConversation, ConversationMessageEvent) \
  X(zCCSProps, CutsceneProps) \
  X(zCWayNet, WayNet) \
  X(zCWaypoint, WayPoint)

template<class IO> void objectFields(IO& io, Object& v) {
  switch(v.get_object_type()) {
#define VISIT(tag, cpp) case ObjectType::tag: { \
    auto* typed = dynamic_cast<cpp*>(&v); \
    require(typed != nullptr, std::string("class/type mismatch: ") + #tag); \
    fields(io, *typed); return; }
    BASELINE_WORLD_DATA_OBJECTS(VISIT)
#undef VISIT
    default:
      if(typeid(v) == typeid(Visual)) { fields(io, static_cast<Visual&>(v)); return; }
      fail(std::string("unsupported archive class ") + typeid(v).name() + " (type " +
           std::to_string(int(v.get_object_type())) + ")");
    }
  }

std::shared_ptr<Object> makeObject(const std::string& name) {
#define MAKE(tag, cpp) if(name == #tag) return std::make_shared<cpp>();
  BASELINE_WORLD_DATA_OBJECTS(MAKE)
#undef MAKE
  if(name == "Visual") return std::make_shared<Visual>();
  fail("unknown archive class " + name);
  }

struct ReadContext {
  std::unordered_map<uint64_t, std::shared_ptr<Object>> objects;
  bool legacySubtitles = false;
  };

struct JsonReader {
  static constexpr bool reading = true;
  ReadContext& context;
  const Json& in;

  void subtitle(std::string& text) {
    const auto& v = member(in, "text");
    text = context.legacySubtitles ? GothicText::fromWindows1251(DefinitionJson::bytes(v), true)
                                   : DefinitionJson::string(v);
    }

  template<class T> void operator()(const char* name, T& v) {
    try { value(member(in, name), v); }
    catch(const std::exception& e) { fail(std::string(name) + ": " + e.what()); }
    }
  template<class T> void value(const Json& j, T& v) {
    if constexpr(std::is_same_v<T, bool>) {
      require(j.IsBool(), "expected boolean"); v = j.GetBool();
      }
    else if constexpr(std::is_integral_v<T>) {
      if constexpr(std::is_unsigned_v<T>) {
        require(j.IsUint64() && j.GetUint64() <= std::numeric_limits<T>::max(), "unsigned integer out of range");
        v = static_cast<T>(j.GetUint64());
        } else {
        require(j.IsInt64() && j.GetInt64() >= std::numeric_limits<T>::min() &&
                j.GetInt64() <= std::numeric_limits<T>::max(), "integer out of range");
        v = static_cast<T>(j.GetInt64());
        }
      }
    else if constexpr(std::is_enum_v<T>) {
      if(j.IsString()) {
        for(const auto& [e, name] : enumNames<T>()) if(j == name) { v = e; return; }
        fail("unknown enum name " + std::string(j.GetString()));
        }
      std::underlying_type_t<T> raw{};
      value(j, raw);
      v = static_cast<T>(raw);
      }
    else {
      require(j.IsObject(), "expected object");
      JsonReader reader{context, j}; fields(reader, v);
      }
    }
  void value(const Json& j, float& v) {
    require(j.IsNumber(), "expected float");
    v = float(j.GetDouble());
    require(std::isfinite(v), "float out of range");
    }
  void value(const Json& j, std::string& v) {
    require(j.IsString(), "expected string");
    v = Baseline::jsonToString(j, "string");
    }
  template<class T> void value(const Json& j, std::vector<T>& v) {
    array(j); v.resize(j.Size());
    for(rapidjson::SizeType i = 0; i < j.Size(); ++i) value(j[i], v[i]);
    }
  template<class T, size_t N> void value(const Json& j, T (&v)[N]) {
    array(j, N); for(unsigned i = 0; i < N; ++i) value(j[i], v[i]);
    }
  template<class T, size_t N> void value(const Json& j, std::array<T, N>& v) {
    array(j, N); for(unsigned i = 0; i < N; ++i) value(j[i], v[i]);
    }
  template<class T> void value(const Json& j, std::optional<T>& v) {
    if(j.IsNull()) v.reset(); else value(j, v.emplace());
    }
  template<class T> void value(const Json& j, std::unique_ptr<T>& v) {
    if(j.IsNull()) v.reset(); else { v = std::make_unique<T>(); value(j, *v); }
    }
  template<class T> void value(const Json& j, std::weak_ptr<T>& v) {
    std::shared_ptr<T> p; value(j, p); v = p;
    }
  template<class T> void value(const Json& j, std::shared_ptr<T>& v) {
    if(j.IsNull()) { v.reset(); return; }
    require(j.IsObject(), "expected archive object");
    std::shared_ptr<Object> p;
    uint64_t id = 0;
    if(j.HasMember("ref")) {
      value(j["ref"], id);
      require(context.objects.count(id) != 0, "unresolved object reference " + std::to_string(id));
      p = context.objects.at(id);
      } else {
      value(member(j, "object_id"), id);
      std::string name; value(member(j, "class"), name);
      p = makeObject(name);
      require(context.objects.emplace(id, p).second, "duplicate object_id " + std::to_string(id));
      JsonReader reader{context, j}; objectFields(reader, *p);
      }
    v = std::dynamic_pointer_cast<T>(p);
    require(v != nullptr, "object reference has the wrong class");
    }
  void value(const Json& j, Vec2& v) { array(j, 2); value(j[0], v.x); value(j[1], v.y); }
  void value(const Json& j, Vec3& v) { array(j, 3); value(j[0], v.x); value(j[1], v.y); value(j[2], v.z); }
  void value(const Json& j, Quat& v) { array(j, 4); value(j[0], v.x); value(j[1], v.y); value(j[2], v.z); value(j[3], v.w); }
  void value(const Json& j, Color& v) { array(j, 4); value(j[0], v.r); value(j[1], v.g); value(j[2], v.b); value(j[3], v.a); }
  void value(const Json& j, Mat3& v) {
    float rows[3][3]{}; value(j, rows);
    for(unsigned r = 0; r < 3; ++r) for(unsigned c = 0; c < 3; ++c) v[c][r] = rows[r][c];
    }
  void value(const Json& j, Mat4& v) {
    float rows[4][4]{}; value(j, rows);
    for(unsigned r = 0; r < 4; ++r) for(unsigned c = 0; c < 4; ++c) v[c][r] = rows[r][c];
    }
  void value(const Json& j, std::variant<std::shared_ptr<CutsceneAtomicBlock>, std::shared_ptr<CutsceneBlock>>& v) {
    std::shared_ptr<Object> p; value(j, p);
    if(auto a = std::dynamic_pointer_cast<CutsceneAtomicBlock>(p)) v = a;
    else {
      auto b = std::dynamic_pointer_cast<CutsceneBlock>(p);
      require(b != nullptr, "invalid cutscene block"); v = b;
      }
    }
  };

rapidjson::Document document(const std::vector<uint8_t>& bytes, const std::string& what) {
  rapidjson::Document d;
  d.Parse<rapidjson::kParseFullPrecisionFlag | rapidjson::kParseValidateEncodingFlag>(
      reinterpret_cast<const char*>(bytes.data()), bytes.size());
  require(!d.HasParseError(), what + ": JSON error at " + std::to_string(d.GetErrorOffset()) +
          ": " + rapidjson::GetParseError_En(d.GetParseError()));
  require(d.IsObject(), what + ": expected object");
  const auto& version = member(d, "format");
  require(version.IsInt() && (version.GetInt() == 1 || (version.GetInt() == 2 && d.HasMember("kind") &&
          d["kind"] == "cutscene_library")), what + ": unsupported format");
  return d;
  }

rapidjson::Document document(const fs::path& path) {
  return document(gothicglb::readFile(path), path.string());
  }

void sameSource(const WorldChunkSource& a, const WorldChunkSource& b) {
  require(a.world == b.world && a.size == b.size && a.crc32 == b.crc32, "source name, size or CRC32 differs");
  }

std::vector<WorldData::Room> readRooms(const fs::path& file, size_t sectorCount) {
  const auto bytes = gothicglb::readFile(file);
  require(bytes.size() >= 12 && std::equal(bytes.begin(), bytes.begin() + 4, "GWRM"), "rooms.bin: invalid GWRM header");
  size_t at = 4;
  auto u32 = [&]() {
    require(at + 4 <= bytes.size(), "rooms.bin: truncated u32");
    uint32_t v = 0;
    for(unsigned i = 0; i < 4; ++i) v |= uint32_t(bytes[at++]) << (8 * i);
    return v;
    };
  auto vec = [&](Vec3& v) {
    for(unsigned i = 0; i < 3; ++i) {
      v[i] = std::bit_cast<float>(u32());
      require(std::isfinite(v[i]), "rooms.bin: non-finite coordinate");
      }
    };
  require(u32() == 1, "rooms.bin: unsupported version");
  const auto count = u32();
  require(count == sectorCount, "rooms.bin: room/sector count differs");
  require(count <= (bytes.size() - at) / 28, "rooms.bin: truncated rooms");
  std::vector<WorldData::Room> rooms(count);
  for(auto& room : rooms) {
    vec(room.min); vec(room.max);
    const auto triangles = u32();
    require(triangles <= (bytes.size() - at) / 36, "rooms.bin: truncated triangles");
    room.triangles.resize(triangles);
    for(auto& triangle : room.triangles)
      for(auto& point : triangle.point) vec(point);
    }
  require(at == bytes.size(), "rooms.bin: trailing bytes");
  return rooms;
  }

void readBsp(BspTree& bsp, const fs::path& file) {
  const auto bytes = gothicglb::readFile(file);
  require(bytes.size() >= 16 && std::equal(bytes.begin(), bytes.begin() + 4, "GWBS"), "bsp.bin: invalid GWBS header");
  size_t at = 4;
  auto u32 = [&]() {
    require(at + 4 <= bytes.size(), "bsp.bin: truncated u32");
    uint32_t v = 0;
    for(unsigned i = 0; i < 4; ++i) v |= uint32_t(bytes[at++]) << (8 * i);
    return v;
    };
  auto f32 = [&]() { return std::bit_cast<float>(u32()); };
  require(u32() == 1, "bsp.bin: unsupported version");
  const auto count = u32();
  require(count <= (bytes.size() - 16) / 53, "bsp.bin: truncated nodes");
  bsp.nodes.resize(count);
  for(auto& n : bsp.nodes) {
    for(unsigned i = 0; i < 3; ++i) n.bbox.min[i] = f32();
    for(unsigned i = 0; i < 3; ++i) n.bbox.max[i] = f32();
    for(unsigned i = 0; i < 4; ++i) n.plane[i] = f32();
    n.front_index = std::bit_cast<int32_t>(u32());
    n.back_index  = std::bit_cast<int32_t>(u32());
    n.parent_index = std::bit_cast<int32_t>(u32());
    n.lod = bytes.at(at++);
    for(const auto i : {n.front_index, n.back_index, n.parent_index})
      require(i == -1 || (i >= 0 && uint32_t(i) < count), "bsp.bin: node reference out of range");
    }
  const auto leaves = u32();
  require(leaves == (bytes.size() - at) / 4 && static_cast<uint64_t>(at) + uint64_t(leaves) * 4u == static_cast<uint64_t>(bytes.size()),
          "bsp.bin: invalid leaf count or trailing bytes");
  for(uint32_t i = 0; i < leaves; ++i) {
    const auto n = u32();
    require(n < count && bsp.nodes[n].is_leaf(), "bsp.bin: leaf reference is not a leaf node");
    bsp.leaf_node_indices.push_back(n);
    }
  }

#if defined(__GNUC__) || defined(__clang__)
[[gnu::noinline]]
#endif
WorldData::Data read(const fs::path& dir, const fs::path& overrideDir = {}) {
  WorldData::Data d;
  const auto editable = [&](const char* name) {
    return !overrideDir.empty() && fs::exists(overrideDir / name) ? overrideDir / name : dir / name;
    };
  {
    auto doc = document(editable("vobs.json")); ReadContext ctx; JsonReader r{ctx, doc};
    r("source", d.source); r("vobs", d.vobs);
  }
  {
    auto doc = document(editable("waynet.json")); ReadContext ctx; JsonReader r{ctx, doc};
    WorldChunkSource source; r("source", source); sameSource(d.source, source);
    r("waynet", d.waynet);
  }
  {
    auto doc = document(dir / "sectors.json"); ReadContext ctx; JsonReader r{ctx, doc};
    WorldChunkSource source; r("source", source); sameSource(d.source, source);
    r("name", d.name); r("bbox", d.bbox); r("mode", d.bsp.mode);
    const auto& sectors = member(doc, "sectors"); array(sectors);
    for(const auto& j : sectors.GetArray()) {
      JsonReader sector{ctx, j};
      fields(sector, d.bsp.sectors.emplace_back());
      size_t room = 0; sector("room", room);
      require(room == d.bsp.sectors.size() - 1, "sector room index differs from sector order");
      }
  }
  readBsp(d.bsp, dir / "bsp.bin");
  d.rooms = readRooms(dir / "rooms.bin", d.bsp.sectors.size());
  for(const auto& sector : d.bsp.sectors)
    for(const auto leaf : sector.node_indices)
      require(leaf < d.bsp.leaf_node_indices.size(), "sector " + sector.name + ": leaf index out of range");
  return d;
  }

#if defined(__GNUC__) || defined(__clang__)
[[gnu::noinline]]
#endif
WorldData::ZenFile parseZen(const std::vector<uint8_t>& bytes, const std::string& what) {
  auto doc = document(bytes, what); ReadContext ctx; JsonReader r{ctx, doc};
  ctx.legacySubtitles = doc["format"] == 1;
  WorldData::ZenFile d; r("source", d.source); r("kind", d.kind);
  if(d.kind == "world" || d.kind == "cameras") {
    r("vobs", d.vobs); r("waynet", d.waynet);
    } else if(d.kind == "cutscene_library") {
    r("blocks", d.blocks);
    for(const auto& block : d.blocks) require(block != nullptr, "null cutscene library root");
    } else {
    require(d.kind == "light_presets", "unknown ZEN kind " + d.kind);
    r("light_presets", d.light_presets);
    }
  return d;
  }

#if defined(__GNUC__) || defined(__clang__)
[[gnu::noinline]]
#endif
WorldData::ZenFile readZen(const fs::path& file) {
  return parseZen(gothicglb::readFile(file), file.string());
  }

} // namespace Baseline

// ============================================================================
// Deterministic fixture builders (zero-initialized fields; no uninit floats)
// ============================================================================

void initVobBase(asset::VirtualObject& v,
                 asset::VirtualObjectType type,
                 uint32_t id,
                 const std::string& name,
                 float x = 0.f,
                 float y = 0.f,
                 float z = 0.f) {
  v.type                      = type;
  v.id                        = id;
  v.bbox                      = {{-10.f, -10.f, -10.f}, {10.f, 10.f, 10.f}};
  v.position                  = {x, y, z};
  v.rotation                  = asset::Mat3::identity();
  v.show_visual               = true;
  v.sprite_camera_facing_mode = asset::SpriteAlignment::NONE;
  v.cd_static                 = true;
  v.cd_dynamic                = false;
  v.vob_static                = true;
  v.dynamic_shadows           = asset::ShadowType::BLOB;
  v.physics_enabled           = false;
  v.anim_mode                 = asset::AnimationType::WIND;
  v.bias                      = -2;
  v.ambient                   = true;
  v.anim_strength             = 0.5f;
  v.far_clip_scale            = 1.25f;
  v.preset_name               = "PRESET_A";
  v.vob_name                  = name;
  v.visual_name               = "MESH.3DS";
  v.associated_visual_type    = asset::VisualType::MULTI_RESOLUTION_MESH;
  v.sleep_mode                = 1;
  v.next_on_timer             = -0.0f;
  }

void initMovableBase(asset::VMovableObject& m,
                     asset::VirtualObjectType type,
                     uint32_t id,
                     const std::string& name) {
  initVobBase(m, type, id, name);
  m.name             = "MOB_NAME";
  m.hp               = 100;
  m.damage           = 15;
  m.movable          = true;
  m.takable          = false;
  m.focus_override   = true;
  m.material         = asset::SoundMaterialType::WOOD;
  m.visual_destroyed = "BROKEN.3DS";
  m.owner            = "PC_HERO";
  m.owner_guild      = "GIL_PAL";
  m.destroyed        = false;
  }

void initInteractiveBase(asset::VInteractiveObject& m,
                         asset::VirtualObjectType type,
                         uint32_t id,
                         const std::string& name) {
  initMovableBase(m, type, id, name);
  m.state_count              = 2;
  m.target                   = "TRIG_1";
  m.item                     = "ITMI_HAMMER";
  m.condition_function       = "COND_FN";
  m.on_state_change_function = "STATE_FN";
  m.rewind                   = true;
  }

void initTriggerBase(asset::VTrigger& t,
                     asset::VirtualObjectType type,
                     uint32_t id,
                     const std::string& name) {
  initVobBase(t, type, id, name);
  t.target                   = "TARGET_VOB";
  t.flags                    = 3;
  t.start_enabled            = true;
  t.send_untrigger           = true;
  t.filter_flags             = 7;
  t.react_to_on_trigger      = true;
  t.react_to_on_touch        = false;
  t.react_to_on_damage       = false;
  t.respond_to_object        = true;
  t.respond_to_pc            = true;
  t.respond_to_npc           = false;
  t.vob_target               = "VOB_TGT";
  t.max_activation_count     = 5;
  t.retrigger_delay_sec      = 1.5f;
  t.damage_threshold         = 10.f;
  t.fire_delay_sec           = 0.25f;
  t.s_next_time_triggerable  = 0.f;
  t.s_count_can_be_activated = 4;
  t.s_is_enabled             = true;
  }

std::shared_ptr<asset::VNpc> makeSampleNpc(uint32_t id, const std::string& name, std::shared_ptr<asset::VItem> sharedItem) {
  auto npc = std::make_shared<asset::VNpc>();
  initVobBase(*npc, asset::VirtualObjectType::oCNpc, id, name, 100.f, 20.f, -30.f);
  npc->npc_instance  = "PAL_200_HAGEN";
  npc->model_scale   = {1.f, 1.05f, 1.f};
  npc->model_fatness = 0.25f;
  npc->overlays      = {"HUMANS_MILITIA.MDS", "HUMANS_TIRED.MDS"};
  npc->flags         = 1;
  npc->guild         = 1;
  npc->guild_true    = 1;
  npc->level         = 35;
  npc->xp            = 12000;
  npc->xp_next_level = 15000;
  npc->lp            = 25;

  auto tal = std::make_shared<asset::VNpc::Talent>();
  tal->talent = 1;
  tal->value  = 60;
  tal->skill  = 2;
  npc->talents.push_back(tal);

  npc->fight_tactic = 4;
  npc->fight_mode   = 1;
  npc->wounded      = false;
  npc->mad          = false;
  npc->mad_time     = 0;
  npc->player       = false;
  for(uint32_t i = 0; i < asset::VNpc::attribute_count; ++i) npc->attributes[i] = int(10 + i);
  for(uint32_t i = 0; i < asset::VNpc::hcs_count; ++i) npc->hit_chance[i] = int(30 + 5 * i);
  for(uint32_t i = 0; i < asset::VNpc::missions_count; ++i) npc->missions[i] = int(i);
  npc->start_ai_state  = "ZS_STAND";
  for(uint32_t i = 0; i < asset::VNpc::aivar_count; ++i) npc->aivar[i] = int(i % 7);
  npc->script_waypoint = "NW_CITY_01";
  npc->attitude        = 2;
  npc->attitude_temp   = 1;
  npc->name_nr         = 200;
  npc->move_lock       = false;
  for(uint32_t i = 0; i < asset::VNpc::packed_count; ++i) npc->packed[i] = "P" + std::to_string(i);

  auto n = std::make_unique<asset::VNpc::News>();
  n->told          = true;
  n->spread_time   = 42.5f;
  n->spread_type   = asset::VNpc::NewsSpread::FRIENDLY_TOWARDS_WITNESS;
  n->news_id       = asset::VNpc::NewsId::THEFT;
  n->gossip        = true;
  n->guild_victim  = false;
  n->witness_name  = "GUARD";
  n->offender_name = "HERO";
  n->victim_name   = "TRADER";
  npc->news.push_back(std::move(n));

  if(sharedItem) {
    npc->items.push_back(sharedItem);
    auto slot = std::make_unique<asset::VNpc::Slot>();
    slot->used         = true;
    slot->name         = "ZS_RIGHTHAND";
    slot->item         = sharedItem;
    slot->in_inventory = true;
    npc->slots.push_back(std::move(slot));
    npc->carry_vob = sharedItem;
    }

  npc->current_state_valid      = true;
  npc->current_state_name       = "ZS_STAND";
  npc->current_state_index      = 10;
  npc->current_state_is_routine = true;
  npc->next_state_valid         = false;
  npc->next_state_name          = "";
  npc->next_state_index         = -1;
  npc->next_state_is_routine    = false;
  npc->last_ai_state            = 9;
  npc->has_routine              = true;
  npc->routine_changed          = false;
  npc->routine_overlay          = false;
  npc->routine_overlay_count    = 0;
  npc->walkmode_routine         = 0;
  npc->weaponmode_routine       = false;
  npc->start_new_routine        = false;
  npc->ai_state_driven          = 1;
  npc->ai_state_pos             = {10.f, 0.f, 20.f};
  npc->current_routine          = "RTN_START_200";
  npc->respawn                  = false;
  npc->respawn_time             = 0;
  for(uint32_t i = 0; i < asset::VNpc::protection_count; ++i) npc->protection[i] = int(5 * i);
  npc->bs_interruptable_override = 1;
  npc->npc_type                  = 2;
  npc->spell_mana                = 50;

  auto ai = std::make_shared<asset::AiHuman>();
  ai->water_level   = 0;
  ai->floor_y       = 19.5f;
  ai->water_y       = -100.f;
  ai->ceil_y        = 300.f;
  ai->feet_y        = 19.5f;
  ai->head_y        = 190.f;
  ai->fall_dist_y   = 0.f;
  ai->fall_start_y  = 0.f;
  ai->npc           = npc; // cyclic weak_ptr
  ai->walk_mode     = 1;
  ai->weapon_mode   = 2;
  ai->wmode_ast     = 0;
  ai->wmode_select  = 1;
  ai->change_weapon = false;
  ai->action_mode   = 0;
  npc->ai           = ai;
  return npc;
  }

std::shared_ptr<asset::WayNet> makeSampleWayNet(bool nonEmpty) {
  auto wn = std::make_shared<asset::WayNet>();
  if(!nonEmpty)
    return wn;
  for(int i = 0; i < 4; ++i) {
    auto wp = std::make_shared<asset::WayPoint>();
    wp->name        = "WP_" + std::to_string(i);
    wp->water_depth = i;
    wp->under_water = (i == 3);
    wp->position    = {float(i) * 100.f, 0.f, float(i) * -50.f};
    wp->direction   = {0.f, 0.f, 1.f};
    wp->free_point  = (i == 2);
    wn->points.push_back(wp);
    }
  // Self-loop, bidirectional, duplicate edges.
  wn->edges.emplace_back(wn->points[0], wn->points[0]);
  wn->edges.emplace_back(wn->points[0], wn->points[1]);
  wn->edges.emplace_back(wn->points[1], wn->points[0]);
  wn->edges.emplace_back(wn->points[0], wn->points[1]);
  wn->edges.emplace_back(wn->points[2], wn->points[3]);
  return wn;
  }

WorldData::ZenFile makeAllTypesWorldZen() {
  WorldData::ZenFile z;
  z.source = {"SYNTH_ALL.ZEN", 123456ULL, 0xDEADBEEFu};
  z.kind   = "world";

  auto sharedItem = std::make_shared<asset::VItem>();
  initVobBase(*sharedItem, asset::VirtualObjectType::oCItem, 1, "ITMW_1H_SWORD_01", 12.f, 3.f, 4.f);
  sharedItem->instance = "ITMW_1H_SWORD_01";
  sharedItem->s_amount = 1;
  sharedItem->s_flags  = 3;

  auto sharedVisual = std::make_shared<asset::VisualMesh>();
  sharedVisual->type = asset::VisualType::MESH;
  sharedVisual->name = "SHARED.3DS";

  // 1. Plain VirtualObject with Visual, RigidBody, VisualDecal, AiMove cyclic ref
  auto rootVob = std::make_shared<asset::VirtualObject>();
  initVobBase(*rootVob, asset::VirtualObjectType::zCVob, 2, "ROOT_VOB_ASCII_LONG_NAME_OVER_15_CHARS", 1.f, 2.f, 3.f);
  rootVob->visual = sharedVisual;
  asset::VisualDecal vd{};
  vd.type             = asset::VisualType::DECAL;
  vd.name             = "DECAL_TEST";
  vd.dimension        = {50.f, 50.f};
  vd.offset           = {1.f, 2.f};
  vd.two_sided        = true;
  vd.alpha_func       = asset::AlphaFunction::BLEND;
  vd.texture_anim_fps = 12.f;
  vd.alpha_weight     = 200;
  vd.ignore_daylight  = true;
  rootVob->visual_decal = vd;

  asset::RigidBody rb{};
  rb.vel             = {1.f, -9.8f, 0.f};
  rb.mode            = 2;
  rb.gravity_enabled = true;
  rb.gravity_scale   = 1.f;
  rb.slide_direction = {0.f, -1.f, 0.f};
  rootVob->rigid_body = rb;

  auto npc = makeSampleNpc(3, "NPC_CYCLIC", sharedItem);
  auto aiMove = std::make_shared<asset::AiMove>();
  aiMove->vob   = rootVob;
  aiMove->owner = npc;
  rootVob->ai   = aiMove;
  npc->enemy    = rootVob;

  // All Visual subclasses on child vobs
  auto addVisChild = [&](std::shared_ptr<asset::Visual> vis, const std::string& nm, uint32_t id) {
    auto ch = std::make_shared<asset::VirtualObject>();
    initVobBase(*ch, asset::VirtualObjectType::zCVob, id, nm);
    ch->visual = std::move(vis);
    rootVob->children.push_back(std::move(ch));
    };
  {
    auto v = std::make_shared<asset::Visual>(); v->type = asset::VisualType::UNKNOWN; v->name = "BASE_VIS";
    addVisChild(v, "CH_VIS", 10);
    auto d = std::make_shared<asset::VisualDecal>(vd);
    addVisChild(d, "CH_DEC", 11);
    auto mrm = std::make_shared<asset::VisualMultiResolutionMesh>(); mrm->type = asset::VisualType::MULTI_RESOLUTION_MESH; mrm->name = "MRM.3DS";
    addVisChild(mrm, "CH_MRM", 12);
    auto pfx = std::make_shared<asset::VisualParticleEffect>(); pfx->type = asset::VisualType::PARTICLE_EFFECT; pfx->name = "MFX_FIRE";
    addVisChild(pfx, "CH_PFX", 13);
    auto cam = std::make_shared<asset::VisualCamera>(); cam->type = asset::VisualType::AI_CAMERA; cam->name = "AICAM";
    addVisChild(cam, "CH_CAM", 14);
    auto mdl = std::make_shared<asset::VisualModel>(); mdl->type = asset::VisualType::MODEL; mdl->name = "HUMANS.MDS";
    addVisChild(mdl, "CH_MDL", 15);
    auto mm = std::make_shared<asset::VisualMorphMesh>(); mm->type = asset::VisualType::MORPH_MESH; mm->name = "FLAG.MMS";
    addVisChild(mm, "CH_MM", 16);
  }

  z.vobs.push_back(rootVob);
  z.vobs.push_back(sharedItem);
  z.vobs.push_back(npc);

  // Strings with Latin-1 bytes 0x80..0xFF, UTF-8 (> U+00FF), JSON escapes, SSO, long ASCII
  {
    auto strVob = std::make_shared<asset::VSpot>();
    std::string latin1;
    for(unsigned b = 0x80u; b <= 0xFFu; ++b) latin1.push_back(char(b));
    initVobBase(*strVob, asset::VirtualObjectType::zCVobSpot, 20, latin1);
    strVob->preset_name = "quote\"slash\\nl\n\t\x01";
    strVob->visual_name = "";
    z.vobs.push_back(strVob);

    auto utf8Vob = std::make_shared<asset::VStair>();
    initVobBase(*utf8Vob, asset::VirtualObjectType::zCVobStair, 21, "\xD0\x9F\xD1\x80\xD0\xB8\xD0\xB2\xD0\xB5\xD1\x82_\xE2\x82\xAC_\xE6\x97\xA5\xE6\x9C\xAC");
    z.vobs.push_back(utf8Vob);
  }

  // Remaining VirtualObject subclasses
  {
    auto sp = std::make_shared<asset::VStartPoint>();
    initVobBase(*sp, asset::VirtualObjectType::zCVobStartpoint, 22, "START");
    z.vobs.push_back(sp);

    auto lv = std::make_shared<asset::VLevel>();
    initVobBase(*lv, asset::VirtualObjectType::zCVobLevelCompo, 23, "LEVEL");
    z.vobs.push_back(lv);

    auto sfx = std::make_shared<asset::VScreenEffect>();
    initVobBase(*sfx, asset::VirtualObjectType::zCVobScreenFX, 24, "SCREENFX");
    z.vobs.push_back(sfx);

    auto anim = std::make_shared<asset::VAnimate>();
    initVobBase(*anim, asset::VirtualObjectType::zCVobAnimate, 25, "ANIMATE");
    anim->start_on = true; anim->s_is_running = true;
    z.vobs.push_back(anim);

    auto lf = std::make_shared<asset::VLensFlare>();
    initVobBase(*lf, asset::VirtualObjectType::zCVobLensFlare, 26, "LENS");
    lf->fx = "SUN_FLARE";
    z.vobs.push_back(lf);

    auto pfxC = std::make_shared<asset::VParticleEffectController>();
    initVobBase(*pfxC, asset::VirtualObjectType::zCPFXController, 27, "PFXCTRL");
    pfxC->pfx_name = "PFX_SPARK"; pfxC->kill_when_done = true; pfxC->initially_running = false;
    z.vobs.push_back(pfxC);

    auto light = std::make_shared<asset::VLight>();
    initVobBase(*light, asset::VirtualObjectType::zCVobLight, 28, "LIGHT_TORCH");
    light->preset                = "TORCH";
    light->light_type            = asset::LightType::POINT;
    light->range                 = 750.f;
    light->color                 = {255, 180, 90, 255};
    light->cone_angle            = 0.f;
    light->is_static             = false;
    light->quality               = asset::LightQuality::HIGH;
    light->lensflare_fx          = "";
    light->on                    = true;
    light->range_animation_scale = {0.9f, 1.1f};
    light->range_animation_fps   = 8.f;
    light->color_animation_list  = {{255, 180, 90, 255}, {255, 160, 70, 255}};
    light->color_animation_fps   = 8.f;
    z.vobs.push_back(light);

    auto mf = std::make_shared<asset::VMessageFilter>();
    initVobBase(*mf, asset::VirtualObjectType::zCMessageFilter, 29, "MSGFILT");
    mf->target = "T1"; mf->on_trigger = asset::MessageFilterAction::ENABLE; mf->on_untrigger = asset::MessageFilterAction::DISABLE;
    z.vobs.push_back(mf);

    auto cm = std::make_shared<asset::VCodeMaster>();
    initVobBase(*cm, asset::VirtualObjectType::zCCodeMaster, 30, "CODEMASTER");
    cm->target = "DOOR"; cm->ordered = true; cm->first_false_is_failure = true;
    cm->failure_target = "TRAP"; cm->untriggered_cancels = false;
    cm->slaves = {"S1", "S2"}; cm->s_num_triggered_slaves = 1;
    z.vobs.push_back(cm);

    auto mc = std::make_shared<asset::VMoverController>();
    initVobBase(*mc, asset::VirtualObjectType::zCMoverController, 31, "MOVERCTRL");
    mc->target = "GATE"; mc->message = asset::MoverMessageType::FIXED_ORDER; mc->key = 2;
    z.vobs.push_back(mc);

    auto td = std::make_shared<asset::VTouchDamage>();
    initVobBase(*td, asset::VirtualObjectType::oCTouchDamage, 32, "TOUCHDMG");
    td->damage = 25.f; td->barrier = false; td->blunt = false; td->edge = false; td->fire = true;
    td->fly = false; td->magic = false; td->point = false; td->fall = false;
    td->repeat_delay_sec = 1.f; td->volume_scale = 1.f; td->collision = asset::TouchCollisionType::BOX;
    z.vobs.push_back(td);

    auto eq = std::make_shared<asset::VEarthquake>();
    initVobBase(*eq, asset::VirtualObjectType::zCEarthquake, 33, "QUAKE");
    eq->radius = 500.f; eq->duration = 3.f; eq->amplitude = {2.f, 5.f, 2.f};
    z.vobs.push_back(eq);

    auto mob = std::make_shared<asset::VMovableObject>();
    initMovableBase(*mob, asset::VirtualObjectType::oCMOB, 34, "MOB");
    z.vobs.push_back(mob);

    auto inter = std::make_shared<asset::VInteractiveObject>();
    initInteractiveBase(*inter, asset::VirtualObjectType::oCMobInter, 35, "INTER");
    z.vobs.push_back(inter);

    auto ladder = std::make_shared<asset::VLadder>();
    initInteractiveBase(*ladder, asset::VirtualObjectType::oCMobLadder, 36, "LADDER");
    z.vobs.push_back(ladder);

    auto sw = std::make_shared<asset::VSwitch>();
    initInteractiveBase(*sw, asset::VirtualObjectType::oCMobSwitch, 37, "SWITCH");
    z.vobs.push_back(sw);

    auto wh = std::make_shared<asset::VWheel>();
    initInteractiveBase(*wh, asset::VirtualObjectType::oCMobWheel, 38, "WHEEL");
    z.vobs.push_back(wh);

    auto bed = std::make_shared<asset::VBed>();
    initInteractiveBase(*bed, asset::VirtualObjectType::oCMobBed, 39, "BED");
    z.vobs.push_back(bed);

    auto fire = std::make_shared<asset::VFire>();
    initInteractiveBase(*fire, asset::VirtualObjectType::oCMobFire, 40, "FIRE");
    fire->slot = "BIP01 FIRE"; fire->vob_tree = "FIRE.ZEN";
    z.vobs.push_back(fire);

    auto cont = std::make_shared<asset::VContainer>();
    initInteractiveBase(*cont, asset::VirtualObjectType::oCMobContainer, 41, "CHEST");
    cont->locked = true; cont->key = "ITKE_KEY"; cont->pick_string = "RLR"; cont->contents = "ITMI_GOLD:50";
    cont->s_items.push_back(sharedItem);
    z.vobs.push_back(cont);

    auto door = std::make_shared<asset::VDoor>();
    initInteractiveBase(*door, asset::VirtualObjectType::oCMobDoor, 42, "DOOR");
    door->locked = false; door->key = ""; door->pick_string = "LL";
    z.vobs.push_back(door);

    auto snd = std::make_shared<asset::VSound>();
    initVobBase(*snd, asset::VirtualObjectType::zCVobSound, 43, "SND");
    snd->volume = 80.f; snd->mode = asset::SoundMode::LOOP; snd->radius = 1200.f;
    snd->sound_name = "WATER.WAV"; snd->s_is_running = true; snd->s_is_allowed_to_run = true;
    z.vobs.push_back(snd);

    auto sndD = std::make_shared<asset::VSoundDaytime>();
    initVobBase(*sndD, asset::VirtualObjectType::zCVobSoundDaytime, 44, "SNDDAY");
    sndD->s_is_running = false; sndD->s_is_allowed_to_run = true;
    sndD->start_time = 6.f; sndD->end_time = 20.f; sndD->sound_name2 = "OWL.WAV";
    z.vobs.push_back(sndD);

    auto zm = std::make_shared<asset::VZoneMusic>();
    initVobBase(*zm, asset::VirtualObjectType::oCZoneMusic, 45, "ZM");
    zm->enabled = true; zm->priority = 1; zm->loop = true;
    z.vobs.push_back(zm);

    auto zmd = std::make_shared<asset::VZoneMusicDefault>();
    initVobBase(*zmd, asset::VirtualObjectType::oCZoneMusicDefault, 46, "ZMD");
    z.vobs.push_back(zmd);

    auto zfp = std::make_shared<asset::VZoneFarPlane>();
    initVobBase(*zfp, asset::VirtualObjectType::zCZoneVobFarPlane, 47, "ZFP");
    zfp->vob_far_plane_z = 8000.f; zfp->inner_range_percentage = 0.5f;
    z.vobs.push_back(zfp);

    auto zfpd = std::make_shared<asset::VZoneFarPlaneDefault>();
    initVobBase(*zfpd, asset::VirtualObjectType::zCZoneVobFarPlaneDefault, 48, "ZFPD");
    zfpd->vob_far_plane_z = 12000.f; zfpd->inner_range_percentage = 0.7f;
    z.vobs.push_back(zfpd);

    auto zf = std::make_shared<asset::VZoneFog>();
    initVobBase(*zf, asset::VirtualObjectType::zCZoneZFog, 49, "ZF");
    zf->range_center = 2000.f; zf->inner_range_percentage = 0.4f; zf->color = {10, 20, 30, 255};
    z.vobs.push_back(zf);

    auto zfd = std::make_shared<asset::VZoneFogDefault>();
    initVobBase(*zfd, asset::VirtualObjectType::zCZoneZFogDefault, 50, "ZFD");
    z.vobs.push_back(zfd);

    auto trig = std::make_shared<asset::VTrigger>();
    initTriggerBase(*trig, asset::VirtualObjectType::zCTrigger, 51, "TRIG");
    trig->s_other_vob = rootVob;
    z.vobs.push_back(trig);

    auto csTrig = std::make_shared<asset::VCutsceneTrigger>();
    initTriggerBase(*csTrig, asset::VirtualObjectType::oCCSTrigger, 52, "CSTRIG");
    z.vobs.push_back(csTrig);

    auto tList = std::make_shared<asset::VTriggerList>();
    initTriggerBase(*tList, asset::VirtualObjectType::zCTriggerList, 53, "TLIST");
    tList->mode = asset::TriggerBatchMode::NEXT;
    tList->targets = {{"A", 0.5f}, {"B", 1.f}};
    z.vobs.push_back(tList);

    auto tScr = std::make_shared<asset::VTriggerScript>();
    initTriggerBase(*tScr, asset::VirtualObjectType::oCTriggerScript, 54, "TSCRIPT");
    tScr->function = "EVT_FUNC";
    z.vobs.push_back(tScr);

    auto tLvl = std::make_shared<asset::VTriggerChangeLevel>();
    initTriggerBase(*tLvl, asset::VirtualObjectType::oCTriggerChangeLevel, 55, "TLVL");
    tLvl->level_name = "OLDWORLD.ZEN"; tLvl->start_vob = "START_OW";
    z.vobs.push_back(tLvl);

    auto mover = std::make_shared<asset::VMover>();
    initTriggerBase(*mover, asset::VirtualObjectType::zCMover, 56, "MOVER");
    mover->keyframes.push_back({{0.f, 0.f, 0.f}, {1.f, 0.f, 0.f, 0.f}});
    mover->keyframes.push_back({{0.f, 200.f, 0.f}, {1.f, 0.f, 0.f, 0.f}});
    mover->s_act_key_pos_delta   = {};
    mover->s_act_keyframe_f      = 0.f;
    mover->s_act_keyframe        = 0;
    mover->s_next_keyframe       = 1;
    mover->s_move_speed_unit     = 1.f;
    mover->s_advance_dir         = 1.f;
    mover->s_mover_state         = 0;
    mover->s_trigger_event_count = 0;
    mover->s_stay_open_time_dest = 0.f;
    z.vobs.push_back(mover);

    auto tws = std::make_shared<asset::VTriggerWorldStart>();
    initVobBase(*tws, asset::VirtualObjectType::zCTriggerWorldStart, 57, "TWS");
    tws->target = "INIT"; tws->fire_once = true; tws->s_has_fired = false;
    z.vobs.push_back(tws);

    auto tu = std::make_shared<asset::VTriggerUntouch>();
    initVobBase(*tu, asset::VirtualObjectType::zCTriggerUntouch, 58, "TUNTOUCH");
    tu->target = "OUT";
    z.vobs.push_back(tu);
  }

  z.waynet = makeSampleWayNet(true);
  return z;
  }

WorldData::ZenFile makeCamerasZen() {
  WorldData::ZenFile z;
  z.source = {"CAMERAS.ZEN", 4096ULL, 0xCAFEBABEu};
  z.kind   = "cameras";

  auto frame = std::make_shared<asset::VCameraTrajectoryFrame>();
  initVobBase(*frame, asset::VirtualObjectType::zCCamTrj_KeyFrame, 100, "KF_0");
  frame->time                    = 0.5f;
  frame->roll_angle              = 0.f;
  frame->fov_scale               = 1.f;
  frame->motion_type             = asset::CameraMotion::SMOOTH;
  frame->motion_type_fov         = asset::CameraMotion::LINEAR;
  frame->motion_type_roll        = asset::CameraMotion::STEP;
  frame->motion_type_time_scale  = asset::CameraMotion::SLOW;
  frame->tension                 = 0.f;
  frame->cam_bias                = 0.f;
  frame->continuity              = 0.f;
  frame->time_scale              = 1.f;
  frame->time_fixed              = false;
  frame->original_pose           = asset::Mat4{};

  auto cam = std::make_shared<asset::VCutsceneCamera>();
  initVobBase(*cam, asset::VirtualObjectType::zCCSCamera, 101, "CAM_INTRO");
  cam->trajectory_for               = asset::CameraCoordinateReference::WORLD;
  cam->target_trajectory_for        = asset::CameraCoordinateReference::OBJECT;
  cam->loop_mode                    = asset::CameraLoop::PINGPONG;
  cam->lerp_mode                    = asset::CameraLerpType::PATH;
  cam->ignore_for_vob_rotation      = false;
  cam->ignore_for_vob_rotation_target = true;
  cam->adapt                        = false;
  cam->ease_first                   = true;
  cam->ease_last                    = true;
  cam->total_duration               = 5.f;
  cam->auto_focus_vob               = "PC_HERO";
  cam->auto_player_movable          = false;
  cam->auto_untrigger_last          = true;
  cam->auto_untrigger_last_delay    = 0.5f;
  cam->position_count               = 1;
  cam->target_count                 = 1;
  cam->trajectory_frames.push_back(frame);
  cam->target_frames.push_back(frame); // shared ref!
  z.vobs.push_back(cam);
  z.waynet = makeSampleWayNet(false);
  return z;
  }

WorldData::ZenFile makeLightPresetsZen() {
  WorldData::ZenFile z;
  z.source = {"LIGHTPRESETS.ZEN", 2048ULL, 0x12345678u};
  z.kind   = "light_presets";
  asset::LightPreset lp{};
  lp.preset       = "FIREPLACE";
  lp.light_type   = asset::LightType::POINT;
  lp.range        = 900.f;
  lp.color        = {255, 140, 40, 255};
  lp.on           = true;
  lp.quality      = asset::LightQuality::HIGH;
  z.light_presets.push_back(lp);
  return z;
  }

WorldData::ZenFile makeCutsceneZen(size_t count, bool withCyclicContext = true) {
  WorldData::ZenFile z;
  z.source = {"OU.BIN", 8192ULL, 0xABCD1234u};
  z.kind   = "cutscene_library";

  if(withCyclicContext) {
    auto ctx = std::make_shared<asset::CutsceneContext>();
    ctx->name = "CS_CTX_0";
    auto props = std::make_shared<asset::CutsceneProps>();
    props->name                    = "PROPS_0";
    props->global                  = false;
    props->loop                    = false;
    props->has_to_be_triggered     = true;
    props->distance                = 500.f;
    props->range                   = 1000.f;
    props->locked_block_count      = 0;
    props->run_behaviour           = 1;
    props->run_behaviour_value     = 0;
    props->stage_name              = "STAGE_0";
    props->script_function_on_stop = "ON_STOP";
    ctx->props         = props;
    ctx->role_count    = 1;
    ctx->role_vob_count = 1;
    ctx->is_cutscene   = true;
    ctx->reference     = 0;
    ctx->actual_block  = 0;
    ctx->was_triggered = false;

    auto stage = std::make_shared<asset::VSpot>();
    initVobBase(*stage, asset::VirtualObjectType::zCVobSpot, 500, "STAGE_SPOT");
    auto ev = std::make_shared<asset::EventManager>();
    ev->cleared  = false;
    ev->active   = true;
    ev->cutscene = ctx; // cyclic weak_ptr back to CutsceneContext!
    stage->event_manager = ev;
    ctx->stage           = stage;
    z.blocks.push_back(ctx);
    }

  for(size_t i = 0; i < count; ++i) {
    auto atomic = std::make_shared<asset::CutsceneAtomicBlock>();
    atomic->synchronized          = (i % 2 == 0);
    atomic->message->type         = uint32_t(i % 4);
    atomic->message->name         = "DIA_LINE_" + std::to_string(i) + ".WAV";
    atomic->message->text         = (i % 3 == 0) ? "UTF8 \xD0\xA2\xD0\xB5\xD0\xBA\xD1\x81\xD1\x82 " + std::to_string(i)
                                                 : "Pure ASCII dialogue subtitle line " + std::to_string(i);
    atomic->message->high_priority = (i % 5 == 0);
    atomic->message->used         = false;
    atomic->message->deleted      = false;

    auto blk = std::make_shared<asset::CutsceneBlock>();
    blk->name  = "DIA_BLK_" + std::to_string(i);
    blk->block = atomic;
    z.blocks.push_back(blk);
    }
  return z;
  }

void addClosedCubeRoom(WorldData::Room& room, float cx, float cy, float cz, float half) {
  const float x0 = cx - half, x1 = cx + half;
  const float y0 = cy - half, y1 = cy + half;
  const float z0 = cz - half, z1 = cz + half;
  room.min = {x0, y0, z0};
  room.max = {x1, y1, z1};
  const asset::Vec3 v[8] = {
    {x0, y0, z0}, {x1, y0, z0}, {x1, y1, z0}, {x0, y1, z0},
    {x0, y0, z1}, {x1, y0, z1}, {x1, y1, z1}, {x0, y1, z1},
    };
  auto quad = [&](int a, int b, int c, int d) {
    room.triangles.push_back({{{v[a], v[b], v[c]}}});
    room.triangles.push_back({{{v[a], v[c], v[d]}}});
    };
  quad(0, 1, 2, 3);
  quad(4, 5, 6, 7);
  quad(0, 1, 5, 4);
  quad(2, 3, 7, 6);
  quad(0, 3, 7, 4);
  quad(1, 2, 6, 5);
  }

WorldData::Data makeWorldData(size_t vobCount, asset::BspTreeType mode = asset::BspTreeType::OUTDOOR) {
  WorldData::Data d;
  d.source   = {"SYNTH_WORLD.ZEN", 654321ULL, 0x13572468u};
  d.name     = "SYNTH_WORLD";
  d.bbox     = {{-800.f, -400.f, -800.f}, {800.f, 400.f, 800.f}};
  d.bsp.mode = mode;

  // Build 3-node BSP tree: root (0) -> leaf1 (1), leaf2 (2)
  asset::BspNode root{};
  root.bbox = d.bbox; root.plane = {1.f, 0.f, 0.f, 0.f};
  root.front_index = 1; root.back_index = 2; root.parent_index = -1; root.lod = 0;

  asset::BspNode leaf1{};
  leaf1.bbox = {{-800.f, -400.f, -800.f}, {0.f, 400.f, 800.f}};
  leaf1.plane = {0.f, 1.f, 0.f, 0.f};
  leaf1.front_index = -1; leaf1.back_index = -1; leaf1.parent_index = 0; leaf1.lod = 1;

  asset::BspNode leaf2{};
  leaf2.bbox = {{0.f, -400.f, -800.f}, {800.f, 400.f, 800.f}};
  leaf2.plane = {0.f, 1.f, 0.f, 0.f};
  leaf2.front_index = -1; leaf2.back_index = -1; leaf2.parent_index = 0; leaf2.lod = 2;

  d.bsp.nodes             = {root, leaf1, leaf2};
  d.bsp.leaf_node_indices = {1, 2};

  asset::BspSector s0;
  s0.name                   = "SECTOR_ROOM_0";
  s0.node_indices           = {0};
  s0.portal_polygon_indices = {0, 1};
  asset::BspSector s1;
  s1.name                   = "SECTOR_EMPTY_1";
  s1.node_indices           = {1};
  d.bsp.sectors             = {s0, s1};

  WorldData::Room r0{};
  addClosedCubeRoom(r0, -200.f, 0.f, 0.f, 150.f);
  WorldData::Room r1{};
  r1.min = {100.f, -50.f, 100.f};
  r1.max = {200.f, 50.f, 200.f};
  d.rooms = {r0, r1};

  auto sharedItem = std::make_shared<asset::VItem>();
  initVobBase(*sharedItem, asset::VirtualObjectType::oCItem, 999999u, "SHARED_POTION");
  sharedItem->instance = "ITPO_HEALTH_01";
  sharedItem->s_amount = 3;
  sharedItem->s_flags  = 0;

  d.vobs.reserve(vobCount);
  for(size_t i = 0; i < vobCount; ++i) {
    const float fx = float(int(i % 40) - 20) * 35.f;
    const float fz = float(int(i / 40) - 20) * 35.f;
    if(i % 20 == 0) {
      d.vobs.push_back(makeSampleNpc(uint32_t(i), "NPC_BENCH_" + std::to_string(i), sharedItem));
      } else if(i % 5 == 0) {
      auto it = std::make_shared<asset::VItem>();
      initVobBase(*it, asset::VirtualObjectType::oCItem, uint32_t(i), "ITEM_LONG_NAME_" + std::to_string(i), fx, 0.f, fz);
      it->instance = "ITMI_GOLD";
      it->s_amount = int(i + 1);
      it->s_flags  = 0;
      d.vobs.push_back(it);
      } else {
      auto v = std::make_shared<asset::VirtualObject>();
      initVobBase(*v, asset::VirtualObjectType::zCVob, uint32_t(i), "VOB_LONG_ASCII_NAME_" + std::to_string(i), fx, 0.f, fz);
      d.vobs.push_back(v);
      }
    }

  d.waynet = makeSampleWayNet(true);
  return d;
  }

// ============================================================================
// 1. Direct gothicglb::jsonString / jsonToString parity & ScopedAllocCounter
// ============================================================================
void testUtf8AndJsonStrings() {
  std::puts("[1/5] Testing gothicglb::jsonString / jsonToString parity and allocation invariants...");

  auto parseRapidJsonString = [](std::string_view jsonQuoted) -> rapidjson::Document {
    rapidjson::Document doc;
    doc.Parse<rapidjson::kParseFullPrecisionFlag>(jsonQuoted.data(), jsonQuoted.size());
    CHECK(!doc.HasParseError());
    CHECK(doc.IsString());
    return doc;
    };

  auto checkRoundTrip = [&](const std::string& rawBytes) {
    const std::string jsonLiteral = gothicglb::jsonString(rawBytes);
    const auto doc = parseRapidJsonString(jsonLiteral);
    const std::string base = Baseline::jsonToString(doc, "s");
    const std::string act  = gothicglb::jsonToString(doc, "s");
    CHECK(act == base);
    CHECK(act == rawBytes);
    };

  checkRoundTrip("");
  checkRoundTrip("a");
  checkRoundTrip("SSO_15_CHARS_OK"); // 15 bytes
  checkRoundTrip("SIXTEEN_BYTES_16"); // 16 bytes
  checkRoundTrip(std::string(64, 'A'));
  checkRoundTrip(std::string(257, 'Z'));

  // All byte values 0x00..0xFF individually and in one string
  std::string allBytes;
  allBytes.reserve(256);
  for(unsigned b = 0; b < 256; ++b) {
    const std::string single(1, char(b));
    checkRoundTrip(single);
    allBytes.push_back(char(b));
    }
  checkRoundTrip(allBytes);

  // Mixed ASCII prefix + Latin-1
  for(size_t prefixLen : {size_t(0), size_t(4), size_t(15), size_t(16), size_t(31), size_t(40)}) {
    std::string s(prefixLen, 'x');
    for(size_t j = 0; j < 20; ++j)
      s.push_back(char(0x80u + (j * 7u) % 0x80u));
    checkRoundTrip(s);
    }

  // Raw UTF-8 (> U+00FF), overlong/non-Latin-1 2-byte, and truncated/invalid UTF-8
  const std::vector<std::string> rawUtf8Cases = {
    "\xD0\x9F\xD1\x80\xD0\xB8\xD0\xB2\xD0\xB5\xD1\x82",             // Cyrillic (> U+00FF)
    "prefix_\xE2\x82\xAC_euro",                                      // 3-byte UTF-8
    "emoji_\xF0\x9F\x98\x80",                                        // 4-byte UTF-8
    "ascii_\xC4\x80_cp256",                                          // U+0100 (cp == 0x100)
    "ascii_\xC3\xBF_cp255",                                          // U+00FF (decoded to 0xFF)
    "trailing_\xC3",                                                 // truncated 2-byte sequence
    "bad_lead_\x80_here",                                            // stray continuation byte
    std::string("nul\0mid_\xC3\xA4", 10),                            // embedded NUL + Latin-1
    std::string("nul\0mid_\xD0\xAF", 10),                            // embedded NUL + Cyrillic
    };
  for(const auto& raw : rawUtf8Cases) {
    rapidjson::Document doc;
    rapidjson::Value val;
    val.SetString(raw.data(), rapidjson::SizeType(raw.size()), doc.GetAllocator());
    const std::string base = Baseline::jsonToString(val, "s");
    const std::string act  = gothicglb::jsonToString(val, "s");
    CHECK(act == base);
    }

  if constexpr(kCanCountAllocs) {
    // 1. Pure-ASCII SSO (<= 15 chars): afterCount == 0
    {
      rapidjson::Document doc;
      rapidjson::Value val;
      const std::string s = "hello_vob_123"; // 13 chars
      val.SetString(s.data(), rapidjson::SizeType(s.size()), doc.GetAllocator());
      std::string out;
      uint64_t afterCount = 0, afterBytes = 0;
      {
        ScopedAllocCounter c(afterCount, afterBytes);
        out = gothicglb::jsonToString(val, "s");
      }
      doNotOptimize(out);
      CHECK(out == s);
      CHECK(afterCount == 0);
    }

    // 2. Long pure-ASCII (64 chars): afterCount == 1 && afterCount < beforeCount && afterBytes < beforeBytes
    {
      rapidjson::Document doc;
      rapidjson::Value val;
      const std::string s(64, 'K');
      val.SetString(s.data(), rapidjson::SizeType(s.size()), doc.GetAllocator());
      std::string baseOut, actOut;
      uint64_t beforeCount = 0, beforeBytes = 0, afterCount = 0, afterBytes = 0;
      {
        ScopedAllocCounter c(beforeCount, beforeBytes);
        baseOut = Baseline::jsonToString(val, "s");
      }
      {
        ScopedAllocCounter c(afterCount, afterBytes);
        actOut = gothicglb::jsonToString(val, "s");
      }
      doNotOptimize(baseOut);
      doNotOptimize(actOut);
      CHECK(actOut == baseOut);
      CHECK(afterCount == 1);
      CHECK(afterCount < beforeCount);
      CHECK(afterBytes < beforeBytes);
    }

    // 3a. SSO Latin-1 (<= 15 decoded chars, 24 UTF-8 bytes <= 30): afterCount == 0
    {
      std::string latin1;
      for(unsigned i = 0; i < 12; ++i) latin1.push_back(char(0xE0u + i));
      const std::string jsonLit = gothicglb::jsonString(latin1);
      const auto doc = parseRapidJsonString(jsonLit);
      std::string out;
      uint64_t afterCount = 0, afterBytes = 0;
      {
        ScopedAllocCounter c(afterCount, afterBytes);
        out = gothicglb::jsonToString(doc, "s");
      }
      doNotOptimize(out);
      CHECK(out == latin1);
      CHECK(afterCount == 0);
    }

    // 3b. Long Latin-1 (64 decoded chars = 128 UTF-8 bytes): afterCount <= 1 && afterCount < beforeCount && afterBytes <= beforeBytes
    {
      std::string latin1;
      for(unsigned i = 0; i < 64; ++i) latin1.push_back(char(0x80u + (i % 0x80u)));
      const std::string jsonLit = gothicglb::jsonString(latin1);
      const auto doc = parseRapidJsonString(jsonLit);
      std::string baseOut, actOut;
      uint64_t beforeCount = 0, beforeBytes = 0, afterCount = 0, afterBytes = 0;
      {
        ScopedAllocCounter c(beforeCount, beforeBytes);
        baseOut = Baseline::jsonToString(doc, "s");
      }
      {
        ScopedAllocCounter c(afterCount, afterBytes);
        actOut = gothicglb::jsonToString(doc, "s");
      }
      doNotOptimize(baseOut);
      doNotOptimize(actOut);
      CHECK(actOut == baseOut);
      CHECK(afterCount <= 1);
      CHECK(afterCount < beforeCount);
      CHECK(afterBytes <= beforeBytes);
    }
    }
  }

// ============================================================================
// 2. Field-for-field parity across all WorldData types, ZEN kinds, and overrides
// ============================================================================
void testParityAllTypesAndKinds() {
  std::puts("[2/5] Testing field-for-field parity across all WorldData object types, ZEN kinds, and overrides...");
  TempDirGuard tmp("worlddata-parity");

  // Full world ZEN with all object types
  {
    const auto original = makeAllTypesWorldZen();
    const auto zenPath  = tmp.path / "all_types.zen.json";
    WorldData::writeZen(original, zenPath);
    const auto bytes    = gothicglb::readFile(zenPath);
    const auto baseZen  = Baseline::parseZen(bytes, "all_types.zen.json");
    const auto actZen   = WorldData::parseZen(bytes, "all_types.zen.json");
    const auto actFile  = WorldData::readZen(zenPath);
    CHECK(WorldData::compareZen(original, actZen).empty());
    CHECK(WorldData::compareZen(baseZen, actZen).empty());
    CHECK(WorldData::compareZen(baseZen, actFile).empty());
  }

  // Cameras ZEN
  {
    const auto original = makeCamerasZen();
    const auto zenPath  = tmp.path / "cameras.zen.json";
    WorldData::writeZen(original, zenPath);
    const auto bytes   = gothicglb::readFile(zenPath);
    const auto baseZen = Baseline::parseZen(bytes, "cameras.zen.json");
    const auto actZen  = WorldData::parseZen(bytes, "cameras.zen.json");
    CHECK(WorldData::compareZen(original, actZen).empty());
    CHECK(WorldData::compareZen(baseZen, actZen).empty());
  }

  // Light presets ZEN
  {
    const auto original = makeLightPresetsZen();
    const auto zenPath  = tmp.path / "light_presets.zen.json";
    WorldData::writeZen(original, zenPath);
    const auto bytes   = gothicglb::readFile(zenPath);
    const auto baseZen = Baseline::parseZen(bytes, "light_presets.zen.json");
    const auto actZen  = WorldData::parseZen(bytes, "light_presets.zen.json");
    CHECK(WorldData::compareZen(original, actZen).empty());
    CHECK(WorldData::compareZen(baseZen, actZen).empty());
  }

  // Cutscene library ZEN: format=2 UTF-8
  {
    const auto original = makeCutsceneZen(24, true);
    const auto zenPath  = tmp.path / "cutscene_v2.zen.json";
    WorldData::writeZen(original, zenPath);
    const auto bytes   = gothicglb::readFile(zenPath);
    const auto baseZen = Baseline::parseZen(bytes, "cutscene_v2.zen.json");
    const auto actZen  = WorldData::parseZen(bytes, "cutscene_v2.zen.json");
    CHECK(WorldData::compareZen(original, actZen).empty());
    CHECK(WorldData::compareZen(baseZen, actZen).empty());
  }

  // Cutscene library ZEN: format=1 legacy Windows-1251 subtitles
  {
    const std::string legacyWin1251Bytes = "\xCF\xF0\xE8\xE2\xE5\xF2"; // "Привет" in CP1251
    const std::string encodedText = DefinitionJson::encode(legacyWin1251Bytes);
    const std::string json =
      std::string(R"({"format":1,"source":{"world":"OU.DAT","size":1024,"crc32":42},"kind":"cutscene_library","blocks":[)") +
      R"({"object_id":0,"class":"zCCSBlock","name":"BLK_1251","block":{"object_id":1,"class":"zCCSAtomicBlock","message":{"object_id":2,"class":"oCMsgConversation","type":0,"text":")" +
      encodedText +
      R"(","name":"L1.WAV","high_priority":false,"used":false,"deleted":false},"synchronized":true}}]})";
    const auto bytes   = toBytes(json);
    const auto baseZen = Baseline::parseZen(bytes, "legacy_ou");
    const auto actZen  = WorldData::parseZen(bytes, "legacy_ou");
    CHECK(WorldData::compareZen(baseZen, actZen).empty());
    CHECK(actZen.blocks.size() == 1);
    auto atomic = std::get<std::shared_ptr<asset::CutsceneAtomicBlock>>(actZen.blocks[0]->block);
    CHECK(atomic->message->text == "\xD0\x9F\xD1\x80\xD0\xB8\xD0\xB2\xD0\xB5\xD1\x82");
  }

  // WorldData::write + read (OUTDOOR and INDOOR) + overrideDir + WayNet empty
  for(const auto mode : {asset::BspTreeType::OUTDOOR, asset::BspTreeType::INDOOR}) {
    const auto worldDir = tmp.path / (mode == asset::BspTreeType::OUTDOOR ? "world_outdoor" : "world_indoor");
    const auto original = makeWorldData(40, mode);
    WorldData::write(original, worldDir);

    const auto baseData = Baseline::read(worldDir);
    const auto actData  = WorldData::read(worldDir);
    CHECK(WorldData::compare(original, actData).empty());
    CHECK(WorldData::compare(baseData, actData).empty());

    // isIndoor sanity on OUTDOOR closed cube
    if(mode == asset::BspTreeType::OUTDOOR) {
      CHECK(WorldData::isIndoor(actData.bsp.mode, actData.rooms, {-200.f, 0.f, 0.f}));
      CHECK(!WorldData::isIndoor(actData.bsp.mode, actData.rooms, {400.f, 0.f, 400.f}));
      }
    }

  // overrideDir (replacing vobs.json and waynet.json with empty vobs / empty waynet)
  {
    const auto baseDir     = tmp.path / "override_base";
    const auto overrideDir = tmp.path / "override_layer";
    fs::create_directories(overrideDir);
    WorldData::write(makeWorldData(12), baseDir);
    writeFileText(overrideDir / "vobs.json",
                  R"({"format":1,"source":{"world":"SYNTH_WORLD.ZEN","size":654321,"crc32":324478056},"vobs":[]})");
    writeFileText(overrideDir / "waynet.json",
                  R"({"format":1,"source":{"world":"SYNTH_WORLD.ZEN","size":654321,"crc32":324478056},"waynet":{"object_id":0,"class":"zCWayNet","points":[],"edges":[]}})");
    const auto baseOv = Baseline::read(baseDir, overrideDir);
    const auto actOv  = WorldData::read(baseDir, overrideDir);
    CHECK(WorldData::compare(baseOv, actOv).empty());
    CHECK(actOv.vobs.empty());
    CHECK(actOv.waynet != nullptr && actOv.waynet->points.empty() && actOv.waynet->edges.empty());
  }
  }

// ============================================================================
// 3. Object ID topologies (out-of-order, sparse, dense/sparse coexistence, cycles)
// ============================================================================
std::string makeMinimalVobJson(uint64_t objectId, const std::string& vobName, const std::string& extraChildren = "[]") {
  std::ostringstream ss;
  ss << "{\"object_id\":" << objectId
     << R"(,"class":"zCVob","type":0,"id":)" << (objectId & 0xFFFFFFFFu)
     << R"(,"bbox":{"min":[0,0,0],"max":[1,1,1]},"position":[1.5,2.5,3.5],"rotation":[[1,0,0],[0,1,0],[0,0,1]],)"
     << R"("show_visual":true,"sprite_camera_facing_mode":"NONE","cd_static":true,"cd_dynamic":false,)"
     << R"("vob_static":false,"dynamic_shadows":"NONE","physics_enabled":false,"anim_mode":"NONE",)"
     << R"("bias":0,"ambient":false,"anim_strength":0,"far_clip_scale":1,"preset_name":"P",)"
     << "\"vob_name\":" << gothicglb::jsonString(vobName)
     << R"(,"visual_name":"V","associated_visual_type":"UNKNOWN","visual_decal":null,"visual":null,"ai":null,"event_manager":null,)"
     << R"("sleep_mode":0,"next_on_timer":0,"rigid_body":null,"children":)" << extraChildren << "}";
  return ss.str();
  }

std::string wrapWorldZen(const std::string& vobsArrayJson, const std::string& waynetJson = "null") {
  return R"({"format":1,"source":{"world":"TOPO.ZEN","size":1,"crc32":1},"kind":"world","vobs":)" +
         vobsArrayJson + R"(,"waynet":)" + waynetJson + "}";
  }

void testObjectIdTopologiesAndCycles() {
  std::puts("[3/5] Testing out-of-order, sparse, dense/sparse coexistence, and ref precedence...");

  // 1. Out-of-order within dense window (5, 0, 3, 1, 2, 4) + aliases
  {
    const std::string vobs = "[" +
      makeMinimalVobJson(5, "ID5") + "," +
      makeMinimalVobJson(0, "ID0") + "," +
      makeMinimalVobJson(3, "ID3") + "," +
      makeMinimalVobJson(1, "ID1") + "," +
      makeMinimalVobJson(2, "ID2") + "," +
      makeMinimalVobJson(4, "ID4") +
      R"(,{"ref":5},{"ref":0},{"ref":2}] )";
    const auto bytes   = toBytes(wrapWorldZen(vobs));
    const auto baseZen = Baseline::parseZen(bytes, "ooo_dense");
    const auto actZen  = WorldData::parseZen(bytes, "ooo_dense");
    CHECK(WorldData::compareZen(baseZen, actZen).empty());
    CHECK(actZen.vobs.size() == 9);
    CHECK(actZen.vobs[6] == actZen.vobs[0]);
    CHECK(actZen.vobs[7] == actZen.vobs[1]);
    CHECK(actZen.vobs[8] == actZen.vobs[4]);
  }

  // 2. Huge sparse IDs (0, 1000000, 1000000000ULL, UINT64_MAX) + refs
  {
    const std::string vobs = "[" +
      makeMinimalVobJson(0ULL, "S0") + "," +
      makeMinimalVobJson(1000000ULL, "S1M") + "," +
      makeMinimalVobJson(1000000000ULL, "S1B") + "," +
      makeMinimalVobJson(std::numeric_limits<uint64_t>::max(), "SMAX") + "," +
      R"({"ref":18446744073709551615},{"ref":1000000000}])";
    const auto bytes   = toBytes(wrapWorldZen(vobs));
    const auto baseZen = Baseline::parseZen(bytes, "huge_sparse");
    const auto actZen  = WorldData::parseZen(bytes, "huge_sparse");
    CHECK(WorldData::compareZen(baseZen, actZen).empty());
    CHECK(actZen.vobs.size() == 6);
    CHECK(actZen.vobs[4] == actZen.vobs[3]);
    CHECK(actZen.vobs[5] == actZen.vobs[2]);
  }

  // 3. Early sparse ID (2000) when denseObjects is empty, then dense IDs 0..2005 (denseObjects grows past 2000)
  {
    std::string vobs = "[" + makeMinimalVobJson(2000ULL, "EARLY_SPARSE");
    for(uint64_t id = 0; id <= 2005; ++id) {
      if(id == 2000) continue;
      vobs += "," + makeMinimalVobJson(id, "DENSE_" + std::to_string(id));
      }
    vobs += R"(,{"ref":2000},{"ref":1999},{"ref":2005}])";
    const auto bytes   = toBytes(wrapWorldZen(vobs));
    const auto baseZen = Baseline::parseZen(bytes, "sparse_then_dense");
    const auto actZen  = WorldData::parseZen(bytes, "sparse_then_dense");
    CHECK(WorldData::compareZen(baseZen, actZen).empty());
    CHECK(actZen.vobs[2006] == actZen.vobs[0]);
  }

  // 4. "ref" precedence over "object_id" and numeric enum fallback
  {
    std::string vobs = "[" + makeMinimalVobJson(0, "TARGET_0") +
                       R"(,{"ref":0,"object_id":999,"class":"zCFakeIgnored"})" + "]";
    const auto bytes   = toBytes(wrapWorldZen(vobs));
    const auto baseZen = Baseline::parseZen(bytes, "ref_precedence");
    const auto actZen  = WorldData::parseZen(bytes, "ref_precedence");
    CHECK(WorldData::compareZen(baseZen, actZen).empty());
    CHECK(actZen.vobs.size() == 2 && actZen.vobs[1] == actZen.vobs[0]);
  }
  }

// ============================================================================
// 4. Exact std::runtime_error::what() parity across malformed inputs
// ============================================================================
void testErrorParity() {
  std::puts("[4/5] Testing exact std::runtime_error::what() parity across malformed inputs...");

  auto checkZenErr = [](std::string_view jsonText, const std::string& what, std::string_view mustContain) {
    const auto bytes = toBytes(jsonText);
    bool baseThrew = false, actThrew = false;
    std::string baseWhat, actWhat;
    try { (void)Baseline::parseZen(bytes, what); }
    catch(const std::runtime_error& e) { baseThrew = true; baseWhat = e.what(); }
    try { (void)WorldData::parseZen(bytes, what); }
    catch(const std::runtime_error& e) { actThrew = true; actWhat = e.what(); }
    if(!baseThrew || !actThrew || baseWhat != actWhat || actWhat.find(mustContain) == std::string::npos) {
      std::fprintf(stderr, "Error parity mismatch (%s):\n  baseThrew=%d base='%s'\n  actThrew=%d act='%s'\n  expect='%.*s'\n",
                   what.c_str(), int(baseThrew), baseWhat.c_str(), int(actThrew), actWhat.c_str(),
                   int(mustContain.size()), mustContain.data());
      CHECK(false);
      }
    };

  auto checkDirErr = [](const fs::path& dir, std::string_view mustContain, const char* label) {
    bool baseThrew = false, actThrew = false;
    std::string baseWhat, actWhat;
    try { (void)Baseline::read(dir); }
    catch(const std::runtime_error& e) { baseThrew = true; baseWhat = e.what(); }
    try { (void)WorldData::read(dir); }
    catch(const std::runtime_error& e) { actThrew = true; actWhat = e.what(); }
    if(!baseThrew || !actThrew || baseWhat != actWhat || actWhat.find(mustContain) == std::string::npos) {
      std::fprintf(stderr, "Dir error parity mismatch (%s):\n  baseThrew=%d base='%s'\n  actThrew=%d act='%s'\n  expect='%.*s'\n",
                   label, int(baseThrew), baseWhat.c_str(), int(actThrew), actWhat.c_str(),
                   int(mustContain.size()), mustContain.data());
      CHECK(false);
      }
    };

  // Document/format/kind errors
  checkZenErr("{bad", "bad_json", "JSON error at");
  checkZenErr("[]", "top_arr", "expected object");
  checkZenErr("123", "top_num", "expected object");
  checkZenErr(R"({"source":{"world":"W","size":1,"crc32":1}})", "no_fmt", "missing field format");
  checkZenErr(R"({"format":"1","source":{"world":"W","size":1,"crc32":1}})", "str_fmt", "unsupported format");
  checkZenErr(R"({"format":3,"source":{"world":"W","size":1,"crc32":1}})", "fmt3", "unsupported format");
  checkZenErr(R"({"format":2,"source":{"world":"W","size":1,"crc32":1},"kind":"world"})", "fmt2_world", "unsupported format");
  checkZenErr(R"({"format":1,"source":{"world":"W","size":1,"crc32":1},"kind":"bogus"})", "bad_kind", "unknown ZEN kind bogus");
  checkZenErr(R"({"format":2,"source":{"world":"W","size":1,"crc32":1},"kind":"cutscene_library","blocks":[null]})",
              "null_cs", "null cutscene library root");

  // Missing fields & wrong types
  checkZenErr(R"({"format":1,"source":{"world":"W","size":1,"crc32":1},"kind":"world"})", "no_vobs", "missing field vobs");
  checkZenErr(R"({"format":1,"source":{"world":"W","size":1,"crc32":1},"kind":"world","vobs":[]})", "no_waynet", "missing field waynet");
  checkZenErr(R"({"format":1,"source":123,"kind":"world","vobs":[],"waynet":null})", "bad_src", "expected object");
  checkZenErr(wrapWorldZen("{}"), "vobs_obj", "expected array");
  checkZenErr(wrapWorldZen("[123]"), "vob_num", "expected archive object");
  checkZenErr(wrapWorldZen(R"([{"object_id":0,"class":"zCVob","type":"NOT_A_VOB_TYPE"}])"), "bad_enum", "unknown enum name NOT_A_VOB_TYPE");
  checkZenErr(wrapWorldZen(R"([{"object_id":0,"class":"zCVob","type":0,"id":-1}])"), "bad_u32", "unsigned integer out of range");
  checkZenErr(wrapWorldZen(R"([{"object_id":0,"class":"zCVob","type":0,"id":0,"bbox":{"min":[0,0,0],"max":[1,1,1]},"position":[1,2]}])"),
              "bad_vec3", "expected array of 3 elements");
  checkZenErr(wrapWorldZen(R"([{"object_id":0,"class":"zCVob","type":0,"id":0,"bbox":{"min":[0,0,0],"max":[1,1,1]},"position":["x",0,0]}])"),
              "bad_float", "expected float");
  checkZenErr(wrapWorldZen(R"([{"object_id":0,"class":"zCVob","type":0,"id":0,"bbox":{"min":[0,0,0],"max":[1,1,1]},"position":[1e300,0,0]}])"),
              "inf_float", "float out of range");
  checkZenErr(wrapWorldZen(R"([{"object_id":0,"class":"zCVob","type":0,"id":0,"bbox":{"min":[0,0,0],"max":[1,1,1]},"position":[0,0,0],"rotation":[[1,0,0],[0,1,0],[0,0,1]],"show_visual":1}])"),
              "bad_bool", "expected boolean");
  checkZenErr(wrapWorldZen(R"([{"object_id":0,"class":"zCVob","type":0,"id":0,"bbox":{"min":[0,0,0],"max":[1,1,1]},"position":[0,0,0],"rotation":[[1,0,0],[0,1,0],[0,0,1]],"show_visual":true,"sprite_camera_facing_mode":"NONE","cd_static":true,"cd_dynamic":false,"vob_static":false,"dynamic_shadows":"NONE","physics_enabled":false,"anim_mode":"NONE","bias":999999999999}])"),
              "bad_i32", "integer out of range");
  checkZenErr(wrapWorldZen(R"([{"object_id":0,"class":"zCVob","type":0,"id":0,"bbox":{"min":[0,0,0],"max":[1,1,1]},"position":[0,0,0],"rotation":[[1,0,0],[0,1,0],[0,0,1]],"show_visual":true,"sprite_camera_facing_mode":"NONE","cd_static":true,"cd_dynamic":false,"vob_static":false,"dynamic_shadows":"NONE","physics_enabled":false,"anim_mode":"NONE","bias":0,"ambient":false,"anim_strength":0,"far_clip_scale":1,"preset_name":42}])"),
              "bad_str", "expected string");
  checkZenErr(wrapWorldZen(R"([{"object_id":0,"class":"zCVob","type":0,"id":0,"bbox":{"min":[0,0,0],"max":[1,1,1]}}])"),
              "miss_pos", "missing field position");

  // Archive class & object_id/ref errors
  checkZenErr(wrapWorldZen(R"([{"object_id":0,"class":"zCFakeClass"}])"), "unk_class_ascii", "unknown archive class zCFakeClass");
  checkZenErr(wrapWorldZen("[" + std::string(R"({"object_id":0,"class":"zCFake_)") + "\xC3\xA4\"}]"),
              "unk_class_nonascii", "unknown archive class zCFake_\xE4");
  checkZenErr(wrapWorldZen(R"([{"object_id":0,"class":42}])"), "class_non_str", "expected string");
  checkZenErr(wrapWorldZen(R"([{"ref":42}])"), "unres_dense", "unresolved object reference 42");
  checkZenErr(wrapWorldZen(R"([{"ref":9999999999}])"), "unres_sparse", "unresolved object reference 9999999999");
  checkZenErr(wrapWorldZen("[" + makeMinimalVobJson(0, "A") + "," + makeMinimalVobJson(0, "B") + "]"),
              "dup_dense", "duplicate object_id 0");
  checkZenErr(wrapWorldZen("[" + makeMinimalVobJson(1000000000ULL, "A") + "," + makeMinimalVobJson(1000000000ULL, "B") + "]"),
              "dup_sparse", "duplicate object_id 1000000000");
  // Early sparse ID (2000) then dense 0..2000 (duplicate 2000 after denseObjects grew past 2000!)
  {
    std::string vobs = "[" + makeMinimalVobJson(2000ULL, "EARLY");
    for(uint64_t id = 0; id <= 2000; ++id) vobs += "," + makeMinimalVobJson(id, "D");
    vobs += "]";
    checkZenErr(wrapWorldZen(vobs), "dup_early_sparse_then_dense", "duplicate object_id 2000");
  }
  // Unknown class throws BEFORE duplicate object_id check
  checkZenErr(wrapWorldZen("[" + makeMinimalVobJson(0, "A") + R"(,{"object_id":0,"class":"zCFakeBeforeDup"}])"),
              "unk_before_dup", "unknown archive class zCFakeBeforeDup");
  checkZenErr(wrapWorldZen(R"([{"object_id":0,"class":"zCEventManager","cleared":false,"active":false,"cutscene":null}])"),
              "wrong_class", "object reference has the wrong class");
  checkZenErr(R"({"format":2,"source":{"world":"OU.BIN","size":1,"crc32":1},"kind":"cutscene_library","blocks":[{"object_id":0,"class":"zCCSBlock","name":"B","block":{"object_id":1,"class":"zCEventManager","cleared":false,"active":false,"cutscene":null}}]})",
              "bad_cs_blk", "invalid cutscene block");

  // WayNet errors
  checkZenErr(wrapWorldZen("[]", R"({"object_id":0,"class":"zCWayNet","points":[]})"), "wn_miss_edges", "missing field edges");
  checkZenErr(wrapWorldZen("[]", R"({"object_id":0,"class":"zCWayNet","points":[],"edges":"bad"})"), "wn_bad_edges", "expected array");
  checkZenErr(wrapWorldZen("[]", R"({"object_id":0,"class":"zCWayNet","points":[],"edges":[[0]]})"), "wn_edge_len", "expected array of 2 elements");
  checkZenErr(wrapWorldZen("[]", R"({"object_id":0,"class":"zCWayNet","points":[],"edges":[[0,"x"]]})"), "wn_edge_type", "unsigned integer out of range");
  checkZenErr(wrapWorldZen("[]", R"({"object_id":0,"class":"zCWayNet","points":[{"object_id":1,"class":"zCWaypoint","name":"W0","water_depth":0,"under_water":false,"position":[0,0,0],"direction":[0,0,1],"free_point":false}],"edges":[[0,1]]})"),
              "wn_oob", "waypoint edge outside points");
  // OOB edge followed by malformed element must throw edges: expected array (not OOB!)
  checkZenErr(wrapWorldZen("[]", R"({"object_id":0,"class":"zCWayNet","points":[{"object_id":1,"class":"zCWaypoint","name":"W0","water_depth":0,"under_water":false,"position":[0,0,0],"direction":[0,0,1],"free_point":false}],"edges":[[0,999],"bad"]})"),
              "wn_oob_then_malformed", "edges: world data: expected array");

  // Directory-based errors: source mismatch, sectors.json, bsp.bin, rooms.bin
  TempDirGuard tmp("worlddata-errs");
  const auto validDir = tmp.path / "valid";
  WorldData::write(makeWorldData(4), validDir);

  auto makeMutatedCopy = [&](const std::string& name) {
    const auto dir = tmp.path / name;
    fs::create_directories(dir);
    for(const auto* f : {"vobs.json", "waynet.json", "sectors.json", "bsp.bin", "rooms.bin"})
      fs::copy_file(validDir / f, dir / f, fs::copy_options::overwrite_existing);
    return dir;
    };

  // Source mismatch in waynet.json
  {
    const auto d = makeMutatedCopy("src_mismatch");
    writeFileText(d / "waynet.json", R"({"format":1,"source":{"world":"OTHER.ZEN","size":654321,"crc32":324478056},"waynet":null})");
    checkDirErr(d, "source name, size or CRC32 differs", "source_mismatch");
  }
  // sectors.json missing sectors
  {
    const auto d = makeMutatedCopy("miss_sectors");
    writeFileText(d / "sectors.json", R"({"format":1,"source":{"world":"SYNTH_WORLD.ZEN","size":654321,"crc32":324478056},"name":"SYNTH_WORLD","bbox":{"min":[0,0,0],"max":[1,1,1]},"mode":"OUTDOOR"})");
    checkDirErr(d, "missing field sectors", "miss_sectors");
  }
  // sector room index mismatch
  {
    const auto d = makeMutatedCopy("bad_room_idx");
    writeFileText(d / "sectors.json", R"({"format":1,"source":{"world":"SYNTH_WORLD.ZEN","size":654321,"crc32":324478056},"name":"SYNTH_WORLD","bbox":{"min":[0,0,0],"max":[1,1,1]},"mode":"OUTDOOR","sectors":[{"name":"S0","node_indices":[0],"portal_polygon_indices":[],"room":1}]})");
    checkDirErr(d, "sector room index differs from sector order", "bad_room_idx");
  }
  // sector leaf index OOB
  {
    const auto d = makeMutatedCopy("bad_sector_leaf");
    writeFileText(d / "sectors.json", R"({"format":1,"source":{"world":"SYNTH_WORLD.ZEN","size":654321,"crc32":324478056},"name":"SYNTH_WORLD","bbox":{"min":[0,0,0],"max":[1,1,1]},"mode":"OUTDOOR","sectors":[{"name":"SECTOR_ROOM_0","node_indices":[99],"portal_polygon_indices":[],"room":0},{"name":"SECTOR_EMPTY_1","node_indices":[1],"portal_polygon_indices":[],"room":1}]})");
    checkDirErr(d, "sector SECTOR_ROOM_0: leaf index out of range", "bad_sector_leaf");
  }

  // bsp.bin errors
  {
    const auto d = makeMutatedCopy("bsp_hdr");
    writeFileText(d / "bsp.bin", "NOPE000000000000");
    checkDirErr(d, "bsp.bin: invalid GWBS header", "bsp_hdr");
  }
  {
    const auto d = makeMutatedCopy("bsp_ver");
    auto b = gothicglb::readFile(d / "bsp.bin");
    b[4] = 2;
    writeFileBytes(d / "bsp.bin", b);
    checkDirErr(d, "bsp.bin: unsupported version", "bsp_ver");
  }
  {
    const auto d = makeMutatedCopy("bsp_trunc");
    auto b = gothicglb::readFile(d / "bsp.bin");
    b.resize(20);
    writeFileBytes(d / "bsp.bin", b);
    checkDirErr(d, "bsp.bin: truncated nodes", "bsp_trunc");
  }
  {
    const auto d = makeMutatedCopy("bsp_noderef");
    auto b = gothicglb::readFile(d / "bsp.bin");
    // node 0 front_index is at offset 12 + 40 = 52
    b[52] = 99; b[53] = 0; b[54] = 0; b[55] = 0;
    writeFileBytes(d / "bsp.bin", b);
    checkDirErr(d, "bsp.bin: node reference out of range", "bsp_noderef");
  }
  {
    const auto d = makeMutatedCopy("bsp_trailing");
    auto b = gothicglb::readFile(d / "bsp.bin");
    b.push_back(0xAA);
    writeFileBytes(d / "bsp.bin", b);
    checkDirErr(d, "bsp.bin: invalid leaf count or trailing bytes", "bsp_trailing");
  }
  {
    const auto d = makeMutatedCopy("bsp_nonleaf");
    auto b = gothicglb::readFile(d / "bsp.bin");
    // first leaf index is 8 bytes from end; set to node 0 (non-leaf)
    const size_t leaf0 = b.size() - 8;
    b[leaf0] = 0; b[leaf0 + 1] = 0; b[leaf0 + 2] = 0; b[leaf0 + 3] = 0;
    writeFileBytes(d / "bsp.bin", b);
    checkDirErr(d, "bsp.bin: leaf reference is not a leaf node", "bsp_nonleaf");
  }

  // rooms.bin errors
  {
    const auto d = makeMutatedCopy("rooms_hdr");
    writeFileText(d / "rooms.bin", "NOPE00000000");
    checkDirErr(d, "rooms.bin: invalid GWRM header", "rooms_hdr");
  }
  {
    const auto d = makeMutatedCopy("rooms_ver");
    auto b = gothicglb::readFile(d / "rooms.bin");
    b[4] = 2;
    writeFileBytes(d / "rooms.bin", b);
    checkDirErr(d, "rooms.bin: unsupported version", "rooms_ver");
  }
  {
    const auto d = makeMutatedCopy("rooms_cnt");
    auto b = gothicglb::readFile(d / "rooms.bin");
    b[8] = 5;
    writeFileBytes(d / "rooms.bin", b);
    checkDirErr(d, "rooms.bin: room/sector count differs", "rooms_cnt");
  }
  {
    const auto d = makeMutatedCopy("rooms_trunc_rooms");
    auto b = gothicglb::readFile(d / "rooms.bin");
    b.resize(40); // 12 + 28 -> room count=2 > (40-12)/28
    writeFileBytes(d / "rooms.bin", b);
    checkDirErr(d, "rooms.bin: truncated rooms", "rooms_trunc_rooms");
  }
  {
    const auto d = makeMutatedCopy("rooms_trunc_tri");
    auto b = gothicglb::readFile(d / "rooms.bin");
    b.resize(440); // 12 + 28 + 400 -> 12 triangles > 400/36
    writeFileBytes(d / "rooms.bin", b);
    checkDirErr(d, "rooms.bin: truncated triangles", "rooms_trunc_tri");
  }
  {
    const auto d = makeMutatedCopy("rooms_nan");
    auto b = gothicglb::readFile(d / "rooms.bin");
    // room[0].min.x is at byte offset 12
    const uint32_t nanBits = 0x7FC00000u;
    for(size_t i = 0; i < 4; ++i) b[12 + i] = uint8_t(nanBits >> (8 * i));
    writeFileBytes(d / "rooms.bin", b);
    checkDirErr(d, "rooms.bin: non-finite coordinate", "rooms_nan");
  }
  {
    const auto d = makeMutatedCopy("rooms_trailing");
    auto b = gothicglb::readFile(d / "rooms.bin");
    b.push_back(0xBB);
    writeFileBytes(d / "rooms.bin", b);
    checkDirErr(d, "rooms.bin: trailing bytes", "rooms_trailing");
  }
  }

// ============================================================================
// 5. ScopedAllocCounter invariants & Paired A/B/B/A microbenchmarks
// ============================================================================
double percentileMs(std::vector<double> samples, double q) {
  if(samples.empty())
    return 0.0;
  std::sort(samples.begin(), samples.end());
  const double idx = q * double(samples.size() - 1u);
  const size_t lo  = static_cast<size_t>(idx);
  const size_t hi  = std::min(lo + 1u, samples.size() - 1u);
  const double f   = idx - double(lo);
  return samples[lo] * (1.0 - f) + samples[hi] * f;
  }

template<class ResultT, class BaselineFn, class ActualFn, class VerifyFn>
void runPairedBench(const char* name,
                    size_t warmupRounds,
                    size_t measureRounds,
                    BaselineFn&& runBaseline,
                    ActualFn&& runActual,
                    VerifyFn&& verify) {
  uint64_t beforeAllocs = 0, beforeBytes = 0;
  uint64_t afterAllocs  = 0, afterBytes  = 0;

  // Parity + allocation check
  {
    ResultT baseRes{};
    ResultT actRes{};
    {
      ScopedAllocCounter c(beforeAllocs, beforeBytes);
      baseRes = runBaseline();
    }
    {
      ScopedAllocCounter c(afterAllocs, afterBytes);
      actRes = runActual();
    }
    verify(baseRes, actRes);
    if constexpr(kCanCountAllocs) {
      CHECK(afterAllocs < beforeAllocs);
      CHECK(afterBytes < beforeBytes);
      }
  }

  for(size_t w = 0; w < warmupRounds; ++w) {
    auto a = runBaseline();
    doNotOptimize(a);
    benchSink ^= uint64_t(w);
    auto b = runActual();
    doNotOptimize(b);
    benchSink ^= uint64_t(w + 1u);
    }

  std::vector<double> beforeMs;
  std::vector<double> afterMs;
  beforeMs.reserve(measureRounds * 2u);
  afterMs.reserve(measureRounds * 2u);

  auto timeBefore = [&]() {
    std::atomic_signal_fence(std::memory_order_acq_rel);
    const auto t0 = Clock::now();
    auto res = runBaseline();
    doNotOptimize(res);
    std::atomic_signal_fence(std::memory_order_acq_rel);
    const auto t1 = Clock::now();
    beforeMs.push_back(std::chrono::duration<double, std::milli>(t1 - t0).count());
    };
  auto timeAfter = [&]() {
    std::atomic_signal_fence(std::memory_order_acq_rel);
    const auto t0 = Clock::now();
    auto res = runActual();
    doNotOptimize(res);
    std::atomic_signal_fence(std::memory_order_acq_rel);
    const auto t1 = Clock::now();
    afterMs.push_back(std::chrono::duration<double, std::milli>(t1 - t0).count());
    };

  // Interleaved A/B/B/A schedule
  for(size_t r = 0; r < measureRounds; ++r) {
    timeBefore();
    timeAfter();
    timeAfter();
    timeBefore();
    }

  const double beforeP50 = percentileMs(beforeMs, 0.50);
  const double afterP50  = percentileMs(afterMs, 0.50);
  const double beforeP95 = percentileMs(beforeMs, 0.95);
  const double afterP95  = percentileMs(afterMs, 0.95);

  std::printf("BENCH %-22s rounds=%zu before_allocs=%llu after_allocs=%llu before_bytes=%llu after_bytes=%llu "
              "before_p50_ms=%.3f after_p50_ms=%.3f before_p95_ms=%.3f after_p95_ms=%.3f\n",
              name, measureRounds * 2u,
              static_cast<unsigned long long>(beforeAllocs),
              static_cast<unsigned long long>(afterAllocs),
              static_cast<unsigned long long>(beforeBytes),
              static_cast<unsigned long long>(afterBytes),
              beforeP50, afterP50, beforeP95, afterP95);
  }

void testAllocInvariantsAndBenchmarks() {
  std::puts("[5/5] Running ScopedAllocCounter invariants and paired A/B/B/A microbenchmarks...");
  TempDirGuard tmp("worlddata-bench");

  auto verifyZen = [](const WorldData::ZenFile& base, const WorldData::ZenFile& act) {
    const auto diff = WorldData::compareZen(base, act);
    if(!diff.empty()) {
      std::fprintf(stderr, "Benchmark Zen parity diff: %s\n", diff.c_str());
      CHECK(false);
      }
    };

  // 1. 2k_world_parseZen
  {
    const auto data = makeWorldData(2000);
    WorldData::ZenFile z;
    z.source = data.source;
    z.kind   = "world";
    z.vobs   = data.vobs;
    z.waynet = data.waynet;
    const auto path = tmp.path / "world_2k.zen.json";
    WorldData::writeZen(z, path);
    const auto bytes = gothicglb::readFile(path);

    runPairedBench<WorldData::ZenFile>(
      "2k_world_parseZen", 2, 6,
      [&]() { return Baseline::parseZen(bytes, "2k_world_parseZen"); },
      [&]() { return WorldData::parseZen(bytes, "2k_world_parseZen"); },
      verifyZen);
  }

  // 2. 10k_world_parseZen
  {
    const auto data = makeWorldData(10000);
    WorldData::ZenFile z;
    z.source = data.source;
    z.kind   = "world";
    z.vobs   = data.vobs;
    z.waynet = data.waynet;
    const auto path = tmp.path / "world_10k.zen.json";
    WorldData::writeZen(z, path);
    const auto bytes = gothicglb::readFile(path);

    runPairedBench<WorldData::ZenFile>(
      "10k_world_parseZen", 1, 4,
      [&]() { return Baseline::parseZen(bytes, "10k_world_parseZen"); },
      [&]() { return WorldData::parseZen(bytes, "10k_world_parseZen"); },
      verifyZen);
  }

  // 3. 2k_world_read_dir
  {
    const auto dir = tmp.path / "world_2k_dir";
    WorldData::write(makeWorldData(2000), dir);

    runPairedBench<WorldData::Data>(
      "2k_world_read_dir", 2, 4,
      [&]() { return Baseline::read(dir); },
      [&]() { return WorldData::read(dir); },
      [](const WorldData::Data& base, const WorldData::Data& act) {
        const auto diff = WorldData::compare(base, act);
        if(!diff.empty()) {
          std::fprintf(stderr, "Benchmark Dir parity diff: %s\n", diff.c_str());
          CHECK(false);
          }
      });
  }

  // 4. 1k_cutscene_parseZen
  {
    const auto z    = makeCutsceneZen(1000, true);
    const auto path = tmp.path / "cutscene_1k.zen.json";
    WorldData::writeZen(z, path);
    const auto bytes = gothicglb::readFile(path);

    runPairedBench<WorldData::ZenFile>(
      "1k_cutscene_parseZen", 2, 6,
      [&]() { return Baseline::parseZen(bytes, "1k_cutscene_parseZen"); },
      [&]() { return WorldData::parseZen(bytes, "1k_cutscene_parseZen"); },
      verifyZen);
  }
  }

} // namespace

int main() {
  testUtf8AndJsonStrings();
  testParityAllTypesAndKinds();
  testObjectIdTopologiesAndCycles();
  testErrorParity();
  testAllocInvariantsAndBenchmarks();

  if(g_failCount != 0) {
    std::fprintf(stderr, "gothic-worlddata-read-contract FAILED (%d failures)\n", g_failCount);
    return 1;
    }
  std::puts("gothic-worlddata-read-contract PASSED");
  return 0;
  }
