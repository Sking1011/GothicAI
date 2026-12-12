# Traces: Decisions and Plan (8 step 4)

 2026-11-01 user decisions, all four based on the recommendation:

1. **Time of footprints - by game time**, every species. Each NPC responds to a trail once, without repeated alarms.
2. **You can drag the body with a rod.** It's evidence: who sees a hero dragging a body, remembers it.
3. **Bodies damage from falling and hitting the wall.** The number is defined by the future general balance system.
4. **Blood is needed, and she's evidence.** NPC she notices.

The rest of the rules below are mine, by code and by experience of other games.

## What's up now

- **Traces.** `World::PhysicsTrace` it is built on the fly from arrows stuck in the world (512 limit, old ones are erased) and mobile furniture: `moved` is more than 50 cm, `tilted` is more 30°, `broken`. There's no lifespan. The wreckage leaves through 30 game minutes of sleep or further 30 m from the hero;  `broken` 's trail is forever.
- **How trails reach the server.** `npc_view` once per second gives up to 6 traces in 15 m with visibility check `sightPoints`. The culprit remains the truth of the engine and does not go to the server. The server remembers the first observation as `Sighting` (`TRACE:<id>:<kind>`), the string "Traces: ..." enters the perception, and `catch_lie` can rely on it. There is no separate event "found a trace"; there is no incentive for the planner.
- **Bodies.** The dead lie in ragdoll forever and is saved in a save. Vanilla `PERC_ASSESSBODY` pulls the script ( `ZS_RansackBody` search), but `npc_event` does not display. The server sees the body as `look.kind = body`; `daylife`  `death_seen` to a friend - prayer, tavern. The murder is known to the server only through a witness; the body found does not give suspicion.
- **Missing item.** Works for the chest only: the difference in content (`ChestDesk.looked`) plus `Sighting` of the same place within ±30 game minutes gives suspicion. Placed items (art#604) know their own ZEN-ID and the starting position, but the loss is not going anywhere.
- **Blood.** Don't draw. Guild fields `blood_disabled`, `blood_texture`, `blood_amount`, `blood_flow`, `blood_emitter`, `blood_max_distance` copied but not used. The decals in the engine are only from ZEN, superimposed on the surface in the random no. Infection on the flesh (`FL`) has no particles.
- **Fall damage.** The vanilla formula `falldown_damage[guild] × (h − falldown_height[guild]) / 100 − PROT_FALL` works only in animated bodies (`MoveAlgo`). Ragdolls and discarded bodies do not receive damage, there is no hit on the wall anywhere.
- **Dragging.** There's no body capture, no control for it.

## Like others

- **Term.** Skyrim removes the bodies along with the reset of the cell (10 game days), the stolen is marked forever. In KCD, theft tag goes out in days or weeks, expensive things go out longer. Decals are always set to limit: Fallout 3 — 10 c Dying Light 2 - about 60 with blood Diablo III holds about 20 physical objects, Bannerlord — 150 bodies.
- **Who cares.**  Gothic `ASSESSBODY` is the active perception of the nearest body in the `senses_range`. Servants in Thief run for help, and blood washed away with a water arrow. In Hitman, found first in shock, then goes to security; the blood in the last NPC parts doesn’t respond to the blood, and players call it empty decoration. In RDR2, a witness either recognized the hero or did not, and the law can investigate without witnesses.
- **Dragging.**  Skyrim physical, holding "action". In Kenshi, the body weighs 30 units of cargo, and the speed drops by 1% for each percent load.  Hitman contains 2 bodies in the container.
- **Fall.**  Skyrim has a safe height of about 9 yards for the hero, NPC has less, water extinguishes the blow. In Dishonored, an enhanced vortex kills against a wall.
- **Pitfalls:**
  - blame for one presence (KCD2, Skyrim) – players put mods to remove it;
  - the old track is raising alarm alarm bells again (Thief);
  - automatic rat eating of bodies counted as murder (Dishonored);
  - blood without NPC reaction is an empty decoration (Hitman);
  - decals and bodies eat the frame, so everywhere the limits;
  - vanished bodies blow up save (Skyrim).

## Rules

**Conclusions - only from evidence.** The body or blood found is the knowledge "that someone was killed or wounded here,"not the hero’s fault. Suspicion follows the same rule as the chest: NPC recalls seeing someone near the place within ±30 game minutes. Another piece of "evidence: I saw the body pulling.". The guards don't know without a witness, and just being around doesn't make it a fault.

**Each type of footprint is noticed once.** This already provides `Sighting` with a track key. For the body, blood, and missing, the "finding a trace" event is added—a stimulus, not just a string in perception.

**Timeline** (game time, all numbers are constants for adjustment):

| Track | Lives | Gone |
|---|---|---|
| Blood outside | 24 in rain, 4 times faster | thinning out |
| Blood in the room | 3 day-day | equally |
| Body | 3 day-after-day | only when the hero is beyond 30 m and sees no place |
| The world's arrow | like | limit 512 |
| Shifted furniture | like | until they're back |
| Missing item | until the owner notices, then 7 days in his memory | the trail in the world is just an empty place |

Quest Item Bodies (`ITM_MISSION`) and Story Bodies Don't Disappear. The missing body goes with the inventory to avoid inflating the save. The body found by a friend remains as it is now: `death_seen`, prayer, tavern.

**Blood is the view behind me, evidence is the common one.** Sources:
- drop-in flesh-infestation;
- the puddle under the lying body, grows the first minutes;
- track of drag after body while wound is fresh (up to 10 game minutes).

The guild decides through vanilla fields: the skeleton and the golem `blood_disabled`, the rest have a texture from the `blood_texture`. Overlaid decals - a new engine mechanism; limit, for example, 256 pieces, the oldest ones go first. Visibility - as in other traces: 15 m, visibility check.

**Dragging.** Holding "action" over a dead or stunned body. The hero takes the nearest hand or foot through the Jolt joint and walks at a speed of about 40% step. Guns, running and jumping are not available; let go release. The body remains physical and clings to corners. Whoever sees the hero dragging the body gets strong evidence – more "was there".

**Body damage.** One measure - equivalent height.
- Fall: altitude from the top point of flight to the support.
- Wall impact: normal v impact rate gives height h = v² / 2g.

Uron counts vanilla guild formula (`falldown_height`, `falldown_damage`, `PROT_FALL`). Get his live downed and discarded bodies, including the hero; dead-faced. The culprit of damage is the source of the last push, so death from a fist of wind against the wall is counted by the thrower and goes into the crime system.

## Order and acceptance

Each step follows its own `[GAME]` flag and is turned on by default after the test bench. New types of tracks change the protocol: number - through reservation in the `docs/protocol.md`.

1. **4a - body damage** (engine, Codex). Stand: falls with 2, 5 and 10 m and blowing the wall with a fist of wind. The damage is the same as the formula in a living falling at the same heights. The culprit is recorded. With the flag off, it's like main.
2. **4B – the body as a trace and the event "found a trace"** (engine, protocol, server; Codex). Life of the body, exclusion of quest bodies, save.  e2e scenario: Guard finds body, and suspicion falls only on the one he saw next to. The second case - the hero was not seen, no suspicion.
3. **4c-blood.** Decals and view - Claude, acceptance by the video in the game through the eyes of the user.  `blood` trace and its visibility — Codex. Price: p95 frame +0,2 ms at decal limit.
4. **4d - dragging** (engine, control; Codex). I'm testing the feeling in the game. Stand: body dragged around the corner, witness recorded evidence, save in the middle of drag loading.
5. **4e The missing item from the** (engine, server; Codex). The owner notices an empty space when he looks at it, and suspects by the rule of the chest.
