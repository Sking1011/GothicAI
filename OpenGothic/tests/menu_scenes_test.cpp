// The places behind the main menu (ui/menuscenes.h): the camera, the hour and the pose of a scene, the choice of one.
// CPU only: no device, no game data.
#include "ui/menuscenes.h"

#include <cmath>
#include <iostream>
#include <set>
#include <stdexcept>
#include <string>

using namespace Tempest;

namespace {
void require(bool condition, const std::string& message) {
  if(!condition)
    throw std::runtime_error(message);
  }

void near(const Vec3& got, const Vec3& want, const char* what) {
  require((got-want).length()<0.01f, std::string(what)+": got "+std::to_string(got.x)+" "+std::to_string(got.y)+" "+
                                     std::to_string(got.z));
  }
}

int main() {
  try {
    const MenuScenes::View view = {200,80,50,0};
    auto eye = MenuScenes::eye(Vec3(1000,10,500),0,view);
    near(eye.pos,Vec3(920,60,300),"behind and to the left, looking along +Z");
    near(eye.dir,Vec3(0,0,1),"direction +Z");
    eye = MenuScenes::eye(Vec3(),90,view);
    near(eye.pos,Vec3(-200,50,80),"behind and to the left, looking along +X");
    near(eye.dir,Vec3(1,0,0),"direction +X");
    eye = MenuScenes::eye(Vec3(),0,{0,0,0,30});
    near(eye.dir,Vec3(0,0.5f,std::sqrt(0.75f)),"a positive pitch looks up");

    std::set<std::string_view> names;
    for(uint32_t i=0; i<MenuScenes::all().size(); ++i) {
      const auto& scene = MenuScenes::all()[i];
      names.insert(scene.name);
      require(&MenuScenes::choose(scene.name,i+1)==&scene, "a name wins over the dice");
      require(&MenuScenes::choose("",i)==&scene, "every scene can come up");
      require(&MenuScenes::choose("no such place",i+10)==&scene, "an unknown name falls back to the dice");
      }
    require(names.size()==10, "ten different names");

    // The name tells the light: the sun rises at 4:45 and goes down at 21:33 (graphics/sky/sky.cpp).
    size_t nights = 0, dawns = 0;
    for(const auto& scene:MenuScenes::all()) {
      const bool night = scene.name.ends_with("-night");
      const bool dawn  = scene.name.ends_with("-dawn");
      require(night || dawn || scene.name.ends_with("-sunset"), "a dawn, a sunset or a night");
      require(night ? scene.hour>=22.5f && scene.hour<24.f :
              dawn  ? scene.hour>=5.f && scene.hour<=5.5f : scene.hour>=21.f && scene.hour<21.55f,
              std::string(scene.name)+": the hour does not fit the name");
      nights += night;
      dawns  += dawn;
      }
    require(nights==3 && dawns==3, "three nights and three dawns");

    using MenuScenes::Pose;
    require(MenuScenes::choose("harbour-dawn",0).pose==Pose::Arms, "arms on the chest in the harbour at dawn");
    require(MenuScenes::choose("lighthouse-sunset",0).pose==Pose::Hips, "hands on the hips at the lighthouse");
    require(MenuScenes::takes(Pose::Arms)=="T_STAND_2_LGUARD" && MenuScenes::holds(Pose::Arms)=="S_LGUARD", "arms");
    require(MenuScenes::takes(Pose::Hips)=="T_STAND_2_HGUARD" && MenuScenes::holds(Pose::Hips)=="S_HGUARD", "hips");

    std::cout << "menu scenes: passed\n";
    return 0;
    }
  catch(const std::exception& e) {
    std::cerr << "menu scenes: " << e.what() << "\n";
    return 1;
    }
  }
