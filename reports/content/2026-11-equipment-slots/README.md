# Equipment Slots and Object Designer: Research and Project

2026-11-08. Study on the rule "new – first study" ([AGENTS.md](../../../AGENTS.md)): separate slots under the helmet, gloves and boots and the designer of objects in the project was not yet. No code. Results – research, project options and user decisions from 2026-11-08 (section 6): the first option is selected for all issues, wear and repair are postponed, but are needed in the future.

Next to the other session are two works: pilot naked body hero on MPFB under the skeleton of `HUMANS.MDH` and research clothes separate from the body (`reports/content/2026-11-clothing/README.md` in its branch). This note doesn't repeat them. It answers the question left to the user: slots are a game changer, not a dress.

## Goal

User, 2026-11-08: Hero has a naked body, clothes and armor - separate models on it. Helmet slots, gloves and boots needed: Take "the system from the Cursed Lands. There's a really cool designer. If it is still refined and developed and built into Gothic, it will be really delicious".

What does it "mean to build in Gothic":
- **slots** — every thing is put on its part of the body and changes both the look and the protection;
- **designer** — the object is assembled from a drawing (form) and material, both changing properties and appearance;
- **magic** subject-matter;
- **world Gothic** — the same craft is occupied by blacksmiths and traders, including AI-NPC custom-made.  Gothic scripts, trading and quests continue to work.

## 1. How to do it in "the Cursed Lands"

" (Evil Islands: Curse of the Cursed Lands Lost Soul, Nival, 2000). Collected by the intelligence on the fan base [allods.gipat.ru](https://allods.gipat.ru/index.php?p=ei) (table version 1.06), [formal FAQ Nival](https://evil-islands.bgforge.net/rus/faq.html), [Wikipedia](https://ru.wikipedia.org/wiki/%D0%9F%D1%80%D0%BE%D0%BA%D0%BB%D1%8F%D1%82%D1%8B%D0%B5_%D0%B7%D0%B5%D0%BC%D0%BB%D0%B8), [fandom-wick](https://evilislands.fandom.com/ru/wiki/%D0%9C%D0%B0%D1%82%D0%B5%D1%80%D0%B8%D0%B0%D0%BB%D1%8B), [AG.ru](https://ag.ru/games/evil-islands-curse-of-the-lost-soul/review), [IGN](https://www.ign.com/articles/2001/04/20/evil-islands-curse-of-the-lost-soul) and [Game.EXE 9/2000](https://archive.org/details/Game.EXE_09_2000) reviews with developer interviews. The mark "withdrawal" - calculation of intelligence on tables, right in the source it is not.

**Body zones.** A man has six parts: head, torso, two arms, two legs ([fandom: Type of body type](https://evilislands.fandom.com/ru/wiki/%D0%A2%D0%B8%D0%BF_%D1%82%D0%B5%D0%BB%D0%B0)). Everyone has their own health and protection from the things they wear on this part. If two things are closed, their protection is added. Armor subtracted from damage, from magic too: spell on 20 over 5 armor strikes 15 ([multiplayer guide](https://allods.gipat.ru/index.php?p=eimultguide)). As in Gothic, a weak weapon does not penetrate strong armor at all.

**Targeting strikes** ([GipatGroup FAQ](https://allods.gipat.ru/index.php?p=eifaqgg)):
- head - damage ×3, together with a blow to the back - up to ×30;
- wounded hand beats and sorcery slower, injured leg limps and does not allow to run;
- destroyed head or torso - death;
- wounds visible in blood on model (AG.ru).

 IGN reviewer missed about 80 percent of target strikes on normal difficulty; light mode added to patch 1.03.

**Slots: seven parts of armor in two layers** ([ EIMOD guidance playground](https://www.playground.ru/evil_islands/guide/evil_islands_curse_of_the_lost_soul_proklyatye_zemli_eimod_3_0_3_bolshoe_rukovodstvo_po_setevoj_igre-1201736); layout - output by 130 drawings [gipat](https://allods.gipat.ru/index.php?p=eiitarmingos)):

| Slot | Layer | Examples | Materials, food. | Drawings |
|---|---|---|---|---|
| head | heavy | helmet, hat, turban | 3 | 19 |
| top | heavy | jacket, caftan, cuirass | 8 | ~19 |
| legs | heavy | knife-knives, scoundrels | 8 | ~20 |
| torso, bottom | lungy | shirt, campoline, mail | 8 | ~18 |
| hands | lungy | wraps, gloves | 1 | 18 |
| legs, bottoms | lungy | pants | 6 | ~18 |
| foot | lungy | boots, shoes | 3 | ~18 |

- A heavy drawing gives exactly twice as much armor as a light of the same level.
- The torso and legs are closed in two layers, the head and hands are one. Experienced players put the best on their heads and hands.
- In addition to armor, there are weapons (several, switches), 4 cells of potions and wands and 8 cells of spells. No shields, rings, or amulets.
- You can change clothes only on the base.

**Object designer** stands at the base ([formal FAQ](https://evil-islands.bgforge.net/rus/faq.html)):
1. select a drawing: it specifies the shape, parameters and class of the material;
2. to put N units of one material of this class, the missing is purchased;
3. the game shows the result and the price: agreed – the thing is ready, refused – everything returned.

Assembly costs 120 % base price (drawing, material and spell), disassembly — 10 % ([multiplayer guide](https://allods.gipat.ru/index.php?p=eimultguide)). Disassembly returns drawing and material. So the bronze sword is reassembled into a steel sword or changed into things spell: only money is spent ([Farlands](https://www.gamedeveloper.com/design/farlands-systemic-crafting-of-evil-islands)). You can’t mix materials in one thing. The assembly time is not mentioned anywhere: according to descriptions, it is instantaneous.

**33 material in eight classes:** leather, fur, skin, fabric, bone, stone, metal, crystal.  35 drawings for weapons and about 130 for armor ([gipat: material](https://allods.gipat.ru/index.php?p=eiitmat)). Materials are removed from specific monsters, and each island has its own ([fandom: Materials](https://evilislands.fandom.com/ru/wiki/%D0%9C%D0%B0%D1%82%D0%B5%D1%80%D0%B8%D0%B0%D0%BB%D1%8B)): thin skin - from peaceful animals, troll skin - from trolls, a meteorite - only from the strongest enemies. Samples:

| Materials | Class class | Weight | Coeff. Armour | Vulnerability (×0,8) | Price for food. |
|---|---|---|---|---|---|
| thin-skin | skin | 2 | 3,5 | stabbing | 8 |
| thick-skin | skin | 2 | 4,2 | stabbing | 120 |
| black-troll skin | skin | 2 | 5,3 | stabbing | 2 000 |
| blue-dragon skin | skin | 2 | 6,8 | stabbing | 5 000 |
| bronze | metal | 6 | 4,4 | lightning | 150 |
| steel | metal | 5 | 5,3 | lightning | 2 000 |
| mithrill | metal | 3 | 5,6 | lightning | 3 750 |
| meteorite | metal | 4 | 6,8 | lightning | 50 000 |
| diamond | crystalline | 3 | 8,2 | crushing | 1 050 000 |

**Arithmetic of things** (the conclusion of intelligence on the tables, converges on dozens of lines):
- weight = weight of drawing × weight of material: cuirass 30 × bronze 6 = 180, × mithril 3 = 90;
- armour, damage and strength = number of drawing × material coefficient / 10:  18,5 × 4,41 / 10 = 8,2 bronze and 12,5 from meteorite;
- to the vulnerable type of armor damage ×0,8;
- energy and complexity of the = thing drawing + material;
-  = price drawing + material × quantity, plus spell.

The amount of material changes weight and price, but not armor. The best material does not always win: mythril is lighter than adamantine with close armor, metal is afraid of lightning, diamond is expensive to repair.

**View - one model per drawing, its texture per material.** The names of the weapon textures are collected from race, gender, species, model number and material code: `unhumasw_03.br.0` - bronze sword model 03 ([modding-book gipat](https://allods.gipat.ru/index.php?p=eimodzzamenateksturipredmeta)). Whether the armor is arranged the same - not confirmed.

**Magic in things.** The piece is then placed in a spell with one of the two runes:
- " Pr – works when hit by this thing or on it;
- "Pp" – works continuously as long as a thing has energy.

The complexity of a spell should not exceed the complexity of a thing, the expenditure is its energy. This is the magic container, and it is given by the drawing and the material ([forum Nival](https://evil-islands.bgforge.net/forumeng/read.phtml?f=3&t=7465&a=2)). Energy is restored in about a minute. Examples: helmet with a constant "Eagle's eye", breastplate with treatment for hitting it, weapons that weaken the enemy when hit.

**Spell designer:** base (29 in game) and up to 8 runes (20 species), runes can be repeated ([gipat: runes](https://allods.gipat.ru/index.php?p=eiitrun)). Runes add range, goals, area, strength, duration, "enemies only" or reduce consumption. Each rune adds complexity. The 128 Difficulty Ceiling Depends on the Mind and Skill of the School. According to the designers, all 8 cells will be filled by the player only by the end of the game (interview with the game Game.EXE).

**How did you get it:** AG.ru — 90 %, Game.EXE — 5/5, IGN — 8,7.

Praised:
- stone-builders Diablo 2 (AG.ru);
- the costume is selected for hours instead of hunting for rare prey (Game.EXE);
- disassembly and reassembly of the best material, a simple interface (IGN);
- from a small set of parts — 33 material and 159 drawings — comes 686 things ([Farlands, 2018](https://www.gamedeveloper.com/design/farlands-systemic-crafting-of-evil-islands)).

rugali:
- **"battery"** — wands with treatment on "PPP", which are treated instantly and themselves; with them, the hero is almost immortal ([PlayItHardcore](https://pihwiki.bgforge.net/Evil_Islands:_Curse_of_the_Lost_Soul), StopGame);
- **repair:** it is more profitable to disassemble and reassemble a broken thing than to repair it;
- strange numbers of materials, identical fabrics at different prices, you can't mix materials into one thing (Farlands, fandom);
- dressing only on the base and late access to designers ("Game World Navigator");
- expensive materials and assembly, a long first act without a good weapon ([RPG Codex](https://rpgcodex.net/forums/threads/evil-islands-curse-of-the-lost-soul.101750/page-3)).

**Supplement and mods.** "Lost in the Astral" (2006) added classes, lizard skins and three-stage runes, and metals were diluted with damage and armor. Mods added levels of drawings and materials, gems, new materials and recalculated repairs ([gipat: fashion](https://allods.gipat.ru/index.php?p=eimods)).

**What matters to us:**
- body areas protected from their belongings;
- subtraction Gothic;
- "drawing × material" with simple arithmetic and vulnerability;
- reversible assembly;
- material from specific monsters;
- drawing-by-draw;
- magic-carrying;
- "battery-study".

## 2. Like others

Collected by intelligence from game pages, wikis, manuals and report GDC; link. Marked "from search" - the page did not open, only the excerpt was visible.

| Game | Armour slots | Layers | What's the deal | Form and material |
|---|---|---|---|---|
| Kingdom Come 1 | 16 | 4 | — | — |
| Kingdom Come 2 | 16  10 parts of the body | up to 6 | guns, horseshoes | drawing and metals, 4 quality level |
| Mount & Blade: Warband | head, body, arms, legs | no | — | ready-made |
| Mount & Blade II: Bannerlord | head, cloak, body, arms, legs | no | weapon | pattern × parts × metals |
| Skyrim | helmet, cuirass, mittens, boots, shield | no | armour | material on perk, 6 sharpening steps |
| Gothic 3 | armour, helmet, shield | no | weapon | drawing and orework |
| Risen 1 | armour, helmet, shield | no | swords, ornaments | blade-piece |
| Elex 1 | head, body, legs | no | improvement of weapons, decorations | — |
| Kenshi | head, body, shirt, legs, feet | shirt | armor | drawing × 6 of the quality steps |
| Monster Hunter: World | head, chest, hands, belt, legs | no | armor | the form is the monster from which it is made |

**Kingdom Come.** Protection comes from the thing that closes the zone; the open area is getting a lot of damage ([fextralife, KCD1](https://kingdomcomedeliverance.wiki.fextralife.com/Armor)). Things around 9 numbers: three protections, visibility, catchiness, noise, charisma, strength, weight. Charisma and visibility – average in visible things ([Charisma](https://kingdomcomedeliverance.wiki.gg/wiki/Charisma)), the formula of protection by layers of the game does not reveal. "Dressed to Quest" ([GDC 2025, Gábor Molnár](https://media.gdcvault.com/gdc2025/Slides/Molnar_Gabor_Dressed_to_Quest.pdf)) is the most useful report for us:
- In KCD1, the lower layers were compressed under the upper rays on CPU: worst case, knight, - 879 ms on the i7-4770. The character was drawn for 20 calls, the textures in the video took up 2,5 times the pool, 85 % of them are characters.
-  KCD2 's fit during game was removed. Things are cut into body parts with standard stitches. The material is set by slots on the ID card: 3540 things, 400 slots of materials, more 800 variants of materials. Breakdowns are hidden by "cloak groups" – 8 bit in alpha-colored top, such a top is thrown away. The result is no more than one call per body part. Price - A steep learning curve for artists.
- The 1.2 patch reconfigured how much damage each layer gets, the cast and the impact of quality on price ([list change](https://seasonedgaming.com/2025/03/13/kingdom-come-deliverance-2-update-adds-barber-and-modding/)).

**Mount & Blade.** One thing protects several zones with its numbers: lats Warband body-produce 55 leg-and-leg 17Gloves add to the body 7 ([source-box](https://raw.githubusercontent.com/LilyModzStuff/warband_mod_source/master/source/module_items.py), fashion values, no Native).  Bannerlord armor has four numbers (head, body, arms, legs) and the fields it hides: hair, beard, body ([modding documentation](https://docs.bannerlordmodding.com/_xmldocs/items/item/itemcomponent/Armor)).  Bannerlord forge assembles weapons from parts and metals. The price of the forged was from damage, and the swords priced at 3–4 thousand were sold for 60–100 thousand (Steam, from search). Developers responded with a fine when selling forged and reduced prices.

**Skyrim** ([UESP: Armor](https://en.uesp.net/wiki/Skyrim:Armor), [Smithing](https://en.uesp.net/wiki/Skyrim:Smithing)):
- the cuirass covers the chest, shoulders and legs; the dragon scales of the cuirass 41, helmet 17,  12 — 50 / 21 / 15 / 15 % of 82;
- each piece of clothing gives a hidden 3 %, the ceiling — 80 %;
-  Matching Set: +25 % if all four parts are made of the same material;
- what can be chained, decides the perk of the material; sharpening - 6 steps;
- the loop of potions of alchemy and enchantment raises the blacksmith to 974: after it, any set rests on the ceiling, and the material ceases to mean anything.

**Gothic 3** ([leadership](https://www.mogelpower.de/manuals/Gothic_3_Handbuch.pdf), [Community Patch 1.70](https://ds.thqnordic.com/community/Gothic3/Advertise/CP_1_70_Handbuch.pdf)). Helmets are separate items, according to the author of the YAUP mod for the first time in the (series from search); no gloves and no boots. Helmet gives 10–25 % protection of the best armor: Einar helmet 25 with paladin armor 150. Only weapons are used, from ore blanks according to drawings. Without a patch, the armor cut the damage by a percentage of 90 %, and even the scavenger always injured the hero; CP subtract.

**Risen 1** ([mikesrpgcenter](https://mikesrpgcenter.com/risen/armor.html)). Helmets weak – about 10 % of armor: from +1 to +8 with armor to armor +80. Titan Lord's Armour: Blacksmith collects 5 parts. **Risen 2** collected the view from boots, gloves, hats, top and bottom (preview, from search).

**Elex** ([gamepressure](https://www.gamepressure.com/elex/which-faction-to-choose/zfa36e)). Set of factions from three parts (armor, helmet, pants) by rank; the best is only yours. Reviews complained that the last stages of armor is not worth its price from the (search engine).

**Kenshi.** Each item covers each of the 7 body parts by a percentage: crab armor – chest and stomach at 100 %, hands on the body at a rate of one percent 90 %. One drawing is six stages of quality at one weight: cutting protection against 14 up to 90price 358 up to 26 019 ([pindrop](https://pindrop.gg/kenshi/guides/best-armor)). Step depends on the skill of the armored vehicle with a small random spread.

**Monster Hunter: World.** Five pieces are freely mixed, each made from the prey of a particular monster. Bonuses are included from 2, 3 or 4 parts of a single monster ([fextralife](https://monsterhunterworld.wiki.fextralife.com/Skills:Sets)).

### Pitfalls

Balance:
1. **The best material or ceiling devalues the choice.** Skyrim: after the sleeves, any set rests on the 80 %.
2. **Loops between crafts.** Skyrim: alchemy   Enchantment → blacksmith 974.
3. **Kraft is breaking the economy.**
   - Bannerlord: price-off;
   - Gothic 1: raw steel is taken from Darrion for 40 ores, a rough sword is sold to him for the same reason 50 ([gothic.wiki](https://gothic.wiki/w/Raw_Steel));
   - Skyrim: experience for every thing turns pumping into forging daggers.
4. **Lots of slots - lots of additions.** Skyrim: +3 % part-time. Gothic 3: interest armor up to 90 %, and absolute makes weak enemies harmless. Elex: the flat ratio makes enemies impenetrable.
5. **Hidden formulas.** Kingdom Come it doesn't tell you how the layers are folded and what the wrong order is worth.
6. **Rank armor locks progress** (Elex, Risen). For Gothic, this is not a trap, but a plan: the guild armor is a sign of belonging.

Interface:

7. **Comparing things with 9–10 numbers is difficult,** especially when the benefits of the thing depends on what is worn over. Skyrim fashionless PC SkyUI inconvenient: fashion is more 500 thousand approvals ([Nexus](https://www.nexusmods.com/skyrimspecialedition/mods/12604)).

Type:

8. **Breakdowns between layers.** Fitting KCD1 on the fly – up to 879 ms CPU.
9. **The challenges of drawing and memory.** 20 character and texture calls ×2,5 in KCD1. KCD2 I came to one call on a body part.
10. **Body, hair and beard under the thing.** We need fields for every thing (Bannerlord). In Gothic and Risen, full armor was kept separate models without a "helmet from" (search engine).
11. **There are more things than artists can do.**  KCD2 3540 things; coped with inheritance and materials on the ID card.

**What we take.** If the protection is folded over slots, the shares are as follows: helmet - 10–25 %, torso - about half (Skyrim, Gothic 3, Risen). Body cut into pieces with standard seams, and mask of concealment at the thing (KCD2, Skyrim). Fields "'hide hair and beard'" (Bannerlord). Material as a variant on a single model (KCD2: 800 variants on 3540 things). Recruitment bonus (Monster Hunter, Skyrim, Guild belts Gothic 2). Quality levels from the master (Kenshi, KCD2) – a question to the user.

## 3. Current implementation

### 3.1 Objects Gothic 2

Numbers - from the source of Gothic 2 NotR (MDK, copy in the QQ [gmbt-example-mod](https://github.com/Szmyk/gmbt-example-mod/tree/master/G2NoTR/mdk/Scripts/Content/Items)); the Wolf Dialogue - from [scripts for informal updates](https://github.com/dosinabox/g2nr_unofficial_update_eng/blob/master/PrjGOTHIC/Story/Dialoge/DIA_SLD_811_Wolf.d).

**Armor is one object for the whole body.**  `C_Item` Class, `ITM_CAT_ARMOR` Flag, `wear = WEAR_TORSO` Field, View - Model `visual_change = Armor_*.asc`. In the script constants there is `WEAR_HEAD = 2` marked "Kopf (Helm)", but no Gothic 2 object uses it: there are no helmets as objects in the game.

**Helmets and plates already exist - like hard parts inside armor.** In the base model records:
- helmet on `BIP01 HEAD` - y `ARMOR_DJG_L`, `ARMOR_DJG_H`;
- pirates' hats and bandanas `ARMOR_PIR_L/M/H_ADDON`;
- squirts on the forearms `ARMOR_DJG_H`;
- slats on the hips, legs and shoulders `ARMOR_DJG_CRAWLER`.

There's a knot in the skeleton of humans `ZS_HELMET`. Armor nets are small: `ARMOR_PAL_H` 569 tops.

**Protection** — six-number `protection[PROT_*]`. The armor of the blades, crusher and arrows are almost always equal:

| Armour | blade, crusher, arrow | fire | magic | price |
|---|---|---|---|---|
| `ITAR_Prisoner` | 20 | 0 | 0 | 10 |
| `ITAR_Vlk_L` (town-dweller) | 10 | 0 | 0 | 120 |
| `ITAR_Leather_L` (leathery) | 25 / 25 / 20 | 5 | 0 | 250 |
| `ITAR_Sld_L` / `_M` / `_H` (hired-man) | 30 / 50 / 80 | 0 / 0 / 5 | 0 / 5 / 10 | 500 / 1000 / 2500 |
| `ITAR_Mil_L` / `_M` (militia) | 40 / 70 | 0 / 10 | 0 / 10 | 600 / 2500 |
| `ITAR_DJG_Crawler` (slider) | 70 | 15 | 0 | 1500 |
| `ITAR_PAL_M` / `_H` (paladin) | 100 / 150 | 50 / 100 | 25 / 50 | 5000 / 20000 |
| `ITAR_DJG_L` / `_M` / `_H` (dragon-hunter) | 100 / 120 / 150 | 50 / 75 / 100 | 25 / 35 / 50 | 3000 / 12000 / 20000 |
| `ITAR_KDF_L` / `_H` (fire-blower) | 40 / 100 | 20 / 50 | 20 / 50 | 500 / 3000 |

**Damage subtracts protection, not divides it** (`DamageCalculator::swordDamage`, like Gothic2.exe). For each type of damage — `max(сила + урон оружия − защита, 0)`; if the talent is not lost `(x − 1) / 10`; bottom-up 5. The difference between 150 and 180 is the difference between "a wolf hardly hurts and" a "wolf doesn’t hurt at all.". Slots that add protection on top of the original armor will shift the whole balance of the game.

**The belt, amulet and two rings are already in place:**
-  +3…+5 to protection (`Ri_ProtEdge = 3`) 250–500;
- amulets - +8…+10 to protection or +10 to strength, dexterity, mane, +40 to health;
-  +5/+10 for strength or dexterity, +7…+10 for protection.

**The Gothic bonus is already available.** The guild’s belt, along with its armor, gives more protection from above: `Equip_ItBE_Addon_SLD_01` checks `SLDArmor_Equipped` and adds `BA_Bonus01` to gun protection and `BA_Bonus02` to fire and magic.

**Forging** (`SmithWeapon.d`) — hero-neck:
- recipe learned from the blacksmith: `PLAYER_TALENT_SMITH[WEAPON_*]`, teaches `B_TeachPlayerTalentSmith`;
- at the entrance - raw steel and 1–5 pieces of ore (`ItMi_Nugget`, 200 gold pieces), the two upper swords have 5 dragon blood;
- output - pre-prepared object: `ItMw_1H_Special_01…04`, `ItMw_2H_Special_01…04`, swords Garad.

No choice of material, the hero does not forge armor.

**Orders from material in the game two.** Wolf makes armor from 10 slider plates (`ITAR_DJG_Crawler`): free, "old friendship," ready the next day (`Wolf_Armor_Day`). Ian makes 20 armour from dragon scales by the next day and sells for 12 000 (`DIA_JAN_Dragonscales`). These are the native samples of the blacksmith on request.

**Rune table** (`MakeRune.d`) — kinshipman. Empty rune, scroll and reagent give rune: fire arrow - scroll and sulfur, light - scroll and gold. The spell learned from the magician. No modifiers.

**Materials are already in the world** trophies and raw materials (`IT_AnimalTrophy.d`, `IT_Misk.d`, price in gold):

| Family | Objects |
|---|---|
| skins | sheep, wolf (10), boar (15), warg, lurker skin (25), swamp shark (200), darkwood (250), troll (300), black troll (350) |
| plates, horns, bones | slider plates (50), Dragon Snapper Horn (100), Darkhorse Horn (300), skeleton bone and goblin (10) |
| metal | raw steel (10), piece of ore (200), gold |
| dragon | scales (200), blood (200), hearts of dragons (400) |
| stones and reagents | glacial quartz (20), sulfur (20), rock crystal (30), aquamarine (100), black pearl (1000), resin (10), coal (15) |
| heart | stone, Fire and Ice Golem, Demon (300) |

Skins, plates, scales and ore - ready-made materials of the designer. Stones and hearts - ready-made magical additives.

### 3.2 Engine

Checked by the `main` branch code on 2026-11-08.

**Inventory slots** (`common/game/inventory.h`): armour, belt, amulet, two rings, near and far weapons, shield, 8 rune slots. `Inventory::use` selects a slot by the flag of the item, and any `ITM_CAT_ARMOR` goes to the armor slot.  `wear` engine reads and saves but doesn’t look: `WEAR_HEAD` object would replace all armor.

**The protection is already being added up.** `Inventory::applyArmor` when wearing, adds `protection[]` to the protection of NPC, when removed, subtracts.  `on_equip` adds its own script (this is how the rings work). So the amount of slots the engine is used to.

**Armour class** it is considered to be protection against the blade of one armor: less 40 is light, less 80 is medium, otherwise heavy (`MeleeImpact::armorClass`). The class depends on the jerk or roll when evading, the threshold of stunning (×1 / ×1,15 / ×1,3) and the push of the shoulder, which is only available in heavy armor. **Trap:** if you divide the protection of paladin by slots by the (sum option Z2 section 4.2), torso with 68 from 150 will become "medium". Class with slots should be considered by torso or weight of the worn.

**Impact zones** `HitZones` — body, head, limbs - capsules on bones, fit under the armour mix. They are only used in the case of arrows (`Archery::zoneDamage`, multiplier after armour). Touching the blade engine looks for the same capsules (melee shadows), and touching `MeleeBladeContact` already carries bone and zone. But the impact multiplier takes the speed, blade fraction and angle (`DamageCalculator::meleeMultiplier`), and the zone does not. Spells of zones don't know. Zone three: body, head, limb; the hand is distinguished from the leg only by the bone.

**Species: One Skinned Model per Body** (`MdlVisual`):
- `view` — naked body or armor, `implSetBody` changes one for the other;
- head-on `BIP01 HEAD`;
- rigid parts of the model - on their bones (`attach`, so the DJG helmet and plates are held);
- objects in slots - on nodes (`setSlotItem`), quiver - with its ring.

Each skinned mesh has its own bone buffer (`MeshObjects::Mesh`, `bonesCount` matrices), so five parts on the body are five unloadings of one pose. A little thing, but it's worth making common.

**Other systems are tied to the armor mix:**
- squashing (`fitHitZones`);
- the quiver moves under the armor along her mesh;
- bare hands in armor get body color through texture options.

With several parts, all this must be considered by their combination.

**Texture options:**
- `_V0`  `_C0` in texture name changes engine to option number and color (`Resources::textureVariantName`);
- so the bodies have different skin colors, and the armor takes the body numbers so that the bare hands match it;
- color-shift (albedo).

For the material as a variant of the type, you need your own number for the subject and the replacement of the entire set of PBR: color, normals, roughness, metal.

**The object is its class.** The inventory searches for items by the script symbol (`findByClass`), two items of the same class are folded into a pile. The save save saves all the fields of each object (the`Item::save`: protection, damage, price, view, text) so that the modified subject save survives. But the one raised from the earth will merge with his class and take his fields. The "Iron Helmet" and the "Steel Helmet" must be different symbols.

**The symbols are already there.** The `OwnSymbols` (`common/game/ownsymbols.h`) registry enters the director’s and his NPC variables: an instance with its own character made from a scripting pattern NPC. Saves keep the registry in `game/symbols` records and winds it up before the world so the indexes match. There's no "object" in it. An object made "like a `ITAR_Sld_M` but with such fields" is a natural place for a designer’s products. Scripts, trade and saves will see it as a regular copy.

### 3.3 Server and AI-NPC

- **Deals** ([protocol.md, v10](../../../docs/protocol.md#deals-v10)):
  - items of the parties - by the name of the copy;
  - `npc_later{items, day}` — NPC I'll give it back later N;
  - the delayed word NPC can be disruptive in character and fear ([third-wave](../../../docs/npc-wave3.md#how-it-works-now));
  - `hero_later` — hero.
- **The cache and `create`** ([v17](../../../docs/protocol.md#instructions-v17)): NPC creates a hand thing through `CreateInvItems` and gives it away.
- **Studying**: `teach smith`  `B_TeachPlayerTalentSmith(WEAPON_*)`, learning points count bridge.
- **Schedule of arrangements**: blacksmiths have `TA_Smith_*` classes - horn, anvil, cooling, grinding stone. Work to order can be shown by native animations.
- **The Forges of Peace**: Garad and his apprentice Brian in town, Bennett at Onara Farm, Carl at the port; Wolf makes armor from plates.

You'll need a new protocol number when it reaches the code, and it's taken through [armor](../../../docs/protocol.md#reserving-a-number). I don't need it now.

### 3.4 Gaps

| Need to | There is | No |
|---|---|---|
| slots of the head, hands, feet, feet | `wear` in the subject, `ZS_HELMET` in the skeleton, slots of the belt, amulet and rings | slots in inventory, their records in the save, script functions for them |
| several skinned parts on the body | one skinned model, hard parts on the bones | list of parts in one position, common bone buffer |
| concealment | armor replaces the body entirely | body by zone and rules, which part of what closes |
| head-heel |  DJG helmet as a hard part of armor | replacing the head with a bald head (`HUM_HEAD_BALD` with the same face) or hiding hair |
| armor-class | protection of one item of armor | torso-weight |
| "shape-by-material" | all fields in the save, `OwnSymbols` for NPC | "item" register |
| material | `_V0`/`_C0`, colour | option number of the subject, substitution of the set PBR |
| zone-protection | the arrow zone of the hero, the bone and the zone in the blade touch | close-quartered zone; hands and feet – one zone "of the limb" |
| commissioner | `npc_later`, `create`, `TA_Smith_*`, forging | effect of "make the product", descriptions of drawings and materials for the model |
| gear-screen |  Gothic inventory list, worn marked | slot-figure |

## 4. Project

I propose a system in the spirit of the "Cursed Lands", assembled from what Gothic already has: its armor, materials of the world, blacksmiths, subtraction of armor. The numbers below are a draft for discussion, not a balance.

### 4.1 Slot set

| Variant | Body slots | Pluses | Cons |
|---|---|---|---|
| **A-like in the PD** | 7 two parts: helmet, top of torso, top of legs (heavy); down to the torso, hand it over pants, shoes (lungs) | nearer; the torso and legs are better protected than the head and hands | on the torso and legs, two things are visible one on top of the other: you need rules for hiding the lower layer (KCD2) and twice as much clothing per zone |
| **B. Five parts** (chosen) | head, torso, arms, legs, feet | helmet, gloves and boots, which are in question; one thing per zone, no breaks between layers; close to Skyrim (4 part) and Monster Hunter (5 parts) | fewer combinations than in the PP |
| **B - set and three** |  Gothic armor on torso and legs, plus head, arms, feet | less work | you can’t separate the jacket and pants, the designer is poorer |

In addition to the body, everything that is already in Gothic remains: a belt, an amulet, two rings, near and far weapons, a shield and runes. Cloak - later, along with Jolt fabric on the character.

In variant B, long clothes - the robe of magicians, the novice's robe - occupy the torso and legs with one object. The second layer on the torso (a shirt or mail under a jacket, as in the PP) can be added later if you want to. That's the question 1.

### 4.2 How slots give protection

**Option Z1 In the same way as "in the Cursed Lands"** (chosen). The impact passes through the protection of the part of the body where it hits. The thing carries the full numbers of its zone, on the scale of armor Gothic. The full `ITAR_PAL_H` kit gives 150 / 100 / 50 on each zone, meaning that each hit on the hero in the full set is considered exactly like the one in the box Gothic. The game's balance, native-AI combat and the approach of long-range combat ([model v3](../../../docs/npc-wave3.md#how-it-works-now)) remain true for the full set.

Removed helmet opens the head: the blow to it passes without armor. So the helmet, gloves and boots immediately make sense - everyone covers their part of the body.

Where does the zone come from:
- **archer** they already know her;
- **close-up** — the blade touch carries the bone and the zone;
- **touchless** (native path Gothic, long-range combat) - by the parts of the body. The shares are measured by the blade touches on the `npc-fight` test bench, while my score is: head 10 %, torso 45 %, arms 15 %, legs 20 %, feet 10 %;
- **spells and fire** medium protection for the same portions.

Head impact multiplier ×3, as in PD, and wound consequences (lameness, slow impact) are separate solutions to combat (question 3). Without them, the zones change only the protection.

Class of armor (pulling, rolling, stunning, shoulder push is) taken by torso or weight of the worn, and not by one item of armor section (of armor 3.2).

**Option Z2 - the amount as in Gothic.**  NPC protection - the amount of wear. The original armor is divided into slots, and the full set gives its numbers: torso 45 %, legs 20 %, head 15 %, arms and feet on the top 10 %. For `ITAR_PAL_H`, it is the torso of 68, legs of 30, head of 22, arms and feet on the top 15. Simple, but the helmet is only a fraction of the overall protection, and a blow to the head is no different from a blow to the boot.

### 4.3 Designer: drawing × material

The subject is **drawing** and **material**, like in PP, plus later **magic**.

**Drawing** () shape:
- slot;
- model: one mesh and hard parts on the bones;
- basic protection of the zone: from weapons (blades, crushing, arrows), from fire, from magic;
- class of material: metal, leather and hides, chitin, scales;
- how many pieces of material is left (at the helmet - 3, cuirass — 8);
- magic-box;
- difficulty - what kind of talent a blacksmith needs;
- price.

**Materials** target:
- protection factor;
- vulnerability: to one type of damage protection ×0,8, as in PP;
- resistance: One type of protection ×1,2 – our addition to the scales of the dragon hold fire;
- the stain that is added to the stain of the drawing;
- unit-price;
- type - a set of material on the same model (section 4.4).

**Product** — RP-sensing:
- `защита[тип] = round(база_чертежа[тип] × коэффициент × уязвимость или стойкость)`;
- `ёмкость = чертёж + материал`;
- `цена = работа + единицы × цена_материала`;
- name of the form and material: "steel"helmet, "wargas hide helmet";
- material in one thing, you can not mix, as in PP. Mixture within the class - possible development.

**Reference to Gothic.** The databases of drawings are selected so that the set of shapes in the "native" material gives the original armor. The ore steel paladin set is a `ITAR_PAL_H` on each zone, a steel mercenary set — `ITAR_Sld_M`. Then the designer expands the game around its own numbers.

**Materials are from the world Gothic** (section 3.1). The coefficients are taken at the PP scale: there from thin skin to a meteorite - ×1,9, to diamond — ×2,3. Steel = 1:

| Materials | Where it comes from | Coeff. | Vulnerability ×0,8 | Resilience ×1,2 | Capacity |
|---|---|---|---|---|---|
| wolf-skin, sheep | hunting | 0,6 | archer | — | 0 |
| vargus-skin | hunting | 0,7 | archer | — | 1 |
| lurker skin, swamp shark | hunting | 0,8 | crushing | — | 1 |
| silk-skin | hunting | 0,9 | archer | magic | 2 |
| troll-skin | hunting | 1,0 | blade | crushing | 1 |
| slider | mines, study with the Wolf | 1,0 | crushing | archer | 1 |
| steel | smith-steel | 1,0 | magic | — | 1 |
| ore-steel | steel | 1,3 | — | magic | 3 |
| dragon-scale | dragons, from the head 4 | 1,4 | — | fire | 3 |

Each material has its own strength and weakness, so the best material does not win at all. So PPs get away from the trap "of the best material is always" (section 2).

**Tissues and skins, still to think about** (user, 2026-11-08). In Gothic 2 soft materials have only fur skins: sheep, wolf, boar, warg, darkwood, troll and black troll. Of the skins of reptiles, there is only the skin of the lurker and the swamp shark. There are no fabrics at all, although townspeople, peasants, novices and magicians walk in the fabric. It's a change that's asking for:
- **fur-skin** — skinless leather-wool; dressing is a separate craft, and it takes time;
- **boiled-leather** — hard leather plates, a real medieval armor between leather and steel;
- **tissue** — wool from the sheep farms of Onar and Lobart, linen, felt, steganka (gambeson) - the main cheap armor of the Middle Ages, as well as a lining under mail;
- **skin** from those who are not fresh in the original: lizard and fire dragon, snapper, dragon snapper, lizards of Yarkendar, lizard people.

Study – [skin](fabrics-leathers.md): as in life, in other games and in Gothic, a rough table of soft materials instead of lines with skins above, masters and one-step craftsmanship, 7 questions to the user. There is no tailor, tanner and weaver in Khorinis; sketch gives the tanner to Bosper, and adds a tailor with a new master.

**The assembly is reversible, like in the PZ.** The blacksmith disassembles the thing for a fee and returns the material. So "helmet made of vargus skin" is reassembled into steel, when steel is affordable.

**Economy.** The product is sold to the merchant at the usual share of Gothic - cheaper than material and work. The forging should not print money like Bannerlord and Darrion crude steel in Gothic 1 (section 2).

**Time.** The hero has an anvil - like forging Gothic, animation. A blacksmith has one to three days of complexity, like a wolf's armor for the next day.

**Magic in things** — two-step.

 **supplementation**: The Stones and Hearts of the World Like Rings and Amulets Gothic. Additive wastes product capacity:

| Additive | Gives (draft) |
|---|---|
| fire-golem | +fire |
| ice golem heart, aquamarine | +magic |
| stone-golem | +crushing |
| rock crystal, glacial quartz | minor additions to mana and magic |
| black-pearl | mana health |
| demon heart, dragon heart | strong rare |

The second step is **spell**, like the runes "Pr" and "Pp" in PP: rune Gothic to hit this thing or it, or constantly. The complexity of the rune is no more than the capacity of the thing. The energy of the thing is restored by itself.

Lesson "of"Batteries: No Instant Self-Healing on a Permanent Rune. Need a pullback and a total supply of energy for all things of the hero.

Puts magic in a magician, work to order, like forging.

**Spell designer** rune-top Gothic. Now there's a rune, a scroll and a reagent. Runes PD - range, goals, area, strength - could become superfluous reagents and stones. This is a big work on magic, I don’t include it in this (project 8).

### 4.4 Type: Material - a variant of one model

- **One model per drawing.** The material changes the material set on it, not interfere. Within the family (steel, ore steel) only textures and surface properties change: ebb, rust, skin color, pile.
- **Between families** form may differ in detail. The skin of the dark coloris with pile and the plates of the slider lie differently on the same cuirass. Then the drawing has variants of parts per family, and within the family - one mesh.
- **How much texture is it.** 30  8 materials as separate atlases are 240 atlases. Cheaper materials like PBR tile sets and drawing mask: what parts of the model are metal, leather or belts. Shader mixes tiles on a mask, his atlas for each product is not needed. We are also already collecting atlases of objects (`bake_atlas.py`). Selection of method - by appearance in the game and memory measurement, not in advance.
- **Parts of clothing builds Claude**  Blender on the `image_gen` concept, via MakeClothes, as in the study of clothing. Codex this work is only done in `image_gen`.
- **Helmet over hair.**  Gothic heads carry hair in head mesh. The helmet that covers the hair changes its head to `HUM_HEAD_BALD` with the same facial texture: the faces in Gothic are textures, so that the person will remain recognizable. The hero’s head has hair – a separate mesh, his helmet hides.

### 4.5 How it falls on scripts Gothic

** `ITAR_*` armor remains an item, but becomes a complete set.** It occupies its slots at once: torso, legs, arms, feet, DJG and pirates have a head. The species is assembled from parts of its set. That's how it keeps working:
- `EquipItem(self, ITAR_…)`  NPC scripts – the same type and protection;
-  `Npc_GetEquippedArmor` and `Hlp_IsItem(armor, ITAR_…)` quest checks: camouflage in the bandit camp, militia armor and paladin;
- armour trade, saves, balance.

**A separate item displaces part of the kit.** Put on a steel helmet over mercenary armor - the head of the kit goes away and the head is protected by the helmet. Remove the helmet - the head of the kit returns. The kit with replaced parts remains the same `ITAR_*`, it does not break the quest checks.

**NPC.** By default, everything NPC wear their own kits. Later, you can add a variety of crowds: the guards have their helmet or handcuffs for grain, without changing the protection. That's the question 10.

**Blacksmithing.** `PLAYER_TALENT_SMITH` the `B_TeachPlayerTalentSmith` and `teach smith` are taught as well as swords. Anvil gets a choice of material where the drawing allows it. The Gothic Swords Are Still As They Are.

### 4.6 AI-NPCsmith custom-made

Samples are already in the game - Wolf's armor from 10 plates and Jan's armor from 20 dragon scales, both by the next day. I suggest that we make this path common:
1. The hero asks in his voice: "Garad, you are whiping me a steel helmet?"
2. In the blacksmith’s environment, the model sees his workshop: what drawings he knows, what materials he has, the price of work according to the formula.
3. Deal: Hero gives away gold and, if necessary, his material, and `npc_later{items, day}` promises the product by day N.
4. The code checks the truth: the drawing is known to the blacksmith, the material is suitable, there are enough units, the period is not less than complexity. The price and refusal decides the character: for example, Garad may not take up the order of a stranger, and Bennett - to take more expensive from the city.
5. While the order is not ready, the blacksmith works at the anvil with his own `TA_Smith_*`.
6. On N day, the bridge creates the product (its symbol, section 4.7) and gives it away when talking.

**Deception on the pillar of the project** ("lies work and consequences"). A blacksmith can make simple steel instead of ore and take for ore. The truth about the material knows the code; the hero recognizes it if he himself learned to forge, if he shows the thing to another blacksmith or by how the thing holds the blow. The mechanics are already there: deception in the postponed part of the deal, fear, rumors. That's the question 9.

**Studying.** The blacksmith teaches the drawing for training points through the same `teach smith`; hunter teaches to remove skins, Wolf - plates of a crawler (`TROPHY_CrawlerPlate`). All of these are the native teaching functions.

### 4.7 What the engine needs

1. **Slots in inventory:** head, arms, legs, feet (later cloak) by bits `wear`; their recording in a save with a version so that old saves are loaded with sets. Slot Script Functions Needed by the Bridge and Our Scripts. Class of armor - by torso or weight of the worn.
2. **Assembly of body parts:**
   - list of skinned parts on one skeleton and one posture, common bone buffer;
   - body is divided into zones: head and neck, torso, shoulders, forearms, hands, hips, lower legs, feet;
   - each part announces which areas it closes, and no closed areas are drawn. This is how Skyrim and Kingdom Come 2 are made, partition 2;
   - the mask is considered when wearing, not every frame;
   - quivers and quivers are adjusted to combine parts.
3. **Zone protection** (Z1): damage takes the protection of the slot on the bone of the blade touch or the arrow zone; non-touching impact - on the lobes of body parts; spells and long-range battles - average in the same shares. The area of the "finity" is divided by bone: arm or leg.
4. **Head under the helmet:**  `HUM_HEAD_BALD` with the same facial texture, with hair hidden in your head.
5. **The challenges of drawing:** each piece with material is a separate challenge. If the meter shows the price, the parts merge into one sack when wearing, like Epic (150 calls → 50 on 50 characters).
6. **Designer's subject matter:** type of "item" in `OwnSymbols` - a copy of the drawing pattern with its fields (protection, price, name, type, material, additives), entry in the `game/symbols`.
7. **Material as a species:** the number of the set of material at the object, the substitution of the entire set PBR.
8. **Equipment screen:**  Gothic inventory list remains, a figure with slots appears in the character window. The layout and view of the screen does Claude.
9. **Stock under wear:** the designer's product immediately has a strength field - full, until it is spent. Then the wear does not change the format of the save (section 4.8).

The engine and server code will go to the performer on routes `agent-router` (pulp Claude for `logic` and `feature`). Models, materials, screen and view shooting - work Claude.

### 4.8 Wear and repair - later

User, 2026-11-08: No wear and tear yet, "but it needs to be done in the future". A sketch so that the first steps do not interfere with him:
- **strength** — on arithmetic PD: number of drawing × coefficient of material. The field is in step 4 (section 4.7, item 9) and is always complete;
- **wear** — spends the thing of the zone where the impact occurred: when protecting the zones zone is already known. Helmets wear out from blows to the head, not from everyone;
- **consequences** — the damaged thing protects worse than the KCD. The broken one ceases to protect, as, according to one source, in the PD (section 1);
- **repair** — a blacksmith for money and part of the material, the hero himself at the anvil according to a learned drawing. The skin and skins are repaired by a hunter or tailor, as in the KCD;
- **PD-trap** — repairing should be more profitable than disassembling and reassembling;
- **wear-out** — only the hero and the companions, or all NPC, will decide.

Before this step - your own short study: the rate of wear, the price of repair, repair kits KCD.

## 5. Steps and acceptance

| Step | What | Acceptance |
|---|---|---|
| 0 | user decisions on the issues below | ready 2026-11-08: answers in section 6 |
| 1 | pilot of the body and one outfit in one record of the model - already goes in another session, without editing the engine | body-stamp clips |
| 2 | slots and body assembly. `ITAR_Sld_M` broken into pieces, over the top are put a helmet, gloves and boots of other armor | videos of walking, running, kicking, bowing and landing with mixed parts: the body does not appear anywhere, there are no holes. Old save loaded with kits. `perf.sh` on the market on Mac and Ryzen - no more expensive than a naked hero more than on 0,5 ms (estimate, will specify the measurement) |
| 3 | zone protection (Z1): touch bone → slot, shares for non-touch strikes, average for spells and long-distance fights | in the complete set, `npc-fight` and `npcduel` outcomes match `main` within the range; no helmet hits in the head log damage go without armor |
| 4 | designer: drawings and materials with data, their symbols of products, the hero's anvil with a choice of material, disassembly at the blacksmith | product undergoes save, load, trade, ejection and lift; numbers match the table; the set in the native material is equal to the original armor; the sale of the product does not bring more than the cost of the material and work |
| 5 | type of materials: first 3 drawings × 3 material | pairs of frames and clip "original \| ours", the user's eye |
| 6 | custom-made AI blacksmiths-NPC |  e2e scenario of the group "given": ordering a helmet from Garad, waiting, issuing; live-check |
| 7 | magic in things: first additives, then spell for the punch | table-number; the spell in things has a rollback, self-medication-"battery" is not |
| 8 | wear and repair (section 4.8), after its investigation | the thing wears out from hitting its zone; it is cheaper to repair than to reassemble and reassemble; old saves are loaded whole |

 2 and 4 steps are independent: slots can be made on the original armor, the designer - on the weapon and one armor slot.  5 Step Waits for Texture Method Choice (Section 4.4).  4 step materials data await tissue and skin studies (section 4.3).  8 steps are followed by 3 and 4 steps, no deadline.

## 6. User questions and decisions

The first thing I asked was my choice. User, 2026-11-08: 1–10 - "I agree with all the others", that is, the first option;  11: "Not yet, but it needs to be done in the future.".

1. **Slots:** B – five parts (head, torso, arms, legs, feet) / A – seven parts in two layers, as in PL / B – set Gothic and three slots. **Solution:** B.
2. **Protection:** Z1 In zones like the PD, the full set is considered as armor Gothic H2 The amount of the slots, as is now in Gothic. **Solution:** Z1.
3. **Zone fighting:** while only zone protection / immediately ×3 in the head and wounds as in PD (lameness, slow impact). **Solution:** protection of the zone.
4. **Who packs up:** and blacksmiths to order, and the hero himself at the anvil according to the learned drawings / only the master, as in the PZ. **Solution:** and blacksmiths and heroes.
5. **Materials:** only what is in the Gothic world / add new ones, such as bronze and mithrill. **Solution:** materialism Gothic. The addition of the same day: tissue and skin still to think - in the world there are only skins, no (tissues 4.3).
6. **Levels of quality from the skill of the blacksmith** (Kenshi, KCD2): no, decide the drawing and material / yes. **Solution:** no.
7. **Magic in things:** first permanent supplements, then spell on the impact / only supplements / no need. **Solution:** first the supplements, then the spell.
8. **Spell designer on the rune table:** works later or in the same project. **Solution:** separate work later.
9. **Cheating a blacksmith with material** (the "pillar of lie")works: yes/no. **Solution:** yes.
10. **Different helmets and armbands in the NPC crowd:** later/at once/not at all. **Solution:** later.
11. **Depreciation and repair,** as in KCD and RP: no, as in Gothic /yes. **Solution:** not yet, but in the future you need a step 8, a sketch in the section 4.8.
