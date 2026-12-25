#include "zonetrigger.h"

#include "asset/worldtypes.h"

#include "world/objects/npc.h"
#include "world/world.h"

ZoneTrigger::ZoneTrigger(const WorldEntities::SceneEntry* parent, World &world, const WorldEntities::SceneEntry& trig, Flags flags)
  :AbstractTrigger(parent,world,trig,flags){
  const auto& spec=*logic->signal;
  levelName=spec.destination;
  startVobName=spec.entrance;
  }

void ZoneTrigger::onIntersect(Npc &n) {
  if(isEnabled() && n.isPlayer() && !n.inTransit())
    world.triggerChangeWorld(levelName, startVobName);
  }
