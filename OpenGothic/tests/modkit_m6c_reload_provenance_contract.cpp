// Phase M6c contract:
// 1. Mod Hub "provenance" ("Patches & Conflicts") tab, prefix conflict detection,
//    no hiding of patchHistory when conflicts exist, domain/conflicts filters, and
//    strict UiLimits::MaxPanelNodes (96) / UiLimits::MaxListItems (48) budget under 65+ patches.
// 2. ContentRegistry::reloadDataPreservingRuntimeIds + ModHost::reloadData:
//    live reload of items/patches/rules/strings/ui/scripts preserving runtimeId + ModState + ModHub,
//    explicit ai/*.json WorldPack note, and atomic structural rejection recommending `mod reload --full`.
// 3. Marvin command dispatch: `mod reload`, `mod reload --data`, `mod reload --full`,
//    and `mod reload --invalid` returning syntax error without mutating state.

#include "game/gamehost.h"
#include "marvin.h"
#include "modkit/contentregistry.h"
#include "modkit/modhost.h"
#include "modkit/modui.h"
#include "modkit/worldadapter.h"

#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>

namespace fs = std::filesystem;

namespace {

int gFailures = 0;

void checkImpl(bool cond, const char* expr, int line) {
  if(!cond) {
    std::cerr << "FAIL [line " << line << "]: " << expr << "\n";
    ++gFailures;
    }
  }

#define CHECK(expr) checkImpl(static_cast<bool>(expr), #expr, __LINE__)

void writeFile(const fs::path& p, const std::string& content) {
  fs::create_directories(p.parent_path());
  std::ofstream out(p, std::ios::binary | std::ios::trunc);
  if(!out) {
    std::cerr << "Failed to write " << p << "\n";
    std::exit(2);
    }
  out << content;
  }

size_t countNodes(const std::vector<modkit::UiNode>& nodes) {
  size_t total = 0;
  for(const auto& n : nodes) {
    ++total;
    total += countNodes(n.children);
    }
  return total;
  }

const modkit::UiNode* findNodeById(const std::vector<modkit::UiNode>& nodes, std::string_view id) {
  for(const auto& n : nodes) {
    if(n.id == id)
      return &n;
    if(const auto* found = findNodeById(n.children, id))
      return found;
    }
  return nullptr;
  }

const modkit::UiNode* findCardByTitlePrefix(const std::vector<modkit::UiNode>& nodes, std::string_view prefix) {
  for(const auto& n : nodes) {
    if(n.kind == modkit::UiNodeKind::Card && n.title.rfind(prefix, 0) == 0)
      return &n;
    if(const auto* found = findCardByTitlePrefix(n.children, prefix))
      return found;
    }
  return nullptr;
  }

void testModHubProvenanceAndNodeBudget(const fs::path& tmpRoot) {
  using namespace modkit;

  const fs::path gameDir = tmpRoot / "prov_game";
  const fs::path modsDir = tmpRoot / "prov_mods";
  fs::create_directories(gameDir);
  fs::create_directories(modsDir);

  writeFile(gameDir / "mod.json", R"({
    "id": "prov_game",
    "version": "1.0.0",
    "sdk_api": "^4.0",
    "kind": "game",
    "title": "Provenance Test Game",
    "game": {
      "entry_world": "test.zen",
      "player_archetype": "prov_game:hero"
    },
    "data": ["data/items.json", "data/recipes.json", "data/rules.json", "data/npcs.json", "data/worlds.json"]
  })");
  writeFile(gameDir / "data/worlds.json", R"({
    "worlds": [{ "id": "prov_game:w_main", "zen": "test.zen", "name": "Test", "start_point": [0, 0, 0] }]
  })");
  writeFile(gameDir / "data/npcs.json", R"({
    "npcs": [{ "id": "prov_game:hero", "name": "Hero", "level": 1 }]
  })");
  writeFile(gameDir / "data/items.json", R"({
    "items": [
      { "id": "prov_game:sword", "name": "Sword", "category": "weapon_1h", "base_value": 100, "damage": { "edge": 40, "blunt": 5 } },
      { "id": "prov_game:ore", "name": "Ore", "category": "misc", "base_value": 10 },
      { "id": "prov_game:ingot", "name": "Ingot", "category": "misc", "base_value": 25 }
    ]
  })");
  writeFile(gameDir / "data/recipes.json", R"({
    "recipes": [{
      "id": "prov_game:rec_sword",
      "title": "Forge Sword",
      "station_scheme": "BSANVIL",
      "ingredients": [{ "item": "prov_game:ore", "count": 1 }],
      "outputs": [{ "item": "prov_game:sword", "count": 1 }]
    }]
  })");
  writeFile(gameDir / "data/rules.json", R"({
    "rules": { "id": "prov_game:rules", "lp_per_level": 10 }
  })");

  // Mod A sets `damage` (parent), adds ingredient `ingot`, sets rules `lp_per_level`.
  writeFile(modsDir / "mod_a/mod.json", R"({
    "id": "mod_a",
    "version": "1.0.0",
    "sdk_api": "^4.0",
    "patches": ["patches/a.json"]
  })");
  writeFile(modsDir / "mod_a/patches/a.json", R"({
    "patches": [
      { "domain": "items", "target": "prov_game:sword", "op": "set", "field": "damage", "value": { "edge": 50, "blunt": 10 } },
      { "domain": "recipes", "target": "prov_game:rec_sword", "op": "add_ingredient", "item": "prov_game:ingot", "count": 2 },
      { "domain": "rules", "target": "prov_game:rules", "op": "merge", "set": { "lp_per_level": 12 } }
    ]
  })");

  // Mod B conflicts on `damage.edge` (prefix conflict with `damage`!), removes `ingot` ingredient (`ingredients[prov_game:ingot]`),
  // and edits an unrelated field `base_value` (non-conflict).
  writeFile(modsDir / "mod_b/mod.json", R"({
    "id": "mod_b",
    "version": "1.0.0",
    "sdk_api": "^4.0",
    "load_after": ["mod_a"],
    "patches": ["patches/b.json"]
  })");
  writeFile(modsDir / "mod_b/patches/b.json", R"({
    "patches": [
      { "domain": "items", "target": "prov_game:sword", "op": "merge", "set": { "damage": { "edge": 65 }, "base_value": 180 } },
      { "domain": "recipes", "target": "prov_game:rec_sword", "op": "remove_ingredient", "item": "prov_game:ingot" }
    ]
  })");

  ContentRegistry reg;
  ModHost host;
  std::vector<std::string> warnings;
  std::string err;
  CHECK(host.loadStandaloneGame(gameDir, modsDir, reg, warnings, err));
  if(!err.empty())
    std::cerr << "loadStandaloneGame err: " << err << "\n";

  const auto conflicts = reg.patchConflicts();
  CHECK(conflicts.size() == 2u);
  bool sawPrefixConflict = false;
  bool sawIngredientConflict = false;
  for(const auto& c : conflicts) {
    if(c.domain == "items" && c.targetId == "prov_game:sword" && c.field == "damage.edge" &&
       c.previousModId == "mod_a" && c.modId == "mod_b")
      sawPrefixConflict = true;
    if(c.domain == "recipes" && c.targetId == "prov_game:rec_sword" &&
       c.field == "ingredients[prov_game:ingot]" &&
       c.previousModId == "mod_a" && c.modId == "mod_b")
      sawIngredientConflict = true;
    }
  CHECK(sawPrefixConflict);
  CHECK(sawIngredientConflict);

  HeadlessWorldAdapter world(reg);
  world.addActor("HERO", true);
  host.openModHub(world);
  CHECK(world.activePanel().has_value());

  // Verify 4-tab strip includes "provenance" with conflict badge.
  const UiNode* hubTabs = findNodeById(world.activePanel()->body, "hub_tab");
  CHECK(hubTabs != nullptr);
  CHECK(hubTabs != nullptr && hubTabs->options.size() == 4u);
  bool hasProvenanceTab = false;
  if(hubTabs != nullptr) {
    for(const auto& opt : hubTabs->options) {
      if(opt.id == "provenance" && opt.badge.find("2!") != std::string::npos)
        hasProvenanceTab = true;
      }
    }
  CHECK(hasProvenanceTab);

  // Switch to "mods" tab: BOTH Patch Conflicts AND Patch Provenance must be shown (not hidden by else-if!).
  host.dispatchPanelChange(world, "gothic:mod_hub", "hub_tab", "tabs", std::string("mods"));
  CHECK(world.activePanel().has_value());
  CHECK(findCardByTitlePrefix(world.activePanel()->body, "Patch Conflicts (2)") != nullptr);
  CHECK(findCardByTitlePrefix(world.activePanel()->body, "Patch Provenance (") != nullptr);
  CHECK(countNodes(world.activePanel()->body) <= UiLimits::MaxPanelNodes);

  // Switch to "provenance" tab and inspect controls + filtering + detail card.
  host.dispatchPanelChange(world, "gothic:mod_hub", "hub_tab", "tabs", std::string("provenance"));
  CHECK(world.activePanel().has_value());
  CHECK(countNodes(world.activePanel()->body) <= UiLimits::MaxPanelNodes);
  const UiNode* domainFilter = findNodeById(world.activePanel()->body, "patch_domain_filter");
  const UiNode* onlyConfToggle = findNodeById(world.activePanel()->body, "patch_only_conflicts");
  const UiNode* patchList = findNodeById(world.activePanel()->body, "patch_list");
  CHECK(domainFilter != nullptr);
  CHECK(onlyConfToggle != nullptr);
  CHECK(patchList != nullptr);
  CHECK(patchList != nullptr && patchList->options.size() == reg.patchHistory().size());

  // Toggle Conflicts Only -> list shrinks to 2 conflicts, detail card shows Conflict Detail & load_after tip.
  host.dispatchPanelChange(world, "gothic:mod_hub", "patch_only_conflicts", "toggle", true);
  patchList = findNodeById(world.activePanel()->body, "patch_list");
  CHECK(patchList != nullptr && patchList->options.size() == 2u);
  const UiNode* detailCard = findCardByTitlePrefix(world.activePanel()->body, "Conflict Detail");
  CHECK(detailCard != nullptr);
  bool sawOverwrite = false;
  bool sawTip = false;
  if(detailCard != nullptr) {
    for(const auto& child : detailCard->children) {
      if(child.label == "Overwrite" && child.value == "mod_a -> mod_b")
        sawOverwrite = true;
      if(child.kind == UiNodeKind::Text && child.text.find("load_after") != std::string::npos)
        sawTip = true;
      }
    }
  CHECK(sawOverwrite);
  CHECK(sawTip);

  // Filter by domain "recipes" while Conflicts Only is active -> exactly 1 conflict.
  host.dispatchPanelChange(world, "gothic:mod_hub", "patch_domain_filter", "tabs", std::string("recipes"));
  patchList = findNodeById(world.activePanel()->body, "patch_list");
  CHECK(patchList != nullptr && patchList->options.size() == 1u);

  // Stress test with 65 patch edits: verify node budget <= 96 and list items <= 48!
  const fs::path stressMods = tmpRoot / "stress_mods";
  fs::create_directories(stressMods);
  std::string itemsJson = "{\"items\":[";
  std::string patchAJson = "{\"patches\":[";
  std::string patchBJson = "{\"patches\":[";
  for(int i = 0; i < 65; ++i) {
    if(i > 0) {
      itemsJson += ",";
      patchAJson += ",";
      patchBJson += ",";
      }
    const std::string id = "prov_game:item_" + std::to_string(i);
    itemsJson += "{\"id\":\"" + id + "\",\"name\":\"Item " + std::to_string(i) + "\",\"category\":\"misc\",\"base_value\":10}";
    patchAJson += "{\"domain\":\"items\",\"target\":\"" + id + "\",\"op\":\"set\",\"field\":\"base_value\",\"value\":20}";
    patchBJson += "{\"domain\":\"items\",\"target\":\"" + id + "\",\"op\":\"set\",\"field\":\"base_value\",\"value\":30}";
    }
  itemsJson += "]}";
  patchAJson += "]}";
  patchBJson += "]}";
  writeFile(gameDir / "data/items.json", itemsJson);
  writeFile(stressMods / "s_a/mod.json", R"({"id":"s_a","version":"1.0.0","sdk_api":"^4.0","patches":["patches/p.json"]})");
  writeFile(stressMods / "s_a/patches/p.json", patchAJson);
  writeFile(stressMods / "s_b/mod.json", R"({"id":"s_b","version":"1.0.0","sdk_api":"^4.0","load_after":["s_a"],"patches":["patches/p.json"]})");
  writeFile(stressMods / "s_b/patches/p.json", patchBJson);

  // Re-write recipes.json without deleted items so freeze succeeds.
  writeFile(gameDir / "data/recipes.json", R"({"recipes":[]})");

  ContentRegistry stressReg;
  ModHost stressHost;
  warnings.clear();
  err.clear();
  CHECK(stressHost.loadStandaloneGame(gameDir, stressMods, stressReg, warnings, err));
  CHECK(stressReg.patchHistory().size() == 130u);
  CHECK(stressReg.patchConflicts().size() == 65u);

  HeadlessWorldAdapter stressWorld(stressReg);
  stressWorld.addActor("HERO", true);
  stressHost.openModHub(stressWorld);
  stressHost.dispatchPanelChange(stressWorld, "gothic:mod_hub", "hub_tab", "tabs", std::string("provenance"));
  CHECK(stressWorld.activePanel().has_value());
  const size_t stressNodes = countNodes(stressWorld.activePanel()->body);
  CHECK(stressNodes <= UiLimits::MaxPanelNodes);
  const UiNode* stressList = findNodeById(stressWorld.activePanel()->body, "patch_list");
  CHECK(stressList != nullptr && stressList->options.size() == UiLimits::MaxListItems);

  // Also check "mods" tab under 65 conflicts stays <= 96 nodes.
  stressHost.dispatchPanelChange(stressWorld, "gothic:mod_hub", "hub_tab", "tabs", std::string("mods"));
  CHECK(countNodes(stressWorld.activePanel()->body) <= UiLimits::MaxPanelNodes);

  std::cout << "PASS: ModHub provenance inspector, prefix/ingredient conflicts & node budget ("
            << stressNodes << "/" << UiLimits::MaxPanelNodes << " nodes under 130 edits)\n";
  }

void testReloadDataPreservingRuntimeIdsAndStructuralReject(const fs::path& tmpRoot) {
  using namespace modkit;

  const fs::path gameDir = tmpRoot / "reload_game";
  const fs::path modsDir = tmpRoot / "reload_mods";
  fs::create_directories(gameDir);
  fs::create_directories(modsDir);

  writeFile(gameDir / "mod.json", R"({
    "id": "reload_game",
    "version": "1.0.0",
    "sdk_api": "^4.0",
    "kind": "game",
    "title": "Reload Test Game",
    "game": {
      "entry_world": "valley.zen",
      "player_archetype": "reload_game:hero"
    },
    "data": [
      "data/worlds.json",
      "data/npcs.json",
      "data/items.json",
      "data/spells.json",
      "data/rules.json",
      "data/strings.json"
    ],
    "ui": ["ui/hud.json"]
  })");
  writeFile(gameDir / "data/worlds.json", R"({
    "worlds": [{ "id": "reload_game:valley", "zen": "valley.zen", "name": "Valley", "start_point": [0, 0, 0] }]
  })");
  writeFile(gameDir / "data/npcs.json", R"({
    "factions": [{ "id": "reload_game:guards", "name": "Guards" }],
    "npcs": [{ "id": "reload_game:hero", "name": "Hero", "level": 1 }]
  })");
  writeFile(gameDir / "data/items.json", R"({
    "items": [
      { "id": "reload_game:blade", "name": "Iron Blade", "category": "weapon_1h", "base_value": 100, "damage": { "edge": 30 } },
      { "id": "reload_game:potion", "name": "Small Potion", "category": "potion", "base_value": 25 }
    ]
  })");
  writeFile(gameDir / "data/spells.json", R"({
    "spells": [
      { "id": "reload_game:spark", "name": "Spark", "mana_cost": 5, "base_damage": 20 }
    ]
  })");
  writeFile(gameDir / "data/rules.json", R"({
    "rules": { "id": "reload_game:rules", "lp_per_level": 10 }
  })");
  writeFile(gameDir / "data/strings.json", R"({
    "strings": [{ "id": "reload_game:greeting", "text": "Old Greeting" }]
  })");
  writeFile(gameDir / "ui/hud.json", R"({
    "ui_screens": [{
      "id": "reload_game:title_screen",
      "title": "Old Title",
      "root": []
    }]
  })");
  writeFile(gameDir / "ai/world.json", R"({ "world": "valley" })");

  writeFile(modsDir / "addon_a/mod.json", R"({
    "id": "addon_a",
    "version": "1.0.0",
    "sdk_api": "^4.0",
    "patches": ["patches/balance.json"],
    "scripts": ["scripts/main.luau"]
  })");
  writeFile(modsDir / "addon_a/patches/balance.json", R"({
    "patches": [
      { "domain": "items", "target": "reload_game:blade", "op": "merge", "set": { "damage": { "edge": 45 } } }
    ]
  })");
  writeFile(modsDir / "addon_a/scripts/main.luau", R"(
    hooks.register("trade.quote", function(ctx)
      return ctx.base_price * 2
    end)
  )");

  ContentRegistry reg;
  ModHost host;
  std::vector<std::string> warnings;
  std::string err;
  CHECK(host.loadStandaloneGame(gameDir, modsDir, reg, warnings, err));

  CHECK(reg.factions().size() == 1 && reg.findFaction("reload_game:guards") != nullptr);
  const auto* bladeBefore = reg.findItem("reload_game:blade");
  const auto* potionBefore = reg.findItem("reload_game:potion");
  const auto* heroBefore = reg.findNpc("reload_game:hero");
  const auto* sparkBefore = reg.findSpell("reload_game:spark");
  CHECK(bladeBefore != nullptr && potionBefore != nullptr && heroBefore != nullptr && sparkBefore != nullptr);
  const uint32_t bladeRid = bladeBefore->runtimeId;
  const uint32_t potionRid = potionBefore->runtimeId;
  const uint32_t heroRid = heroBefore->runtimeId;
  const int32_t sparkRid = sparkBefore->runtimeId;
  CHECK(bladeBefore->record.damage[2] == 45 && bladeBefore->record.damage_total == 45);
  CHECK(reg.rules().lpPerLevel == 10);
  CHECK(reg.findStringText("reload_game:greeting") == "Old Greeting");
  CHECK(reg.findUiScreen("reload_game:title_screen") != nullptr &&
        reg.findUiScreen("reload_game:title_screen")->title == "Old Title");

  // Persist ModState value and open Mod Hub on "provenance" tab before reloading.
  host.stateStore().set("addon_a", "progress", int64_t(42));
  HeadlessWorldAdapter world(reg);
  const EntityId heroEnt = world.addActor("HERO", true);
  const EntityId traderEnt = world.addActor("TRADER", false);
  CHECK(host.evaluateTradeQuote(world, heroEnt, traderEnt, ItemUid{1}, 100, true) == 200);

  host.openModHub(world);
  host.dispatchPanelChange(world, "gothic:mod_hub", "hub_tab", "tabs", std::string("provenance"));

  // Mutate items, patches, rules, strings, UI, and Luau script on disk (also add a new item!).
  writeFile(gameDir / "data/items.json", R"({
    "items": [
      { "id": "reload_game:blade", "name": "Tempered Blade", "category": "weapon_1h", "base_value": 150, "damage": { "edge": 35 } },
      { "id": "reload_game:potion", "name": "Small Potion", "category": "potion", "base_value": 25 },
      { "id": "reload_game:ring", "name": "New Ring", "category": "ring", "base_value": 500 }
    ]
  })");
  writeFile(modsDir / "addon_a/patches/balance.json", R"({
    "patches": [
      { "domain": "items", "target": "reload_game:blade", "op": "merge", "set": { "damage": { "edge": 88 } } }
    ]
  })");
  writeFile(gameDir / "data/rules.json", R"({
    "rules": { "id": "reload_game:rules", "lp_per_level": 18 }
  })");
  writeFile(gameDir / "data/strings.json", R"({
    "strings": [{ "id": "reload_game:greeting", "text": "Updated Greeting" }]
  })");
  writeFile(gameDir / "ui/hud.json", R"({
    "ui_screens": [{
      "id": "reload_game:title_screen",
      "title": "Updated Title",
      "root": []
    }]
  })");
  writeFile(modsDir / "addon_a/scripts/main.luau", R"(
    hooks.register("trade.quote", function(ctx)
      return ctx.base_price * 3
    end)
  )");

  // Wire adapter reload handler and trigger reload through Mod Hub's "reload_data" button!
  std::string reloadReport;
  bool reloadCalled = false;
  world.setReloadDataHandler([&](std::string& rep) {
    reloadCalled = true;
    std::vector<std::string> w;
    bool reqFull = false;
    const bool ok = host.reloadData(reg, modsDir, w, rep, &reqFull);
    reloadReport = rep;
    return ok;
    });
  host.dispatchPanelAction(world, "gothic:mod_hub", "reload_data");
  CHECK(reloadCalled);
  CHECK(reloadReport.find("Reloaded data & scripts") != std::string::npos);
  CHECK(reloadReport.find("ai/*.json") != std::string::npos);

  // Verify runtimeIds preserved, new item got a non-colliding ID, and live values updated!
  CHECK(reg.factions().size() == 1 && reg.findFaction("reload_game:guards") != nullptr);
  const auto* bladeAfter = reg.findItem("reload_game:blade");
  const auto* potionAfter = reg.findItem("reload_game:potion");
  const auto* ringAfter = reg.findItem("reload_game:ring");
  const auto* heroAfter = reg.findNpc("reload_game:hero");
  const auto* sparkAfter = reg.findSpell("reload_game:spark");
  CHECK(bladeAfter != nullptr && bladeAfter->runtimeId == bladeRid);
  CHECK(potionAfter != nullptr && potionAfter->runtimeId == potionRid);
  CHECK(ringAfter != nullptr && ringAfter->runtimeId != bladeRid && ringAfter->runtimeId != potionRid);
  CHECK(heroAfter != nullptr && heroAfter->runtimeId == heroRid);
  CHECK(sparkAfter != nullptr && sparkAfter->runtimeId == sparkRid);

  CHECK(bladeAfter->record.name == "Tempered Blade");
  CHECK(bladeAfter->record.damage[2] == 88 && bladeAfter->record.damage_total == 88);
  CHECK(reg.rules().lpPerLevel == 18);
  CHECK(reg.findStringText("reload_game:greeting") == "Updated Greeting");
  CHECK(reg.findUiScreen("reload_game:title_screen") != nullptr &&
        reg.findUiScreen("reload_game:title_screen")->title == "Updated Title");
  CHECK(host.evaluateTradeQuote(world, heroEnt, traderEnt, ItemUid{1}, 100, true) == 300);

  // Verify ModState & open Mod Hub tab preserved!
  const auto savedVal = host.stateStore().get("addon_a", "progress");
  CHECK(savedVal.has_value() && std::holds_alternative<int64_t>(*savedVal) && std::get<int64_t>(*savedVal) == 42);
  CHECK(world.activePanel().has_value());
  const UiNode* tabAfter = findNodeById(world.activePanel()->body, "hub_tab");
  CHECK(tabAfter != nullptr && tabAfter->selected == "provenance");

  // Structural reject 1: Adding a new world must fail cleanly & recommend `mod reload --full` without mutating registry.
  writeFile(gameDir / "data/worlds.json", R"({
    "worlds": [
      { "id": "reload_game:valley", "zen": "valley.zen", "name": "Valley", "start_point": [0, 0, 0] },
      { "id": "reload_game:cavern", "zen": "cavern.zen", "name": "Cavern", "start_point": [10, 0, 10] }
    ]
  })");
  std::string structReport;
  bool requiresFull = false;
  warnings.clear();
  CHECK(!host.reloadData(reg, modsDir, warnings, structReport, &requiresFull));
  CHECK(requiresFull);
  CHECK(structReport.find("mod reload --full") != std::string::npos);
  CHECK(reg.worlds().size() == 1u);

  // Restore worlds.json, then test Structural reject 2: Removing an existing item archetype.
  writeFile(gameDir / "data/worlds.json", R"({
    "worlds": [{ "id": "reload_game:valley", "zen": "valley.zen", "name": "Valley", "start_point": [0, 0, 0] }]
  })");
  writeFile(gameDir / "data/items.json", R"({
    "items": [
      { "id": "reload_game:blade", "name": "Tempered Blade", "category": "weapon_1h", "base_value": 150, "damage": { "edge": 35 } }
    ]
  })");
  structReport.clear();
  requiresFull = false;
  CHECK(!host.reloadData(reg, modsDir, warnings, structReport, &requiresFull));
  CHECK(requiresFull);
  CHECK(structReport.find("mod reload --full") != std::string::npos);
  // Live registry remained completely intact!
  CHECK(reg.findItem("reload_game:potion") != nullptr && reg.findItem("reload_game:potion")->runtimeId == potionRid);
  CHECK(reg.findItem("reload_game:ring") != nullptr);

  // Restore items.json, then test transactional rollback on broken script during reloadData:
  writeFile(gameDir / "data/items.json", R"({
    "items": [
      { "id": "reload_game:blade", "name": "Tempered Blade", "category": "weapon_1h", "base_value": 150, "damage": { "edge": 35 } },
      { "id": "reload_game:potion", "name": "Small Potion", "category": "potion", "base_value": 25 },
      { "id": "reload_game:ring", "name": "New Ring", "category": "ring", "base_value": 500 }
    ]
  })");
  writeFile(modsDir / "addon_a/patches/balance.json", R"({
    "patches": [
      { "domain": "items", "target": "reload_game:blade", "op": "merge", "set": { "damage": { "edge": 999 } } }
    ]
  })");
  // Test transactional rollback when staged script writes ModState before raising a runtime error:
  writeFile(modsDir / "addon_a/scripts/main.luau", R"(
    state.set("progress", 999)
    error("boom during init")
  )");
  structReport.clear();
  requiresFull = false;
  CHECK(!host.reloadData(reg, modsDir, warnings, structReport, &requiresFull));
  CHECK(structReport.find("rolled back") != std::string::npos);
  // Live registry, live scripts, AND ModState must all remain completely unchanged!
  CHECK(reg.findItem("reload_game:blade")->record.damage[2] == 88);
  CHECK(host.evaluateTradeQuote(world, heroEnt, traderEnt, ItemUid{1}, 100, true) == 300);
  CHECK(reg.factions().size() == 1 && reg.findFaction("reload_game:guards") != nullptr);
  CHECK(reg.findItem("reload_game:blade")->runtimeId == bladeRid);
  const auto rolledBackVal = host.stateStore().get("addon_a", "progress");
  CHECK(rolledBackVal.has_value() && std::holds_alternative<int64_t>(*rolledBackVal) &&
        std::get<int64_t>(*rolledBackVal) == 42);

  // Restore valid script, then test state_schema change rejection (must not relabel preserved state without migration):
  writeFile(modsDir / "addon_a/scripts/main.luau", R"(
    hooks.register("trade.quote", function(ctx)
      return ctx.base_price * 3
    end)
  )");
  writeFile(modsDir / "addon_a/mod.json", R"({
    "id": "addon_a",
    "version": "1.0.0",
    "sdk_api": "^4.0",
    "state_schema": 2,
    "patches": ["patches/balance.json"],
    "scripts": ["scripts/main.luau"]
  })");
  structReport.clear();
  requiresFull = false;
  CHECK(!host.reloadData(reg, modsDir, warnings, structReport, &requiresFull));
  CHECK(requiresFull);
  CHECK(structReport.find("state_schema") != std::string::npos);
  CHECK(host.stateStore().schemaOf("addon_a") == 1u);
  CHECK(reg.findItem("reload_game:blade")->record.damage[2] == 88);

  // Restore valid manifest, then verify #2191: changing equip_effects during `--data` reload is rejected cleanly.
  writeFile(modsDir / "addon_a/mod.json", R"({
    "id": "addon_a",
    "version": "1.0.0",
    "sdk_api": "^4.0",
    "state_schema": 1,
    "patches": ["patches/balance.json"],
    "scripts": ["scripts/main.luau"]
  })");
  writeFile(gameDir / "data/items.json", R"({
    "items": [
      { "id": "reload_game:blade", "name": "Tempered Blade", "category": "weapon_1h", "base_value": 150, "damage": { "edge": 35 } },
      { "id": "reload_game:potion", "name": "Small Potion", "category": "potion", "base_value": 25 },
      {
        "id": "reload_game:ring",
        "name": "New Ring",
        "category": "ring",
        "base_value": 500,
        "effects": {
          "equip_effects": [{ "type": "stat_delta", "stat": "str", "amount": 5 }]
        }
      }
    ]
  })");
  {
    std::vector<std::string> equipWarn;
    std::string equipReport;
    bool equipReqFull = false;
    const bool equipOk = host.reloadData(reg, modsDir, equipWarn, equipReport, &equipReqFull);
    CHECK(!equipOk);
    CHECK(equipReqFull);
    CHECK(equipReport.find("equip/unequip effects") != std::string::npos);
    }

  // Issue #2191: StatusEffectSystem::pruneDefs blocks new apply() for removed statuses while keeping active instances alive.
  {
    StatusSpec tempSpec{};
    tempSpec.id         = "reload_game:temp_buff";
    tempSpec.durationMs = 5000;
    CHECK(world.registerStatusDef(tempSpec));
    CHECK(world.applyStatus(heroEnt, "reload_game:temp_buff") == 0u);
    CHECK(world.hasStatus(heroEnt, "reload_game:temp_buff"));
    host.syncStatusDefs(world); // prunes "reload_game:temp_buff" (not in activeRegistry/mods)
    CHECK(world.hasStatus(heroEnt, "reload_game:temp_buff")); // active instance preserved!
    CHECK(world.applyStatus(traderEnt, "reload_game:temp_buff") == 5u); // UnknownDef for new applications!
    }

  // A mod directory without a game still supplies the legacy faction aliases.
  const auto catalog = tmpRoot / "catalog";
  writeFile(catalog / "addon/mod.json", R"({"id":"addon","version":"1.0.0","sdk_api":"^4.0"})");
  ContentRegistry catalogReg;
  ModHost catalogHost;
  CHECK(catalogHost.loadFromDirectory(catalog, catalogReg, warnings, err));
  CHECK(catalogReg.findFaction("gothic:citizens") != nullptr);
  CHECK(catalogHost.reloadData(catalogReg, catalog, warnings, reloadReport));
  CHECK(catalogReg.findFaction("gothic:citizens") != nullptr);
  CHECK(catalogReg.findFaction("gothic:citizens") == catalogReg.findFaction("base_gothic:citizens"));

  std::cout << "PASS: ModHost::reloadData preserves runtimeIds/ModState/ModHub, rolls back script errors & rejects schema/structural edits\n";
  }

struct MockReloadHost final : public GameHost {
  int dataCalls = 0;
  int fullCalls = 0;
  int clearHudCalls = 0;

  void clearModHud(std::string_view) override { ++clearHudCalls; }
  bool reloadModData(std::string& report) override {
    ++dataCalls;
    report = "mock-data-reloaded";
    return true;
    }
  bool reloadModFull(std::string& report) override {
    ++fullCalls;
    report = "mock-full-reloaded";
    return true;
    }
  };

struct PrintSink final {
  std::vector<std::string> lines;
  void onPrint(std::string_view s) { lines.emplace_back(s); }
  };

void testMarvinReloadCommands() {
  MockReloadHost host;
  Marvin marvin;
  PrintSink sink;
  marvin.print.bind(&sink, &PrintSink::onPrint);

  // Bare `mod reload` defaults to `--data`.
  CHECK(marvin.exec("mod reload"));
  CHECK(host.dataCalls == 1 && host.fullCalls == 0 && host.clearHudCalls == 1);
  CHECK(!sink.lines.empty() && sink.lines.back() == "mock-data-reloaded");

  // Explicit `mod reload --data`.
  CHECK(marvin.exec("mod reload --data"));
  CHECK(host.dataCalls == 2 && host.fullCalls == 0 && host.clearHudCalls == 2);

  // Explicit `mod reload --full`.
  CHECK(marvin.exec("mod reload --full"));
  CHECK(host.dataCalls == 2 && host.fullCalls == 1);
  CHECK(!sink.lines.empty() && sink.lines.back() == "mock-full-reloaded");

  // Unknown flag returns syntax error without invoking reload.
  CHECK(!marvin.exec("mod reload --invalid"));
  CHECK(host.dataCalls == 2 && host.fullCalls == 1);
  CHECK(!sink.lines.empty() && sink.lines.back() == "Usage: mod reload [--data|--full]");

  std::cout << "PASS: Marvin `mod reload [--data|--full]` & syntax rejection verified\n";
  }

} // namespace

int main() {
  const fs::path tmpRoot = fs::temp_directory_path() / "gothic_m6c_reload_provenance_contract";
  std::error_code ec;
  fs::remove_all(tmpRoot, ec);
  fs::create_directories(tmpRoot, ec);

  testModHubProvenanceAndNodeBudget(tmpRoot);
  testReloadDataPreservingRuntimeIdsAndStructuralReject(tmpRoot);
  testMarvinReloadCommands();

  fs::remove_all(tmpRoot, ec);
  if(gFailures != 0) {
    std::cerr << "modkit_m6c_reload_provenance_contract FAILED with " << gFailures << " error(s)\n";
    return 1;
    }
  std::cout << "ALL M6c CONTRACT CHECKS PASSED\n";
  return 0;
  }
