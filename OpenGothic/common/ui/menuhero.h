#pragma once

#include <Tempest/Point>

#include "game/gametime.h"

class GameSession;
class World;
namespace MenuScenes { struct Scene; }

// The hero in the world behind the main menu (ui/menubackdrop.h): he stands in the pose of the scene with empty
// hands and faces the camera. Nobody controls him.
namespace MenuHero {

gtime time (const MenuScenes::Scene& scene);
void  place(World& world, const MenuScenes::Scene& scene);
// Puts the camera before him, from where he really stands.
void  aim  (GameSession& game, const MenuScenes::Scene& scene);
// After a step of the world, which has stepped him too: his pose, and the camera if he moved from `was`.
void  pose (GameSession& game, const MenuScenes::Scene& scene, const Tempest::Vec3& was);

}
