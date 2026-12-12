# Recharging bow from quiver - research, options for quiver and pilot's plan

Date: 2026-11-04. Branch `claude/bow-reload`. The engine code hasn't changed.

**Goal.** After the shot, the player must see the real reload:
- the hand goes from ear to quiver, takes the arrow and takes it out;
- he puts an arrow on his bow and puts it on his bowstring;
- he puts it on the shelf, that is, on the fist of the ray hand.

Now G2 arrow just appears in the hand, and the quiver on the models is not: the hand reaches into the void. So first, we have to decide where the quiver hangs. **It's a user's decision**: here are the options and recommendations, there is no choice.

**What's not changing.** Line and accuracy of shot, damage, pace and duration of reloading.

**How to read.** The conclusions I made, not the source, are marked with the "conclusion". Gaps in sources marked "not found". Numbers of G2 animations, slots and armor shot on the basis: `HUMANS.MDH` skeleton, `*-T_BOWRELOAD.MAN` clips, `HUMANS*.MDS` scripts, bodies `ARMOR_*.MDM`. Tool: [`gothic_anim.py`](../../../scripts/content/anim/gothic_anim.py), the game has not been launched. No test bench is needed: the duration of dexterity follows from the code and converge with the journal of the 2 (1,27 with a beginner, 0,83 with a master).

## The bottom line is three

- **Historically** in medieval Europe, the quiver was worn on a belt, usually on the right thigh, or carried an arrow bag. The quiver behind the back - the stamp of the movie. In games, he is chosen for a technical reason: on the back, the hand does not pass through the quiver (Warhorse, KCD).
- **U G2** recharging on the 1 and 2 talent steps already puts an arrow in the arm at the right (thigh event `MUNITION_PLACE`). The 0 step is first extended over the shoulder. The right thigh is free on the skeleton: the sword hangs on the left, everything else is on the back.
- **Recommendation - option A: quiver on the belt on the right thigh**, feathering up and down. Argument: a 94 cm long arrow comes out of such a quiver up and forth, and the very removal leads it to the bow. From the quiver behind her, she is removed only with her arm extended upwards, at the limit of reach. Price: the quiver spreads under the skirts and floors of armor, and you need your own animation reloading.

## 1. How this works in practice

### Where arrows were carried

| Approach | What do the sources say | For a world like Gothic |
|---|---|---|
| **Kick on the belt, right thigh** | In the High Middle Ages, "invariably attached to a belt, not a shoulder strap, and worn on the (usually right) hip". An arrow tipped down from a quiver on the right thigh "can be pulled forward comfortably by their heads" (Jan H. Sachers, [Bow International](https://www.bow-international.com/?p=4827)). Image count: 39 quivers on the thigh versus one controversial on the back, in Bayeux tapestry archer ([blog](https://craparchery.blogspot.com/2016/05/quivers-on-hips-not-on-back.html), not scientific work) | plausibly |
| **A quiver behind his back** | "Absolutely no historical evidence for its use in Europe during the Middle Ages", "Not a single back quiver in sight" (Sachers, ibid.). Cons: arrows rattle, fall out, cling to branches, pull blindly over the shoulder - "long and cumbersome motion"(ibid.) | film-stamp |
| **Arrowbag (English archer XV–XVI ct.)** | On "the Mary" Rose (1545) bundles of arrows lie in leather dividers: 17 discs, each with exactly 24 holes with a diameter ½″. With a leather case it's a bag, "worn on the archer's belt". On the ship near 10 136 arrows ([Mary Rose Trust](https://maryrose.org/artefacts/arrow-bundle/), [Bow International](https://www.bow-international.com/?p=4827)) | it is a very difficult word to read as "squinting." |
| **Arrows behind the belt, in the ground at the feet** | A bunch of two dozen were worn under the belt. In the images of the era, arrows are plugged by the belt or stuck in the ground, the bag lies at the feet. In combat, the archer had 60–72 arrows ([Tastes of History](https://www.tastesofhistory.co.uk/post/dispelling-some-myths-archers-shooting-twelve-arrows-a-minute), [Cunnan](https://cunnan.lochac.sca.org/index.php/Arrow_bag)) | standing; for the onion-walker, no |
| **Arrows in the ray or pulling hand** | Kassai holds the spare arrows in his hand with the bow ([Hungarikum](https://hungarikum.hu/en/node/7175)). Lars Andersen - in a pulling hand; his historical claims are disputed ([Wikipedia](https://en.wikipedia.org/wiki/Lars_Andersen_(archer))) | accepting high-speed shooting, not storing |

Early tubes on the shoulder belt are on the tapestry from Bayeux (ok. 1070) and in the Utrecht psaltery (Sachers).  Mike Loades, Tod's Workshop, Clay Hayes and Armin Hirmer on this subject **foundless**. The Luttrell Psalter was not directly checked.

### Reloading stages, brush path, look

- **Duration of stages in ms not found.** Callaway etc. (2017, J. Sports Sci. 35(12)) divide the cycle of the shot of the Olympic bow into phases. Preparation there is counted from touching the arrow in the quiver to fingers on the bowstring ([eprints](https://eprints.bournemouth.ac.uk/24308/7/Callaway_Archery_ArchiveCopy.pdf)). Numbers on traditional onions in the plain text were not found. Square-by-size parsings on 25 or 30 k / s, too **foundless**.
- **Looking.** Coaches advise to put an arrow on the touch, keep eyes on the target: a look down slows down and knocks down. The method is as follows: the arrow slides down the arm under its weight until the fingers reach the plumage, lies on the handle, then the fingers take the tail ([Art of Manliness](https://www.artofmanliness.com/skills/outdoors/shoot-bow-arrow/)). Leading feather - to himself, tail - under the point on the bowstring ([Archer's Library](https://archerslibrary.blogspot.com/p/barebow-techniques.html)).
- **Conclusion of stages** (no measurements, the layout is)mine: hand to the quiver → grip on the tail under the plumage → take out along the axis of the quiver until the tip comes out → arrow lies on the fist of the ray hand → the hand slides back on the arrow and puts a tail on the bowstring → fingers take the bowstring → the beginning of tension. The beginner looks at the quiver and the tail. An experienced archer keeps his head and eyes on the target.

### Tempo

- **"10–12 flash".**  Strickland and Hardy (*The Great Warbow*, c. 31) — "about ten a minute and more".  Simon Stanley master with the heaviest bows "does not like to try for more than six a minute".  12 is the average of two TV documentaries (10 and 14), no historical source. Steady 5–6 arrows per minute to 10 minutes ([Tastes of History](https://www.tastesofhistory.co.uk/post/dispelling-some-myths-archers-shooting-twelve-arrows-a-minute)).
- **Aim and fast.**  Guinness — 10 arrows for 39,53 c Casey Wilhelm, 2023: Near 4 per shot ([Guinness](https://www.guinnessworldrecords.com/world-records/fastest-time-to-shoot-10-arrows)). On the moving target heavy arrow - about 7 s per cycle (Soar, etc. 2010 in the retelling of Tastes of History).
- **The trick.** Andersen – 10 arrows per 4,9 s, around 0,5 s per cycle, but arrows are already in hand.
- **How fast is different** (conclusion according to these)sources: arrow in advance in the hand or quiver at hand. The path of the "hand – quiver – string" is shorter or disappears, the imposition and the beginning of tension merge into one movement. The look doesn't go away.
- **For us** () G2 recharge lasts 0,58–1,29 s (3 section), the full cycle of 2–4 hero with. It is a fast, "playing" pace, close to the upper limit of the real world. We do not change the pace, so the animation should look like a fast and agile archer, not like an athlete at the target.

### Back vs. hip

- **Measured comparison of path and time is not found.**
- Roleplayer Experience ([forum LARP](https://forums.profounddecisions.co.uk/t/hip-quiver-vs-back-quiver-which-do-you-find-works-better/3516)): Get an arrow out of your hip faster and apply it. A quiver on the hip gets tangled in skirts and flips over on the run. From the back you can bend behind the arrow without losing the rest.
- **Conclusion on geometry G2** (number 3).  G2 arrow with length 94 cm. Above the mouth can be seen 25–30 cm arrows, inside the quiver 64–69 cm. The mouth of the quiver behind the right shoulder - on 160–165 cm (version B), the hand takes the arrow to 3–5 cm above, on 163–170 cm. To the tip came out, the brush goes up still at 64–69 cm, to 227–239 cm. A person height 180 cm reaches up to about 230–240 cm. The conclusion with these numbers is softer than the previous "you can’t take it out": you can take it out, but only with your hand stretched up to the limit, and in the upper part of the range – it is no longer possible. So the quiver arrow on the back is pulled obtusely, over the shoulder forward, with a swirling shoulder. From the quiver on the thigh, the arrow goes up and forward: from the mouth on 105 cm, the brush comes to 166–175 cm, that is, to the height of the bow shelf in the sight. Remove the arrow and hold it to the bow - one movement.

## 2. How other games decide

| Game | What we know for sure | Source |
|---|---|---|
| **Kingdom Come: Deliverance 1** | A quiver on the back. Post on the official forum (2014, account Hellboy; the other party is addressing him "Mr. Vávra", the account itself does not confirm)this "the main reason for back quivers is technical, not historical", "The quiver is big and the characters hands would be going through it". The same troubles when riding, falling, sitting. Players ask for mod "on the hip" with editing animations; is it there, not confirmed | [forum KCD #114](https://forum.kingdomcomerpg.com/t/the-myth-of-arrow-quivers-on-the-back/16224/114) |
| **Kingdom Come: Deliverance 2** | **foundless** | — |
| **Skyrim** | The quiver on the back, the arrows in it are visible less as you shoot: the Iron Arrow Quiver mod retains vanilla decrease. According to the modder, you can see 6 arrows, they are tied to the nodes of the mesh: you lose the nodes - the arrows are invisible.  Belt-Fastened Quivers mod transfers quiver to belt by replacement skeleton and **copy-model** pull-and-shot; "The famous misfortune ofQuivers and bows may clip with cloaks and armor". Other fashions push the quiver away from the back against the cloaks. Author of skeleton replacement: remove all clipping of quivers with cloaks "100% impossible" | [Iron Arrow Quiver](https://www.nexusmods.com/skyrimspecialedition/mods/82477), [forum Nexus](https://forums.nexusmods.com/topic/1351629-edited-quiverarrow-meshes-now-invisible-arrows-ingame/), [Belt-Fastened Quivers](https://file-metadata.nexusmods.com/file/nexus-readmes/110/35717/Belt-Fastened%20Quivers_readme.txt), [fashion 52896](https://www.nexusmods.com/skyrim/mods/52896), [fashion 1182](https://nexusmods.com/skyrimspecialedition/mods/1182) |
| **Red Dead Redemption 2** | There's no visible quiver in the game. The mod returns the cut quiver from pre-release shots, where the stock of arrows is shown "in real time". The reason for the fashion is "Arthur pulls arrows out the air" | [allmods](https://allmods.net/red-dead-redemption-2/player/restored-cut-content-quiver-1-1/) |
| **The Last of Us Part II** |  GameSpot article on third-person bow: the bottom line is the "combination of the two" approaches. No details, page gives 403 | [GameSpot](https://gamespot.com/articles/how-the-last-of-us-part-2-solved-the-tricky-problem-of-third-person-bows-and-arrows/1100-6516109/) |
| **Horizon Zero Dawn** | Animations by Eloy - capture movement with manual key fine-tuning. On the quiver **foundless** | [Animation Mentor](https://www.animationmentor.com/?p=5065) |
| **Ghost of Tsushima** | Tadayeri armor accelerates tension and reloading on 15–30 %. Place of quiver and animation device **foundless**. The real Japanese quiver Ebira was worn on the back or on the saddle | [Gamer Guides](https://gamerguides.com/ghost-of-tsushima/guide/equipment/armor/tadayori-s-armor), [Wikipedia](https://en.wikipedia.org/wiki/Yebira) |
| **Mount & Blade II** | Each animation is in two versions, under the left and right pillars. On the quiver **foundless** | [GameBanshee](https://gamebanshee.com/k4x8w) |
| **Chivalry 2** | The archer has 20 arrows. Animation and place of quiver — **foundless** | [Wccftech](https://wccftech.com/chivalry-2-class-guide-how-to-be-an-ace-archer/) |
| **Mordhau, Hunt: Showdown, Tomb Raider, AC Odyssey and Valhalla** | **foundless** | — |

 GDC Reports and ArtStation Reviews on Recharging onions **foundless**.

**Traps and our answer:**

| Trap | Wherever you see | Our answer |
|---|---|---|
| Hand through quiver | the reason Warhorse hangs it on his back | quiver on the thigh estuary; handrail, "forearm and arrow outside the quiver" |
| A quiver through a cloak and armor | Skyrim, "100% impossible" | hip-zone; the quiver is moved under the armor by measuring its mesh (section 3) |
| The arrow from the air | RDR2 | the arrow appears in the frame of the grip at the mouth of the quiver, and from the quiver one arrow in the same frame decreases |
| The quiver moved, the animations are old | Belt-Fastened Quivers | reloading to all three levels of talent with a quiver |
| The quiver turns over on the run, gets tangled in skirts | role-playing | quiver hard on the pelvis, lean backwards; I'll be running, walking and squatting |
| Rassynchrone with tension | — | end of the clip - sight pose with a tail on the bow; the tension still starts `Archer` after the `Nocked` |

## 3. What our engine can do is code

### What Plays From Shot to Next Tension

1. **Shot.** `Archer::tick`  `Npc::releaseArrow` reads the arrow line, `setAnim(Attack)` → `S_BOWSHOOT`, one pose per 40 ms. Arrow is out of hand: `MdlVisual::dropAmmo` (`npc.cpp:10689`). `Archer::onShot` stage `Reloading`.
2. **Recharging.** `AnimationSolver`  `BS_HIT` gives `T_BOWRELOAD` (`animationsolver.cpp:165`, chain `S_BOWAIM → S_BOWSHOOT + T_BOWRELOAD → S_BOWAIM`). It runs the same hero and NPC `Npc::aimBow` → `setAnim(AimBow)`.
3. **Arrow in hand** appears at the event of the video `MUNITION_PLACE` in the slot `ZS_RIGHTHAND` (`npc.cpp:6754` → `Inventory::putAmmunition`). Same shot sounds like it `BowReload`.
4. **Morphs strings** — `S_RELAX` in the first frame (in manual mode instead of `S_LOOSE`) and `S_READY` at the end of the frame.
5. **The End.** Clip's over, `next` = `S_BOWAIM`. `Archer`: `Reloading → Nocked`, when the bow is again "ready" and the recharge is over, but not later than 3 s (`archer.cpp:124`). Next, the tension on the coatings of the hero or on `ArcherAi`  NPC. NPC wait `Resteady = 150 мс` (`archerai.cpp:30`).

**Clips G2** (`HUMANS*.MDS`, 25 s/):

| Talent step | clip | Footage | Length | `MUNITION_PLACE` | `S_READY` |
|---|---|---|---|---|---|
| 0 | `Hum_BowAim.asc` 13–41 | 29 | 1160 ms | frame 5 — 17 % | frame 27 — 93 % |
| 1 (`HUMANS_BOWT1`) | `Hum_BowAimT1.asc` 13–39 | 27 | 1080 ms | frame 9 — 33 % | frame 25 — 93 % |
| 2 (`HUMANS_BOWT2`) | `Hum_BowAimT2.asc` 13–35 | 23 | 920 ms | frame 7 — 30 % | frame 21 — 91 % |

(Previous articleName 21 % for everyone: it was one step in the test environment.)

**Right brush path in clips G2** (`ZS_RIGHTHAND`, height above the floor in the binding position, distance to the nodes):
- ** 0 steps and 1.** The brush goes up over the shoulder: on the frame 4 (160 ms) it is at a height of **198–205 cm**, above the head. Then goes down to the hip: frames 8–10, height **64–66 cm**, 31–34 cm from `BIP01 R THIGH`. There the arrow is applied with the bow lowered: the left hand descends from 145 to 94 cm. Then the onions rise.
- **Step 2.** Over the head does not stretch: maximum 137 cm, then the thigh on 56 cm.
- **Where the arrow hits the arm.** At the 0 stage, the event occurs immediately after the peak above the shoulder (5 frame, brush on 185 cm, goes down). At the steps 1 and 2 — **right-thigh** (frame 9: 64 cm;  7: 56 cm, 43 cm from the hip). Conclusion: G2 itself did not decide where the quiver. There is a gesture to the shoulder, but the arrow on two steps of three, the hand "finds" at the right thigh.

**What is Manual Mode Doing Now** (`BowDraw`, `bowdraw.h:19–31`, `bowdraw.cpp:257–264`, `506–567`). The upper body holds the sight position (`hold`), the bow does not fall. The brush procedurally goes from the ear "around the head" to the point where the clip holds the brush on the lobe `GrabAt = 0,12`. It's over the shoulder, the dot takes off `Pose::animRelative`, `pose.cpp:1593`. Then the brush goes to the bowel to the share `NockAt = 0,75`. No faster than `MinReach = 0,25 с`: the share of the grip is equal to `clamp(0,25 с / длина, 0,12, 0,4)`.

### The length of the game is the same for the hero and NPC

- **Speed multiplier.** `Archery::stats`: `reload = lerp(0,85, 1,6, ловкость/150)` edge-bound (`archery.cpp:31–32`, `210`). `Npc::tickManualAim` puts it through `setAnimSpeed` on `T_BOWRELOAD` (`npc.cpp:10748`).
- **Hero and NPC go the same way.** `PlayerControl`  `ArcherAi` is also known as `Archery::stats(npc, лук)` and `Npc::tickManualAim`. So the pace is considered the same. The talent step selects the clip (overlays `BOWT1` and `BOWT2`) also in both.
- **NPC cube-wise** (`npcManualAim=0`) play clip ×1.

| Archer | ×speed | Recharging | Grab the snatch `BowDraw` | Arrow in hand for the event | The strings (`NockAt`) |
|---|---|---|---|---|---|
|  0 step, agility 10 | 0,90 | 1289 ms | 250 ms | **222 ms** | 967 ms |
|  0 step, agility 50 | 1,10 | 1055 ms | 250 ms | **182 ms** | 791 ms |
|  1 step, agility 60 | 1,15 | 939 ms | 250 ms | 313 ms | 704 ms |
|  1 step, agility 100 | 1,35 | 800 ms | 250 ms | 267 ms | 600 ms |
|  2 step, agility 100 | 1,35 | 681 ms | 250 ms | **207 ms** | 511 ms |
|  2 step, agility 150 | 1,60 | 575 ms | 230 ms | **175 ms** | 431 ms |

**Found defect** (code output, not test bench:)on the steps 0 and 2, the arrow appears in the hand on **28–68 before**, than the hand reached the grip point (in the table above). Worst case - the 0 step, the agility of 50: arrow on 182 ms, grip on 250 ms, the difference 68 ms. That is the "shot from the air" today. Your animation should put `MUNITION_PLACE` in the frame of the grab.

**Budgeting your animation** — same 575–1289 ms. The tightest case - 575 ms at a clever master.

### Skeletal slots G2

 `ZS_*` nodes in `HUMANS.MDH`. Positions - in the binding position, from the axis of the body; growth of about 180 cm, face on +Z, right side +X:

| Slot | Parent | Location | Who's there |
|---|---|---|---|
| `ZS_SWORD` | `BIP01 SPINE` | left-thigh: x −17,5, y 106, z −3 | sheath-hander |
| `ZS_BOW` | `BIP01 SPINE2` | back in the middle: y 125, z −20, axis up and right on 20° | scavenged |
| `ZS_LONGSWORD` | `BIP01 SPINE2` | back-shoulder: x +18, y 158, z −14 | double-handed |
| `ZS_CROSSBOW` | `BIP01 SPINE2` | back-up: x +14,5, y 166, z −18 | crossbow |
| `ZS_SHIELD` | `BIP01 SPINE2` | back: x −8,7, y 132, z −17 | shield |
| `ZS_LEFTHAND`, `ZS_RIGHTHAND`, `ZS_LEFTARM`, `ZS_HELMET` | hands, forearm, head | — | bow in battle, arrow, shield in battle, helmet |

- **Busy with a sword archer.** Left thigh is a sword; the back in the middle is a bow when it is removed. In battle, bow in `ZS_LEFTHAND` (`mdlvisual.cpp:850–862`).
- **Freely.** **Right thigh** lumbar on the right. No `ZS_QUIVER` node.
- **Two-handed and onion on his back**  G2 already has a cross-haired cross. The quiver behind his right shoulder would lie directly on the two-hander and crossbow.
- **How to attach.** The quiver on the hip can be hung on `BIP01 PELVIS`, the displacement of the baked in the mesh. The pelvis does not swing with the leg, unlike `BIP01 R THIGH`.

### Armor and clothing: where the quiver will pass through them

Imbush surface in binding position, hands thrown. The further away from the body, the worse:

| Mesh | Back at the shoulder blades, z | Behind his right shoulder, z | Right thigh outside, x | The skirt at the right thigh is out, x | Behind the right thigh, z | The floors at the back of the knee, z |
|---|---|---|---|---|---|---|
| naked | −14,4 | −13,4 | 19,0 | 17,7 | −9,0 | −5,5 |
| `ARMOR_LEATHER_L` | −15,1 | −12,7 | 21,6 | 18,7 | −12,0 | −9,0 |
| `ARMOR_RANGER_ADDON` | −17,8 | −15,4 | 21,3 | 22,1 | −11,6 | −15,7 |
| `ARMOR_BDT_H`, `_M` (bandit) | −20,7 | −18,9 | **32,0** | **29,1** | −11,6/−14,1 | −14,5 |
| `ARMOR_RAVEN_ADDON` | −21,1 | −21,1 | **25,7** | **26,5** | −12,1 | −19,6 |
| `ARMOR_MIL_M` (militia) | −23,9 | −21,3 | 24,2 | **26,8** | −12,2 | −21,2 |
| `ARMOR_PAL_H` (paladin) | −21,1 | **−25,5** | 24,2 | 25,3 | −12,2 | −18,2 |
| `ARMOR_SLD_H` (hired-man) | −24,7 | −23,0 | 20,5 | 20,4 | −12,1 | −8,3 |
| `ARMOR_SLD_L` | −21,1 | −20,3 | 23,9 | 24,5 | **−16,1** | −20,3 |
| `ARMOR_DJG_H`, `_M` (dragon-hunter) | **−27,6** | −21,4 | 22,8 | 23,9 | −13,6 | −20,0 |
| `ARMOR_KDF_H`, `_L` (fire-bearer, robe) | −24,2/**−27,3** | **−24,2** | 22,7 | 23,1 | −9,9 | **−22,8**, calf −27,2 |
| `ARMOR_KDW_H` (water-bearer, robe) | −23,2 | −14,9 | 22,0 | 23,3 | −11,3 | −18,1 |
| `ARMOR_NOV_L` (novice, cassock) | −22,1 | −22,1 | 21,1 | 23,1 | −11,2 | **−23,4** |
| `ARMOR_DEMENTOR` | **−26,9** | −7,5 | 21,3 | 22,9 | −14,7 | −18,0 |
| `ARMOR_PIR_H_ADDON` | −17,7 | −13,2 | 22,7 | 25,8 | −14,3 | −15,5 |

- **The most uncomfortable for the quiver behind the back:** `DJG_H/M` (back on 13 cm further naked), `KDF_L` (hood, 13 cm) `DEMENTOR`, `PAL_H` (shoulder behind right shoulder, 12 cm), `SLD_H`, `MIL_M`. The bow on the back of G2 hangs on `z −20` and is already in these armors today.
- **The most uncomfortable for quivering on the right thigh:**
  - `BDT_H/M`: something hangs on the right thigh to `x 32`, at 13 cm from the body;
  - `RAVEN`, `MIL_M`, `PIR_H`, `DIEGO` (26,2): thigh floors to 26–27 cm;
  -  `KDF`, `NOV_L`, `KDW` and `SLD_L` mantles: long floors at the rear, up to −23 cm at the knee.
- **There are no cloaks as separate interferences in G2 **, floors - part of the armor and will be folded on the bones of the body. A quiver, spread under a specific armor, in a binding position with it will not meet. In the run and squat, floors on the hip and the leg itself can meet: this is the acceptance railing. Whether the engine pumps the floor with the wind (`MeshObjects::Mesh::setWind`), for armor not checked.

### How to show a quiver with the number of arrows

- **There is a ready way for the subject in the slot:** `MdlVisual::setSlotItem(mesh, bone)` he hangs any meds on any node of the skeleton; `Inventory::updateView` outweighs such items (`mdlSlots`) when updated. As the quiver survives the save, the pilot decides: it is easiest not to store it, but to remove it from the bow and arrows when loading. The arrow in the hand goes in a separate way `putAmmunition`/`setAmmoItem`.
- **Gaps** (no code of its own):
  - **Who decides that the quiver is visible.** You need a rule: in the weapon slot a bow (not a crossbow) and in the inventory there are its arrows (`munition`). Check for equipment, `delItem` and `addItem`, otherwise - remove.
  - **Number of arrows.** Medge has no "hide part": there is `setVisible` on all the mesh and morphs `setMMShape`. The easiest way is to 4–5 options for the step-by-step mix: 1, 2–4, 5–9, 10–19, 20+. The option changes when the number passes the step, and in the frame of the grasp, if the step has changed. Skyrim it does the same (6 visible arrows decrease).
  - **Push under the armour.** Shifting the quiver outward is taken from the measurement of the armor mesh in the quiver band (as in the table above) when loading. No hand tables on 40 armor are required.
  - **Declining in frame of grip.** The arrow is now decommissioned from the inventory at the time of the shot (`invent.delItem`). The quiver shows the number by which `MUNITION_PLACE` has already taken the next one.

### How your animation will get in the chain

- **Wherefore.** Post-release posture `S_BOWSHOOT` and point: hand at ear, at `1,5 + 1·k` cm from cheek and `3 + 6·k` cm back along neck. `BowDraw` quenches this displacement along the way to the quiver (`releaseOffset·(1 − toQuiver²)`, `bowdraw.cpp:557`).
- **Where.** First frame `S_BOWAIM`: sight position. `BowDraw` brush-brush bowstring `draw = 0`.
- **Who's launching.** `AnimationSolver`  `BS_HIT`, the same for the hero and NPC, manual mode and cube.
- **How to replace.** His `T_BOWRELOAD` recordings for three overlays with the same length in frames. The Way to Download Your Animations — #691, `content_pack.py`. Then `setAnimSpeed` in agility works without editing, duration and pace do not change.
- **What you have to change in `BowDraw`.** Today, `reload()` covers the hand procedurally, and `hold` holds the entire tree from `BIP01 SPINE` in the sight position. It'll wipe your hand from the clip. With his own clip:
  - `hold` holds the spine and ray hand;
  - pulling hand walks through the clip;
  - the procedural path to `grabHand` is turned off;
  - only the tailing to the string on IK in the last segment remains, as `toString`.

  This is the main engine edit in the pilot.
- **A sample of his clip of his hand over the rack** — [`layer_use.py`](../../../scripts/content/anim/layer_use.py): drinking with the left hand, 21 layer, brush keys in the chest axes (`BIP01 SPINE2`), IK keys, slerp between them, gap checks and speed. Reloading is the same task for the right hand and head. Kimodo you need less here than in the punches: the whole body holds the sight posture. It can be taken as the basis of the hand path, but the key poses and IK on `layer_use` will give an accurate hit of the brush in the mouth and bowstring.

### The test benchs and measurements that already exist

| What | Location | Good for a pilot |
|---|---|---|
| `bow-draw.bench` | [scene](../../../scripts/bench/bow-draw.bench) | beginner and master, `tempo07` and `tempo15` (`animspeed T_BOWRELOAD`), `reload_side` and `reload_back` with still cameras, view of the player. Log: `anim event` and `anim morph` with a share of recharging |
| `bow-release.bench` | [scene](../../../scripts/bench/bow-release.bench) | `slowmo 8`, `animinfo` duration, period after release |
| `aim.bench`, `manual-aim.bench` | `scripts/bench/` | line and accuracy before and after (comparison of 44 shots, as in the issue log) |
| column | `testbench.cpp:2625` | `bd_hold`, `bd_nock` (0.1 —  1.2 to the bowstring,) `rh_x/y/z` (hand of the body), `hd_hand`, `hd_fore`, `hd_arrow` (hand, forearm, arrow in the head), `bd_nockgap`, `bd_overgrip`, `bd_atmiddle`, `bd_bowmiss` |

**Measurement gaps:**
- no capsule of the body and quiver: `hd_*` only measure the head;
- no arrow gap to the wall of the quiver when removed;
- no frame where the arrow appeared in the hand relative to the frame of the grip there (is a log of events, there is no comparison);
- no breakthrough at the joints: it must be counted from `rh_*` by personnel;
- no check of quiver against armour and leg. It can be done offline in Python over `ARMOR_*.MDM` and running and walking clips like `probe_eval.py` without playing.

## Options for quiver

Size from G2 arrow: `ITRW_ARROW` mesh with **94 cm** length, plumage 20 cm at the tail, tip 16 cm. Above the mouth can be seen 25–30 cm arrows: only plumage and tail. The quiver for such an arrow is 65–70 cm, the mouth of 9–10 cm.

### And. On the belt, right hip - I recommend

- **Where it hangs.** Estuary at belt height, about 105 cm, side-back of right thigh: `x ≈ +22…+26` from axis (armour plus 2 cm and radius), `z ≈ −4`. Bottom back and down: the quiver axis is deflected from the vertical at 20–25° back and at 5–10° outwards bottom at a height of 39–46 cm (105 cm minus 65–70 cm × cos 20–25°), behind the hip. The plumage sticks up and a little forward. Kicking hard on `BIP01 PELVIS`.
- **The Way of Hand and Time.**
  - **To the quiver:** from the ear down and back to the mouth - about 60–70 cm (output by the poses G2, measure in the pilot). At 1289 ms, this is the proportion of 0,28, 360 ms, the average speed of 1,8 m / s. At 575 ms – 160 ms, 4 m/s, peak around 6 m/s. Quickly, but within a sharp swing of the arm.
  - **Get out:** the tip comes out after 64–69 cm stroke along the axis of the quiver up and forward; the hand, which took the arrow on 3–5 cm above the mouth, comes to 67–74 cm above the mouth, at a height of 166–175 cm. The end of the way - over the fist of the ray hand, at the height of the shelf. Removing and traying to the bow - one movement.
  - **Head:** the beginner looks down at the quiver, the master - no.
- **Slots and armor.**
  - Slots: right thigh is free, with a sword on the left thigh of the quiver is symmetrical, with a two-handed and bow on the back does not occur.
  - Armor: expand under `BDT_H/M` to 13 cm `RAVEN`, `MIL_M`, `PIR_H` — 7–9 cm. Long mantle floors `KDF`, `NOV_L`, `SLD_L` at the back: the bottom of the quiver is removed from them by an outward tilt. The robes of magicians with bows are rare, but the hero can wear them.
  - Risk: hip in running and squat - measure.
- **When the onions are removed.** Onion on the back, quiver on the right thigh, sword on the left: the silhouette of a hunter.
- **The spirit of Gothic.** Simple leather quiver on the belt - like the hunters and bandits of Khorinis: rude, practical, without cinematic brilliance. The G2 gesture is already half as follows: two of the three steps find an arrow at the right thigh. Conclusion: This is closer to G2 than the back.
- **Cost.**
  - Model of quiver with 4–5 variants by number of arrows.
  - The rule is "Seen if the bow and arrows are present.".
  - Displacement under armor by measurement of the mesh.
  - Three of my clips `T_BOWRELOAD`.
  -  `BowDraw` editing: hand from the clip, holding only the spine and ray hand.

### B. Behind you over your right shoulder

- **Where it hangs.** Mouth behind right shoulder: `x ≈ +12`, height 160–165, `z ≈ −22…−30` on armor. Bottom to left thigh, I guess.
- **The Way of Hand and Time.**
  - **To the quiver:** from ear to mouth - 20–30 cm, shortest path.
  - **Get out:** the hand takes the arrow at 163–170 cm and goes up at 64–69 cm, to 227–239 cm, that is, to the limit of reach (230–240 cm). Realistically, over your shoulder forward, with your shoulder in extreme position. After that, the arrow should be lowered to the bow shelf in 70–85 cm.
  - **Totally** it is not shorter than variant A, and the movement is more unnatural.
  - **Head** it leaves the hand: the elbow goes to the ear.
- **Slots and armor.**
  - Slots: directly on `ZS_LONGSWORD` (two-handed over right shoulder) and `ZS_CROSSBOW`, next to retracted onions `ZS_BOW`.
  - Armor – worst of all: `DJG_H/M`, `KDF`, `DEMENTOR`, `PAL_H` (shoulder behind right shoulder) – 12–13 cm above the bare back. The hoods of the mantle pierce the mouth.
- **When the onions are removed.** Onion and quiver on the back together, with a two-handed - three objects cross-cross.
- **The spirit of Gothic.** Movie stamp, historically unconfirmed.
- **Cost.**
  - Lowest in engine: `BowDraw` already leads the hand "around the head" to the point above the shoulder (`grabHand` on the head `GrabAt`). You can leave the procedural path, hang the bag on `BIP01 SPINE2` and correct the arrow frame.
  - Your animation is needed only for the sake of taking out - without it, the arrow will again appear in the hand at the shoulder.

### V. Arrows behind the belt or bag in front on the right

- **Location.** A bunch of 6–12 arrows, plugged behind the belt from the front to the right, pointing down. Or arrow bag with a divider, like on "Mary Rose".
- **The Way of Hand and Time.**
  - **To the arrows:** from ear down and forward, 50–60 cm.
  - **Get out:** upward 65–70 cm.
  - Almost like in variant A, on 5–10 cm shorter.
- **Slots and armor.**
  - Slots free.
  - Armor: ligament lies on the stomach and thigh, where the armor has buckles, plates and floors. The same as option A, plus the breastplates `PAL`, `DJG`.
  - Arrows sticking forward towards the run.
- **When the onions are removed.** A bundle of arrows on the stomach: read as "arrows"rather than "quivers".
- **The spirit of Gothic.** Historically for the XV–XVI centuries, for a lone hunter, strange. Bag - equipment of the formation.
- **Cost.** Like Option A, the model is simpler. The worst is the number of arrows.

**Recommendation - option A, quiver on the belt on the right thigh.**
- It is confirmed by the history of medieval Europe.
- The slot is free and does not argue with a sword, or with a two-handed bow, or with a retracted bow.
- The arrow comes out of the quiver directly to the bow, without lifting the arm to the limit of reach.
- G2 he finds an arrow at the hip on two of the three steps.
- Clipping with armor is solved by spreading the metering of the mesh. Risk of running is checked before offline play.

Option B is cheaper on the engine, but drags into the game the stamp, the worst clipping and unnatural take-out.

## Animation pilot (for option A)

### Key poses

Keys are given in the same way as in `layer_use.py`: brush in the chest axes (`BIP01 SPINE2`) relative to the points of the body, IK on the two bones, slerp between the keys. The proportion of `p` - from the beginning of recharging (0.1). Time is given for extreme cases: 1289 ms (0 step, 10 agility) and 575 ms (2 step, agility 150). Numbers are a plan, they are specified by the first run.

| Key key | `p` | 1289 / 575 ms | Brush | Forearm, fingers, arrow | Head and eye |
|---|---|---|---|---|---|
| **K0** | 0 | 0 / 0 | point after release: behind the ear, `3 + 6·k` cm back along the neck, `1,5 + k` outward from the cheek | fingers open, elbow on arrow line | target |
| **K1** | 0,10 | 129 / 58 | shoulder: brush on 8–10 cm outside of head and shoulder, goes down and back | elbow lowers behind the back on 15–20°, hand palm to body | target |
| **K2 - grip** | 0,28 | 361 / 161 | above the mouth of the quiver: fingertips on 3–5 cm above it, hand behind the plane of the body on 8–12 cm | a large and indexing take an arrow under the plumage, by the tail; elbow bent 90–100° |  0 step: down 15–20° to quiver at 150 ms; step 1: 5–10°; step 2: 0° |
| **K3 - Got it** | 0,34 | 438 / 196 | on 5 cm above K2 quiver-axis | fist closed. **`MUNITION_PLACE` here**, quiver one-arrow. Sound `BowReload` | return to the target `p = 0,45` |
| **K4 - took it out** | 0,58 | 748 / 334 | at 67–74 cm above the mouth along the quiver axis (64–69 cm walk from the grip), up and forward, at a height of 166–175 cm | the arrow runs strictly along the axis of the quiver (±1,5 cm) until the tip is out; then he gets to the line | target |
| **K5 - on the shelf** | 0,72 | 928 / 414 | behind the grip of the onion on 25–30 cm, at the height of the shelf | arrow on the fist of the ray hand (`bd_overgrip` 7–9 cm), to the line of sight no more 10° | target |
| **K6 - on the string** | 0,84 | 1083 / 483 | slides back on the arrow on 25–30 cm to the bowstring | tail-tail in the middle of the string (`bd_nockgap ≤ 1 см`), leading the feather to the archer | target |
| **K7 - I got a string** | 1,0 | 1289 / 575 | pose `S_BOWAIM` with `draw = 0` | three fingers on the bowstring, index over the tail. `S_READY` on `p ≈ 0,93`, like G2 | target |

### How duration shrinks and stretches

- **Length of clips.** Three clips - on the levels of talent - **the same length as the G2**: 29, 27 and 23 frame. The agility multiplier ×0,85…×1,6 operates via `setAnimSpeed` as it does now. The pace and duration do not change.
- **The difference in steps is in the way, not just in speed.**
  -  0 step: look to the quiver, the path is wider: brush lower at 3–5 cm and further from the body.
  -  2 step: shorter in 5–8 cm, no look. Percentage of overlay (K5-K7) She has more 0,66–1,0 instead 0,72–1,0.

  Therefore, the fastest archer on fine motor skills remains at least 100 ms, and not 69.
- **Refuse `MinReach` and `GrabAt` for your video.** The grip sets the clip.

### Transition from point after release and into tension

- **Input.** K0 the average point after the release of `k = 0,5`. The deviation from it by `k` `BowDraw` extinguishes along the way to the quiver, as it is now (`releaseOffset·(1 − toQuiver²)`). The `toQuiver` share for this is taken from the clip: `p / 0,28`.
- **Output.** The last frame coincides with the first frame `S_BOWAIM`. The scaling of the scalp makes `BowDraw` by IK k-segment6-K7. Tension starts as it is now: `Archer` moves to `Nocked` when bow "'ready'".

### What does the ray hand do

- **Keeps the bow on the line** all the way: `hold` of the spine and left arm.
- **Na Na Na K4-K6** allowed bow tilt with upper shoulder outwards to 8° and lowering to 3–5 cm - the arrow "lies" on the fist.  `p = 0,9` is back.
- **The line of fire doesn't touch it**: line reads in the release frame. The scoring after the imposition remains from `Archer` (`NockDisturb`).

### What's not changing

- Line and accuracy of shot.
- Damage and arrow speed.
- The pace of dexterity and duration of clips.
- Crossbow (`T_CBOWRELOAD`) and autosight.
- Morphs `S_LOOSE` and `S_DRAWN` strings, issue and wiring.

## Acceptance

View is taken by the user on the clip. Numbers are just railings.

**Clips** (the pilot will put the `bow-reload.bench` script in the `scripts/bench/` window, on the Ryzen):
- front-right and side, still camera, `slowmo 4`, 3 recharge;
- slow arrow (0 step, dexterity 10, 1289 ms) and fast (2 step, agility 150, 575 ms);
- hero and NPC Archer: Manual Hunter or Bandit, plus NPC on a Cube;
- armor: `ITAR_BDT_H` (thigh protrusion), `ITAR_MIL_M` (thigh floors), `ITAR_KDF_H` (mantle);
- for each armour: standing, `S_BOWRUN` and `S_RUNL` running, squatting with bow, bow removed and walking;
- doublehander;
- series to the last arrow: the quiver decreases down the steps and disappears at zero.

**railing** (60 k/s):
- hand, forearm and arrow **head-on**: `hd_hand`, `hd_fore`, `hd_arrow` no deeper than 1,5 see as the release;
- **quiver-and-hull** — need a new capsule of the body and quiver, depth 0 cm;
- when removing the **quiver axis ±1,5 cm** arrow while the tip is inside;
-  **appears in the frame of the capture ±1 frame** arrow (log `anim event` vs `bd_nock = 1`); in the same frame one less;
- **end-of-life**: `bd_nockgap ≤ 1 см`, `bd_overgrip` 7–9 cm `bd_atmiddle` 0 ± 2 cm, `bd_bowmiss ≤ 1 см`;
- **joint-bump** (K0K2-K3, K7 and entrance `S_BOWAIM`) - no more 5 spot-on. Considered as a leap, not as a speed: `|Δx(i) − Δx(i−1)|`  `rh_*`. The usual speed of the fast archer's brush is up to 7–10 cm per frame, and this is not a defect;
- **quiver armour and legs** in sight, running, walking and squat position: 0 cm offline penetration on `ARMOR_*.MDM`, before the game;
- **duration** `T_BOWRELOAD`  `animinfo` at ×0,85 and ×1,6 – like G2 before the frame; pace `hero-balance` ±2 %;
- **lineage**: `manual-aim` before and after coincide within the scattering of the test bench (0,032, issue journal).

**Next steps** quiver as an object designs and builds Claude according to [`object-design`](../../../.agents/skills/object-design/SKILL.md) and [`blender-3d`](../../../.agents/skills/blender-3d/SKILL.md). From here are taken the size, place and behavior: length 65–70 cm (above the mouth 25–30 cm arrows: plumage and tail), mouth 9–10 cm bottom at a height of 39–46 cm at a tilt of 20–25° back, 4–5 steps of the number of arrows, rigidly on the pelvis, moves under the armor.

The concept of the quiver and three concepts to choose from — [`reports/content/2026-11-quiver`](../../content/2026-11-quiver/README.md) (2026-11-04).
