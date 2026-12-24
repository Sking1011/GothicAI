#pragma once

#include <Tempest/Point>

#include <array>
#include <cstdint>
#include <string_view>

// The places of the world shown behind the main menu (ui/menubackdrop.h): where the hero stands, what is behind him,
// the hour and his pose. The weather, the light and the picture settings are the engine's own.
namespace MenuScenes {

inline constexpr std::string_view World = "newworld.zen";

enum class Pose : uint8_t {
  Arms,                    // on the chest
  Hips,
  };

struct Scene {
  std::string_view name;
  Tempest::Vec3    at;     // the hero, cm; he drops to the ground under it
  float            look;   // the side behind him, degrees, from +Z to +X
  float            hour;   // stands still while the menu is open
  Pose             pose;
  };

// The camera stands before the hero: he faces it from the right half of the frame.
struct View {
  float back  = 235;
  float side  = 102;
  float up    = 40;        // over the middle of his body
  float pitch = -1;        // degrees, + looks up
  };

struct Eye {
  Tempest::Vec3 pos;
  Tempest::Vec3 dir;       // unit length
  };

const std::array<Scene,10>& all();
// `hero` is the middle of the body of the hero where he really stands
Eye          eye(const Tempest::Vec3& hero, float look, const View& view = View());
// The animation that takes the pose and the one that holds it.
std::string_view takes(Pose pose);
std::string_view holds(Pose pose);
// The scene by its name; an empty or unknown name takes a random one by `dice`.
const Scene& choose(std::string_view name, uint32_t dice);

}
