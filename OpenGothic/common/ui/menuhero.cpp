#include "menuhero.h"

#include "camera.h"
#include "game/gamesession.h"
#include "ui/menuscenes.h"
#include "world/objects/npc.h"
#include "world/world.h"

#include <cmath>
#include <stdexcept>

using namespace Tempest;

namespace {
constexpr float BodyMiddle = 90; // over the ground, cm: the scenes count the camera from it
}

gtime MenuHero::time(const MenuScenes::Scene& scene) {
  return gtime(0,int32_t(std::lround(scene.hour*60.f)));
  }

void MenuHero::place(World& world, const MenuScenes::Scene& scene) {
  auto* hero = world.player();
  if(hero==nullptr)
    throw std::runtime_error("no hero for the menu");
  const auto eye = MenuScenes::eye(scene.at,scene.look);
  hero->setPosition(scene.at);
  hero->setDirection(eye.pos-scene.at);
  hero->closeWeapon(true);
  }

void MenuHero::aim(GameSession& game) {
  const auto* scene = game.menuScene();
  const auto* hero  = game.player();
  if(scene==nullptr || hero==nullptr)
    return;
  const auto eye = MenuScenes::eye(hero->position()+Vec3(0,BodyMiddle,0),scene->look);
  game.camera().lookFrom(eye.pos,eye.dir);
  }

void MenuHero::tick(GameSession& game, uint64_t dt) {
  const auto* scene = game.menuScene();
  auto*       hero  = game.player();
  if(scene==nullptr || hero==nullptr)
    return;
  game.setTime(time(*scene));
  const auto was = hero->position();
  hero->tick(dt);
  const auto playing = hero->animNames();
  if(!hero->isInAir() && playing.find(MenuScenes::holds(scene->pose))==std::string::npos &&
     playing.find(MenuScenes::takes(scene->pose))==std::string::npos)
    hero->playAnimByName(MenuScenes::takes(scene->pose),BS_NONE);
  if((hero->position()-was).quadLength()>0.f)
    aim(game);
  }
