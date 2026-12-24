#include "menuscenes.h"

#include <cmath>

using namespace Tempest;

const std::array<MenuScenes::Scene,10>& MenuScenes::all() {
  static const Vec3 lighthouse(-503,2347,15288);
  static const Vec3 harbour   (-1664,-110,-3960);
  // The sun of this engine goes down at 21:33 (graphics/sky/sky.cpp). In the original game, where the places were
  // chosen, it does so near 18:30, and their hour was 18:25. Here it rises at 4:45: before 5:00 dawn looks like a
  // sunset, after 5:30 like a day.
  static const std::array<Scene,10> scenes = {{
    {"lighthouse-sunset", lighthouse,                      205, 21.5f, Pose::Hips},
    {"falls-sunset",      Vec3(44372,2955,-25236),         240, 21.5f, Pose::Hips},
    {"lake-dawn",         Vec3(50482,1873,-6666),          235, 5.3f,  Pose::Arms},
    {"harbour-night",     harbour,                         295, 23.0f, Pose::Hips},
    {"harbour-dawn",      harbour,                         284, 5.1f,  Pose::Arms},
    {"pier-sunset",       Vec3(-7297,-159,-21132),         205, 21.5f, Pose::Hips},
    {"stones-sunset",     Vec3(60988.5f,2356.9f,-6737.9f), 215, 21.5f, Pose::Arms},
    {"monastery-dawn",    Vec3(42514.9f,4373.3f,15674.5f), 10,  5.1f,  Pose::Arms},
    {"shore-night",       Vec3(-10005,-588,-5863),         290, 23.0f, Pose::Arms},
    {"lighthouse-night",  lighthouse,                      357, 23.0f, Pose::Hips},
    }};
  return scenes;
  }

MenuScenes::Eye MenuScenes::eye(const Vec3& hero, float lookDeg, const View& view) {
  const float rad   = float(M_PI)/180.f;
  const float look  = lookDeg*rad;
  const float pitch = view.pitch*rad;
  const Vec3  ahead(std::sin(look),0,std::cos(look));
  const Vec3  right(ahead.z,0,-ahead.x);

  Eye ret;
  ret.pos = hero - ahead*view.back - right*view.side + Vec3(0,view.up,0);
  ret.dir = Vec3(ahead.x*std::cos(pitch),std::sin(pitch),ahead.z*std::cos(pitch));
  return ret;
  }

std::string_view MenuScenes::takes(Pose pose) {
  return pose==Pose::Arms ? "T_STAND_2_LGUARD" : "T_STAND_2_HGUARD";
  }

std::string_view MenuScenes::holds(Pose pose) {
  return pose==Pose::Arms ? "S_LGUARD" : "S_HGUARD";
  }

const MenuScenes::Scene& MenuScenes::choose(std::string_view name, uint32_t dice) {
  const auto& scenes = all();
  for(const auto& i:scenes)
    if(i.name==name)
      return i;
  return scenes[dice%scenes.size()];
  }
