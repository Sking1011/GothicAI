#pragma once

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
void  aim  (GameSession& game);
// A step of his, after the step of the world: it passes over the hero while the camera is free.
void  tick (GameSession& game, uint64_t dt);

}
