// Ring-buffer AiQueue contract (common/world/aiqueue.*): zero heap allocation when empty,
// FIFO/pushFront wraparound across growth boundaries, AI_LookAtNpc coalescing, activity/noise removal.
#include "world/aiqueue.h"

#include <cstdio>
#include <cstdlib>
#include <limits>
#include <stdexcept>
#include <string>

namespace {
void require(bool ok, const char* msg) {
  if(!ok)
    throw std::runtime_error(msg);
  }
}

int main() {
  try {
    // 1. Default-constructed AiQueue allocates zero heap storage.
    AiQueue q;
    require(q.size()==0 && q.front()==nullptr, "empty queue has size 0 and null front");
    require(q.capacity()==0, "empty AiQueue must allocate zero heap capacity");

    // 2. PushBack/Pop FIFO + wraparound across multiple growth boundaries (4 -> 8 -> 16 -> 32).
    for(int i=0; i<3; ++i)
      q.pushBack(AiQueue::aiWait(uint64_t(100 + i)), nullptr);
    require(q.size()==3 && q.front()->i0==100, "initial 3 pushes preserve FIFO front");
    require(q.pop().i0==100, "first pop returns 100");
    require(q.pop().i0==101, "second pop returns 101");

    // Push 20 items while head != 0 to force wrapped resizes.
    for(int i=0; i<20; ++i)
      q.pushBack(AiQueue::aiWait(uint64_t(200 + i)), nullptr);
    require(q.size()==21, "wrapped growth preserves exact count");
    require(q.pop().i0==102, "first surviving item after wrapped resize");
    for(int i=0; i<20; ++i)
      require(q.pop().i0==200+i, "wrapped FIFO order preserved");
    require(q.size()==0 && q.front()==nullptr, "drained queue is empty");

    // 3. PushFront wraparound + interleaved PushBack.
    for(int i=1; i<=10; ++i)
      q.pushFront(AiQueue::aiWait(uint64_t(i)));
    q.pushBack(AiQueue::aiWait(999), nullptr);
    require(q.size()==11 && q.front()->i0==10, "pushFront places latest item at front");
    for(int i=10; i>=1; --i)
      require(q.pop().i0==i, "pushFront LIFO order preserved across resize");
    require(q.pop().i0==999, "trailing pushBack item preserved");
    require(q.size()==0, "queue drained cleanly");

    // 4. AI_LookAtNpc coalescing.
    auto* npcA = reinterpret_cast<Npc*>(uintptr_t(0x1000));
    auto* npcB = reinterpret_cast<Npc*>(uintptr_t(0x2000));
    q.pushBack(AiQueue::aiLookAtNpc(npcA), nullptr);
    q.pushBack(AiQueue::aiLookAtNpc(npcB), nullptr);
    require(q.size()==1 && q.front()->target==npcB, "consecutive AI_LookAtNpc coalesce to latest target");
    q.clear();
    require(q.size()==0 && q.front()==nullptr, "clear empties queue");

    // 5. removeActivity(), popPhysicsNoiseState(), queries, and onWldItemRemoved().
    auto* itemPtr = reinterpret_cast<Item*>(uintptr_t(0x3000));
    q.pushBack(AiQueue::aiWait(1), nullptr);
    q.pop(); // advance head non-zero before wrapping
    auto actA = AiQueue::aiWait(10);
    actA.activity = true;
    auto actB = AiQueue::aiStartState(42, 0, nullptr, nullptr, "");
    actB.physicsNoiseState = true;
    auto actC = AiQueue::aiUseItem(77);
    auto actD = AiQueue::aiGotoItem(*itemPtr);
    actD.activity = true;
    auto actE = AiQueue::aiOutput(*npcA, "hello", 55);
    q.pushBack(std::move(actA), nullptr);
    q.pushBack(std::move(actB), nullptr);
    q.pushBack(std::move(actC), nullptr);
    q.pushBack(std::move(actD), nullptr);
    q.pushBack(std::move(actE), nullptr);

    require(q.hasItemUse(), "hasItemUse detects AI_UseItem");
    require(q.hasMovement(), "hasMovement detects AI_GotoItem");
    require(q.aiOutputOrderId()==55, "aiOutputOrderId returns minimum output order");

    q.onWldItemRemoved(*itemPtr);
    const auto poppedNoise = q.popPhysicsNoiseState();
    require(poppedNoise.act==AI_StartState && poppedNoise.func==42 && poppedNoise.physicsNoiseState,
            "popPhysicsNoiseState extracts matching state");
    require(q.popPhysicsNoiseState().act==AI_None, "second popPhysicsNoiseState returns AI_None");
    require(q.size()==4, "size decremented after popPhysicsNoiseState");

    q.removeActivity();
    require(q.size()==2, "removeActivity removes both activity items");
    require(!q.hasMovement(), "movement item removed with activity");
    require(q.pop().act==AI_UseItem, "first surviving item is AI_UseItem");
    const auto out = q.pop();
    require(out.act==AI_Output && out.i0==55 && out.s0=="hello", "second surviving item is AI_Output");
    require(q.size()==0, "all items popped");

    // 6. nativeCombatOnly check.
    auto atk = AiQueue::aiAttack();
    atk.nativeCombatTarget = npcA;
    auto turn = AiQueue::aiTurnToNpc(npcA);
    turn.nativeCombatTarget = npcA;
    q.pushBack(std::move(atk), nullptr);
    q.pushBack(std::move(turn), nullptr);
    require(q.nativeCombatOnly(npcA), "nativeCombatOnly true for matching target");
    require(!q.nativeCombatOnly(npcB), "nativeCombatOnly false for different target");
    require(!q.nativeCombatOnly(nullptr), "nativeCombatOnly false for null target");

    std::printf("AiQueue ring-buffer contracts passed\n");
    return 0;
    }
  catch(const std::exception& e) {
    std::fprintf(stderr, "FAIL: %s\n", e.what());
    return 1;
    }
  }
