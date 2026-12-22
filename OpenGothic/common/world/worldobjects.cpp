#include "loadprobe.h"
#include "worldobjects.h"
#include "animationtail.h"
#include "game/serialize.h"
#include "game/physicssave.h"
#include "physics/placedcensuscache.h"
#include "basestore.h"
#include "resources.h"
#include "game/herodeed.h"
#include "world/simhooks.h"
#include "world/npcactivityprobe.h"
#include "physics/physicsnoise.h"
#include "game/bodyobservations.h"
#include "world/objects/itemtorchburning.h"
#include "world/objects/item.h"
#include "world/objects/npc.h"
#include "world/objects/interactive.h"
#include "world/objects/staticobj.h"
#include "world/objects/vob.h"
#include "modkit/contentregistry.h"
#include "world/collisionzone.h"
#include "world/triggers/cscamera.h"
#include "world/triggers/pfxcontroller.h"
#include "world/triggers/triggerworldstart.h"
#include "world/triggers/abstracttrigger.h"
#include "world/triggers/movetrigger.h"
#include "world.h"
#include "worldchunkmanifest.h"
#include "residentdistrict.h"
#include "utils/workers.h"
#include "utils/dbgpainter.h"
#include "settings.h"
#include "gameservices.h"
#include "graphics/mesh/anim_coverage.h"
#include "game/gamehost.h"
#include "frameprofile.h"
#include "camera.h"
#include "graphics/dynamic/frustrum.h"
#include "graphics/mesh/pose.h"
#include "graphics/mesh/gaze.h"
#include "graphics/mesh/lean.h"
#include "graphics/mesh/flinch.h"
#include "graphics/mesh/aim.h"
#include "graphics/mesh/talkgestures.h"
#include "graphics/mesh/eyeblink.h"
#include "graphics/mesh/lipsync.h"
#include "graphics/worldview.h"
#include "sha256.h"
#include <Tempest/Painter>
#include <Tempest/Application>
#include <Tempest/Log>
#include <algorithm>
#include <atomic>
#include <bit>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <filesystem>
#include <optional>
#include <stdexcept>
#include <unordered_set>

using namespace Tempest;

int32_t WorldObjects::MobStates::stateByTime(gtime t) const {
  t = t.timeInDay();
  for(size_t i=routines.size(); i>0; ) {
    --i;
    if(routines[i].time<=t) {
      return routines[i].state;
      }
    }
  if(routines.size()>0)
    return routines.back().state;
  return 0;
  }

void WorldObjects::MobStates::save(Serialize& fout) {
  fout.write(curState,scheme);
  fout.write(uint32_t(routines.size()));
  for(auto& i:routines) {
    fout.write(i.time,i.state);
    }
  }

void WorldObjects::MobStates::load(Serialize& fin) {
  fin.read(curState,scheme);
  uint32_t sz=0;
  fin.read(sz);
  routines.resize(sz);
  for(auto& i:routines) {
    fin.read(i.time,i.state);
    }
  }

WorldObjects::SearchOpt::SearchOpt(float rangeMin, float rangeMax, float azi, TargetCollect collectAlgo, TargetType collectType, WorldObjects::SearchFlg flags)
  :rangeMin(rangeMin),rangeMax(rangeMax),azi(azi),collectAlgo(collectAlgo),collectType(collectType),flags(flags) {
  }

WorldObjects::WorldObjects(World& owner):owner(owner){
  npcNear.reserve(512);
  statusEffects.setFlagSink([](Npc* npc, bool hasAny) {
    if(npc!=nullptr)
      npc->setHasStatusEffects(hasAny);
    });
  statusEffects.setTickSink([](Npc* npc, int32_t hpDelta, int32_t manaDelta, Npc*) {
    if(npc==nullptr || npc->isDead())
      return;
    if(hpDelta!=0) {
      if(hpDelta>0) {
        const int32_t cur = npc->attribute(ATR_HITPOINTS);
        const int32_t max = npc->attribute(ATR_HITPOINTSMAX);
        if(cur<max)
          npc->changeAttribute(ATR_HITPOINTS,std::min(hpDelta,max-cur),false);
        } else {
        npc->changeAttribute(ATR_HITPOINTS,hpDelta,false);
        }
      }
    if(manaDelta!=0) {
      if(manaDelta>0) {
        const int32_t cur = npc->attribute(ATR_MANA);
        const int32_t max = npc->attribute(ATR_MANAMAX);
        if(cur<max)
          npc->changeAttribute(ATR_MANA,std::min(manaDelta,max-cur),false);
        } else {
        npc->changeAttribute(ATR_MANA,manaDelta,false);
        }
      }
    });
  }

WorldObjects::~WorldObjects() {
  assert(activeSaveNpcIndex==nullptr);
  activeSaveNpcIndex = nullptr;
  assert(activeSaveMobsiIndex==nullptr);
  activeSaveMobsiIndex = nullptr;
  for(auto& i:npcArr) {
    if(i) {
      i->inNpcArr = false;
      i->worldItemRefIdx = uint32_t(-1);
      i->deferredAnimIdx = uint32_t(-1);
      i->deferredAnimPendingChange.store(false,std::memory_order_relaxed);
      }
    }
  worldItemRefNpcs.clear();
  deferredAnimations.clear();
  deferredAnimChanges.clear();
  deferredSyncScratch.clear();
  deferredSyncOrderProbe = nullptr;
  statusEffects.clear();
  simScheduler.clear();
  eventBus.clear();
  destroyFarIdle();
  for(const auto& entry:farStrikes.entries()) {
    Npc* npc = entry.payload;
    if(npc->farOpponent)
      npc->farOpponent->farAttackers = 0;
    npc->farOpponent=nullptr; // NPC destructors can wake their activity during world teardown.
    npc->farStrikeHandle=IndexedDeadlineHeap<uint64_t,Npc*,uint64_t>::InvalidHandle;
    }
  }

void WorldObjects::load(Serialize &fin) {
  bullets.clear();
  statusEffects.clear();
  simScheduler.clear();
  wakeAllFarIdle();
  destroyFarIdle();
  while(!farStrikes.empty())
    stopFarFight(*farStrikes.top().payload);
  farFightView.reset();
  {
  uint16_t v = 0;
  fin.setEntry("worlds/",fin.worldName(),"/version");
  fin.read(v);
  fin.setVersion(v);
  }
  for(auto& source:placedItems)
    source.item=nullptr;
  placedDynamicItems.clear();
  placedItemCells.clear();
  placedItemCellsDirty = true;
  itemArr.clear();
  items.clear();
  npcByEntityId.clear();
  itemByEntityId.clear();

  uint32_t sz = fin.directorySize("worlds/",fin.worldName(),"/npc/");
  invalidateNpcOrder();
  for(auto& i:npcArr) {
    if(i) {
      i->inNpcArr = false;
      i->worldItemRefIdx = uint32_t(-1);
      i->deferredAnimIdx = uint32_t(-1);
      i->deferredAnimPendingChange.store(false,std::memory_order_relaxed);
      }
    }
  worldItemRefNpcs.clear();
  lastItemRemovedVisitedCount = 0;
  deferredAnimations.clear();
  deferredAnimChanges.clear();
  deferredSyncScratch.clear();
  nextNpcOrderSeq = 0;
  npcArr.resize(sz);
  for(size_t i=0; i<sz; ++i) {
    npcArr[i] = std::make_unique<Npc>(owner,size_t(-1),"");
    npcArr[i]->inNpcArr = true;
    npcArr[i]->npcOrderSeq = uint64_t(i);
    }
  nextNpcOrderSeq = uint64_t(sz);
  for(size_t i=0; i<npcArr.size(); ++i) {
    npcArr[i]->load(fin,i,"/npc/");
    }

  if(fin.version()>50) {
    sz = fin.directorySize("worlds/",fin.worldName(),"/npc_invalid/");
    npcInvalid.resize(sz);
    for(size_t i=0; i<npcInvalid.size(); ++i)
      npcInvalid[i] = std::make_unique<Npc>(owner,size_t(-1),"");
    for(size_t i=0; i<npcInvalid.size(); ++i) {
      npcInvalid[i]->load(fin,i,"/npc_invalid/");
      npcInvalid[i]->suspendRagdoll();
      npcInvalid[i]->suspendLogicalBodyState();
      }
    }

  fin.setEntry("worlds/",fin.worldName(),"/items");
  fin.read(sz);
  const auto burningTorch=owner.rules().findSymbolIndex("ItLsTorchburning");
  for(size_t i=0; i<sz; ++i) {
    auto it = std::make_unique<Item>(owner,fin,Item::T_World);
    if(burningTorch!=size_t(-1) && it->clsId()==burningTorch)
      it=std::make_unique<ItemTorchBurning>(std::move(*it));
    assert(itemArr.size() < size_t(uint32_t(-1)));
    itemArr.emplace_back(std::move(it));
    itemArr.back()->itemArrIdx = uint32_t(itemArr.size()-1);
    itemArr.back()->inWorldItems = true;
    items.add(itemArr.back().get());
    }

  loadPlacedItems(fin);
  loadItemPhysics(fin);
  unenabledNonPlacedItems.clear();
  for(auto& it:itemArr) {
    it->inUnenabledNonPlaced = false;
    if(!it->isPlacedItem() && !it->isDynamic())
      trackUnenabledNonPlacedItem(*it);
    }

  for(auto& i:rootVobs)
    i->loadVobTree(fin);
  mobStateIndex.invalidate();

  fin.setEntry("worlds/",fin.worldName(),"/triggerEvents");
  fin.read(sz);
  triggerEvents.resize(sz);
  for(auto& i:triggerEvents)
    i.load(fin);

  fin.setEntry("worlds/",fin.worldName(),"/routines");
  fin.read(sz);
  routines.resize(sz);
  for(auto& i:routines)
    i.load(fin);
  mobRoutinesDirty = true;

  loadEntityIds(fin);

  for(auto& i:interactiveObj)
    i->postValidate();
  for(auto& i:npcArr) {
    i->postValidate();
    if(i->hasDeferredAnimation())
      applyDeferredAnimationState(*i);
    }
  loadFarFights(fin);
  if(fin.setEntry("worlds/",fin.worldName(),"/projectiles")) {
    uint16_t version=0;
    uint32_t count=0;
    fin.read(version,count);
    if(version!=1 || count>65536)
      throw std::runtime_error("Invalid projectile header");
    for(uint32_t i=0;i<count;++i) {
      if(bullets.emplace_back(owner,fin).isFinished())
        bullets.pop_back();
      }
    }
  loadStatusEffects(fin);
  }

void WorldObjects::save(Serialize &fout) {
  SaveNpcIndexScope saveNpcIndex(*this);
  SaveMobsiIndexScope saveMobsiIndex(*this);
  saveFarFights(fout);
  if(owner.npcPhysicsStreaming() && !bullets.empty()) {
    fout.setEntry("worlds/",fout.worldName(),"/projectiles");
    const auto count=std::count_if(bullets.begin(),bullets.end(),[](const Bullet& b){return !b.isFinished();});
    fout.write(uint16_t(1),uint32_t(count));
    for(auto& bullet:bullets)
      if(!bullet.isFinished())
        bullet.save(fout);
    }
  fout.setEntry("worlds/",fout.worldName(),"/version");
  fout.write(Serialize::Version::Current);

  for(size_t i=0; i<npcArr.size(); ++i)
    npcArr[i]->save(fout,i,"/npc/");
  for(size_t i=0; i<npcInvalid.size(); ++i)
    npcInvalid[i]->save(fout,i,"/npc_invalid/");

  fout.setEntry("worlds/",fout.worldName(),"/items");
  fout.write(uint32_t(itemArr.size()));
  for(auto& i:itemArr)
    i->save(fout);
  saveItemPhysics(fout);

  fout.setEntry("worlds/",fout.worldName(),"/mobsi");
  for(auto& i:rootVobs)
    i->saveVobTree(fout);

  fout.setEntry("worlds/",fout.worldName(),"/triggerEvents");
  fout.write(uint32_t(triggerEvents.size()));
  for(auto& i:triggerEvents)
    i.save(fout);

  fout.setEntry("worlds/",fout.worldName(),"/routines");
  fout.write(uint32_t(routines.size()));
  for(auto& i:routines)
    i.save(fout);

  saveEntityIds(fout);
  saveStatusEffects(fout);
  }

void WorldObjects::saveItemPhysics(Serialize& fout) const {
  uint32_t count=0;
  for(const auto& item:itemArr)
    count+=item->isDynamic();
  if(count==0)
    return;
  // World items only; inventory serialization and the legacy /items stream
  // retain their exact layout. Old saves simply have no optional entry.
  fout.setEntry("worlds/",fout.worldName(),"/item-physics");
  fout.write(uint32_t(0x31505449),uint16_t(2),fout.worldName(),uint32_t(itemArr.size()),count);
  for(size_t i=0;i<itemArr.size();++i) {
    if(!itemArr[i]->isDynamic())
      continue;
    fout.write(itemArr[i]->uid().raw,itemArr[i]->placedItemZenId());
    itemArr[i]->savePhysics(fout);
    PhysicsSave::writeHistory(fout,itemArr[i]->physic.history());
    }
  }

void WorldObjects::loadItemPhysics(Serialize& fin) {
  if(!fin.setEntry("worlds/",fin.worldName(),"/item-physics"))
    return;
  try {
    uint32_t magic=0,total=0,count=0;
    uint16_t schema=0;
    std::string worldName;
    fin.read(magic,schema,worldName,total,count);
    if(magic!=0x31505449 || (schema!=1 && schema!=2) || worldName!=fin.worldName() ||
       total!=itemArr.size() || count>total || count>100000)
      return;
    struct State {
      uint32_t index=0,symbol=0;
      std::string visual;
      Tempest::Matrix4x4 matrix;
      Tempest::Vec3 velocity,angular;
      bool sleeping=false;
      CollisionWorld::CollisionBody::History history;
      };
    std::unordered_map<uint64_t,uint32_t> byUid;
    if(schema==2)
      for(uint32_t i=0;i<total;++i)
        if(!byUid.emplace(itemArr[i]->uid().raw,i).second)
          return;
    std::vector<State> states(count);
    // Resolve only the saved world roster. Taking an item removes it from
    // that roster and clears its ZEN link, even while the body is suspended.
    for(size_t i=0;i<states.size();++i) {
      auto& state=states[i];
      if(schema==1) {
        fin.read(state.index);
        if(state.index>=total || (i>0 && state.index<=states[i-1].index))
          return;
        }
      else {
        uint64_t uid=0;
        uint32_t zenId=0;
        fin.read(uid,zenId);
        const auto it=byUid.find(uid);
        if(uid==0 || it==byUid.end() || itemArr[it->second]->placedItemZenId()!=zenId)
          return;
        state.index=it->second;
        byUid.erase(it);
        }
      fin.read(state.symbol,state.visual,state.matrix,state.velocity,state.angular,state.sleeping);
      if(schema==2 && !PhysicsSave::readHistory(fin,state.history))
        return;
      const auto& item=*itemArr[state.index];
      if(state.symbol!=item.clsId() || state.visual!=item.handle().visual ||
         !PhysicsSave::validTransform(state.matrix) ||
         !PhysicsSave::sameTransform(state.matrix,item.localTransform()) ||
         !PhysicsSave::validVelocity(state.velocity) || !PhysicsSave::validVelocity(state.angular))
        return;
      }
    for(const auto& state:states) {
      auto& item=*itemArr[state.index];
      if(Settings::physicsFlags().placedItems && item.isPlacedItem() && !item.placedAllowed)
        continue;
      item.restorePhysics(state.matrix,state.velocity,state.angular,state.sleeping);
      item.physic.restoreHistory(state.history);
      }
    }
  catch(const std::exception& e) {
    Tempest::Log::e("item physics load: ",e.what());
    }
  }

void WorldObjects::linkPlacedItem(PlacedItem& source, Item& item) {
  source.item=&item;
  item.placedZenId=source.zenId;
  item.placedAllowed=source.validation.enabled;
  if(Settings::physicsFlags().placedItems)
    item.setPhysicsDisable();
  }

std::vector<DynamicWorld::PlacedItemCensusEntry> WorldObjects::placedCensusVerdicts(
    const std::vector<DynamicWorld::PlacedItemCandidate>& candidates, bool& bodies) {
  using Clock=std::chrono::steady_clock;
  auto& stats=placedCensus;
  stats={};
  stats.items=candidates.size();
  auto& physic=*owner.physic();
  auto started=Clock::now();
  const auto elapsed=[&]() {
    const auto now=Clock::now();
    const double ms=std::chrono::duration<double,std::milli>(now-started).count();
    started=now;
    return ms;
    };
  // Build all authored shapes before querying any of them. The same Item path
  // selects item_hulls and applies scale for both the census and live bodies.
  bodies=false;
  const auto createBodies=[&]() {
    for(auto& source:placedItems) {
      LoadProbe::Startup::Scope prepareProbe(LoadProbe::Startup::PhysicsPrepare,false,"placed-items");
      source.item->setPhysicsEnable(owner);
      }
    bodies=true;
    elapsed(); // body preparation is reported by the load probe, not as census time
    };
  std::vector<DynamicWorld::PlacedItemCensusEntry> verdicts;
  std::optional<PlacedCensusCache> cache;
  auto status=PlacedCensusCache::Status::Disabled;
  if(!Resources::isStandaloneMode() && PlacedCensusCache::enabled()) {
    std::filesystem::path cacheRoot;
    try {
      cacheRoot=BaseStore::cacheRoot();
      }
    catch(const std::exception&) {
      // Without a derived root the census is simply computed live.
      }
    const auto inputs=Resources::wayHeightInputs(owner.name());
    const auto& flags=Settings::physicsFlags();
    const uint32_t bits=uint32_t(flags.cloth)|(uint32_t(flags.movableVobs)<<1)|(uint32_t(physic.staticCollisionSplit())<<2)|
                        (uint32_t(flags.furnitureParts)<<3)|(uint32_t(flags.itemHulls)<<4)|(uint32_t(flags.placedItems)<<5)|
                        (uint32_t(flags.destruction)<<6);
    if(!cacheRoot.empty() && !inputs.baseFingerprint.empty()) {
      cache.emplace(cacheRoot,PlacedCensusCache::Key{inputs.baseFingerprint,
          std::filesystem::path(owner.name()).stem().string(),inputs.contentFingerprint,bits,
          physic.placedItemCensusInputs(candidates)});
      stats.keyMs=elapsed();
      status=cache->read(candidates.size(),verdicts);
      stats.readMs=elapsed();
      }
    }
  stats.status=PlacedCensusCache::statusName(status);
  if(status!=PlacedCensusCache::Status::Hit) {
    createBodies();
    verdicts=physic.placedItemCensus(candidates);
    stats.censusMs=elapsed();
    if(cache && !cache->path().empty()) {
      cache->save(verdicts);
      stats.writeMs=elapsed();
      }
    if(status!=PlacedCensusCache::Status::Disabled)
      Tempest::Log::i("placed item census cache: miss (",stats.status,"), recomputed ",candidates.size()," items");
    return verdicts;
    }
  Tempest::Log::i("placed item census cache: hit, ",candidates.size()," items");
  if(PlacedCensusCache::checkMode()) {
    // Equivalence check: the live census must match the stored one bit for bit.
    createBodies();
    const auto live=physic.placedItemCensus(candidates);
    stats.checkMs=elapsed();
    stats.checked=true;
    size_t differing=0;
    for(size_t i=0;i<live.size();++i) {
      const auto fields=PlacedCensusCache::differences(verdicts[i],live[i]);
      if(fields.empty())
        continue;
      ++differing;
      // One short line per field: Tempest truncates a log line at 255 bytes.
      Tempest::Log::e("placed item census check: index=",i," zen=",placedItems[i].zenId," visual=",placedItems[i].visual,
                      " differing_fields=",fields.size());
      for(const auto& field:fields)
        Tempest::Log::e("placed item census check: index=",i," ",field.field," cached=",field.a," live=",field.b);
      }
    if(differing>0) {
      Tempest::Log::e("placed item census check: FAILED, ",differing," of ",live.size()," items differ");
      std::abort();
      }
    Tempest::Log::i("placed item census check: passed, ",live.size()," items identical");
    }
  return verdicts;
  }

void WorldObjects::finalizePlacedItems() {
  LoadProbe::Startup::Scope probe(LoadProbe::Startup::Other,true,"placed-items");
  const auto started=std::chrono::steady_clock::now();
  std::vector<DynamicWorld::PlacedItemCandidate> candidates;
  candidates.reserve(placedItems.size());
  // Candidates carry the inputs of their bodies; the bodies themselves are
  // created only if the census runs live (see placedCensusVerdicts).
  for(auto& source:placedItems) {
    LoadProbe::Startup::Scope prepareProbe(LoadProbe::Startup::PhysicsPrepare,false,"placed-items");
    auto& item=*source.item;
    candidates.push_back({&item.physic,item.isMission(),source.visual,source.zenId,source.instance,
                          item.physicsProto(),item.transform(),uint32_t(item.handle().material)});
    }
  bool bodies=false;
  const auto verdicts=placedCensusVerdicts(candidates,bodies);
  size_t allowed=0;
  for(size_t i=0;i<placedItems.size();++i) {
    auto& source=placedItems[i];
    source.validation=verdicts[i];
    source.item->placedAllowed=source.validation.enabled;
    allowed+=source.validation.enabled;
    if(bodies) {
      LoadProbe::Startup::Scope removeProbe(LoadProbe::Startup::PhysicsRemove,false,"placed-items");
      source.item->setPhysicsDisable();
      }
    }
  if(!bodies) {
    // Cache hit: no temporary body ever existed. Jolt still hands out the
    // body IDs the live path would leave behind (one per candidate with a
    // mesh), so later bodies and their contact order stay the same.
    // Admitted items get their bodies near the hero later; build their hulls
    // now, as the live path does, so proximity creation never builds one in a frame.
    {
    LoadProbe::Startup::Scope removeProbe(LoadProbe::Startup::PhysicsRemove,false,"placed-items");
    owner.physic()->cycleBodyIds(size_t(std::count_if(candidates.begin(),candidates.end(),
                                 [](const DynamicWorld::PlacedItemCandidate& c) { return c.proto!=nullptr; })));
    }
    if(Settings::physicsFlags().itemHulls)
      for(size_t i=0;i<placedItems.size();++i)
        if(placedItems[i].validation.enabled && candidates[i].proto!=nullptr) {
          LoadProbe::Startup::Scope prepareProbe(LoadProbe::Startup::PhysicsPrepare,false,"placed-items");
          owner.physic()->itemHullShape(*candidates[i].proto,placedItems[i].visual);
          }
    owner.invalidateVobIndex();
    }
  placedItemCellsDirty=true;
  placedValidationMs=std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-started).count();
  Tempest::Log::i("placed item geometry: ",placedItems.size()," candidates, ",allowed,
                 " allowed, ",placedValidationMs," ms");
  }

WorldObjects::PhysicsDigest WorldObjects::physicsDigest() const {
  PhysicsDigest result;
  result.native=owner.physic()->bodyDigest();
  Sha256 items;
  for(size_t i=0;i<itemArr.size();++i) {
    const auto& item=*itemArr[i];
    if(!item.isDynamic())
      continue;
    ++result.itemBodies;
    const uint32_t head[5]={uint32_t(i),uint32_t(item.clsId()),item.placedItemZenId(),item.physicsBodyId(),
                            uint32_t(item.physicsSleeping())};
    items.update(head,sizeof(head));
    items.update(item.transform().data(),16*sizeof(float));
    }
  result.items=items.finish();
  return result;
  }

static int64_t packPlacedCell(int32_t cx, int32_t cz) {
  return (int64_t(cx)<<32) | uint32_t(cz);
  }

void WorldObjects::onPlacedItemPhysicsEnabled(Item& item) {
  if(!item.isPlacedItem() || item.inPlacedDynamic)
    return;
  item.inPlacedDynamic = true;
  placedDynamicItems.push_back(&item);
  }

void WorldObjects::onPlacedItemPhysicsDisabled(Item& item) {
  if(!item.inPlacedDynamic)
    return;
  item.inPlacedDynamic = false;
  std::erase(placedDynamicItems,&item);
  placedItemCellsDirty = true;
  }

void WorldObjects::trackUnenabledNonPlacedItem(Item& item) {
  if(item.inUnenabledNonPlaced || !item.inWorldItems || item.isPlacedItem() || item.isDynamic())
    return;
  item.inUnenabledNonPlaced = true;
  unenabledNonPlacedItems.push_back(&item);
  }

void WorldObjects::untrackUnenabledNonPlacedItem(Item& item) {
  if(!item.inUnenabledNonPlaced)
    return;
  item.inUnenabledNonPlaced = false;
  std::erase(unenabledNonPlacedItems,&item);
  }

void WorldObjects::onItemPhysicsDisabled(Item& item) {
  if(item.inWorldItems && !item.isPlacedItem() && !item.isDynamic())
    trackUnenabledNonPlacedItem(item);
  }

void WorldObjects::rebuildPlacedItemCells() {
  constexpr float cellSize = 2200.f;
  placedItemCells.clear();
  for(size_t i=0; i<placedItems.size(); ++i) {
    auto& source = placedItems[i];
    auto* item = source.item;
    if(item==nullptr)
      continue;
    if(!source.validation.enabled) {
      if(item->isDynamic())
        item->setPhysicsDisable();
      continue;
      }
    const auto pos = item->position();
    const int32_t cx = int32_t(std::floor(pos.x/cellSize));
    const int32_t cz = int32_t(std::floor(pos.z/cellSize));
    placedItemCells[packPlacedCell(cx,cz)].push_back({item,pos,uint32_t(i)});
    }
  placedItemCellsDirty = false;
  }

void WorldObjects::tickPlacedItems() {
  placedCreatedThisFrame=0;
  if(!Settings::physicsFlags().placedItems)
    return;
  const auto* hero=owner.player();
  if(hero==nullptr)
    return;
  if(placedItemCellsDirty)
    rebuildPlacedItemCells();
  constexpr float cellSize=2200.f;
  constexpr float enterSquared=2000.f*2000.f, leaveSquared=2200.f*2200.f;
  constexpr size_t creationBudget=4;
  const auto heroPos=owner.physicsFocus();
  for(size_t i=placedDynamicItems.size(); i-->0;) {
    auto* item=placedDynamicItems[i];
    if(!item->isDynamic()) {
      item->inPlacedDynamic=false;
      placedDynamicItems.erase(placedDynamicItems.begin()+ptrdiff_t(i));
      continue;
      }
    if(!item->placedAllowed) {
      item->setPhysicsDisable();
      continue;
      }
    const float distance=(item->position()-heroPos).quadLength();
    // The proximity pass retires native sleepers. A suspended placement
    // already has no native body and still owns the state for its return.
    if(distance>leaveSquared && item->physicsBodyId()!=uint32_t(-1) && item->physicsSleeping())
      item->setPhysicsDisable();
    }
  if(placedItemCellsDirty)
    rebuildPlacedItemCells();
  placedWakeScratch.clear();
  const int32_t hcx=int32_t(std::floor(heroPos.x/cellSize));
  const int32_t hcz=int32_t(std::floor(heroPos.z/cellSize));
  for(int32_t dx=-1; dx<=1; ++dx)
    for(int32_t dz=-1; dz<=1; ++dz) {
      const auto it=placedItemCells.find(packPlacedCell(hcx+dx,hcz+dz));
      if(it==placedItemCells.end())
        continue;
      for(const auto& entry:it->second) {
        if((entry.pos-heroPos).quadLength()<enterSquared && !entry.item->isDynamic())
          placedWakeScratch.emplace_back(entry.order,entry.item);
        }
      }
  if(placedWakeScratch.size()>1)
    std::sort(placedWakeScratch.begin(),placedWakeScratch.end(),
              [](const auto& a, const auto& b) { return a.first<b.first; });
  for(const auto& [order,item]:placedWakeScratch) {
    (void)order;
    if(placedCreatedThisFrame>=creationBudget)
      break;
    placedCreatedThisFrame+=item->wakePhysics() ? 1 : 0;
    }
  }

void WorldObjects::savePlacedItems(Serialize& fout) const {
  uint32_t count=0;
  for(const auto& item:itemArr)
    count+=item->isPlacedItem();
  // Even an empty entry distinguishes a new save from a legacy save. Dropped
  // items must not acquire an authored identity merely by landing on its pose.
  fout.setEntry("worlds/",fout.worldName(),"/placed-items");
  fout.write(uint32_t(0x314c4950),uint16_t(1),fout.worldName(),uint32_t(itemArr.size()),count);
  for(size_t i=0;i<itemArr.size();++i)
    if(itemArr[i]->isPlacedItem())
      fout.write(uint32_t(i),itemArr[i]->placedZenId);
  }

namespace {
constexpr uint32_t PlacedItemEmptySlot = uint32_t(-1);
constexpr uint32_t PlacedItemLinkedBit = uint32_t(1u) << 31;

struct PlacedItemLoadEntry final {
  uint32_t zenId = 0;
  uint32_t slot  = PlacedItemEmptySlot;
  };
static_assert(sizeof(PlacedItemLoadEntry) == 8);
}

static uint32_t hashPlacedZenId(uint32_t x) noexcept {
  x ^= x >> 16;
  x *= 0x7feb352du;
  x ^= x >> 15;
  x *= 0x846ca68bu;
  x ^= x >> 16;
  return x;
  }

void WorldObjects::loadPlacedItemsSlow(Serialize& fin) {
  if(placedItemsLoadProbe==nullptr) {
    uint32_t magic=0,total=0,count=0;
    uint16_t schema=0;
    std::string worldName;
    fin.read(magic,schema,worldName,total,count);
    if(magic!=0x314c4950 || schema!=1 || worldName!=fin.worldName() || total!=itemArr.size() || count>total)
      throw std::runtime_error("Invalid placed item save header");
    std::unordered_set<uint32_t> linked;
    uint32_t previous=0;
    for(uint32_t i=0;i<count;++i) {
      uint32_t index=0,zenId=0;
      fin.read(index,zenId);
      if(index>=total || (i>0 && index<=previous) || !linked.insert(zenId).second)
        throw std::runtime_error("Invalid placed item save identity");
      previous=index;
      auto source=std::find_if(placedItems.begin(),placedItems.end(),[&](const PlacedItem& source) {
        return source.zenId==zenId;
        });
      if(source==placedItems.end() || source->instance!=itemArr[index]->clsId())
        throw std::runtime_error("Unknown placed item save identity");
      linkPlacedItem(*source,*itemArr[index]);
      }
    placedItemCellsDirty=true;
    return;
    }

  struct ProbeGuard final {
    PlacedItemsLoadProbe& probe;
    std::chrono::steady_clock::time_point t0 = std::chrono::steady_clock::now();
    uint64_t buildSteps    = 0;
    uint64_t lookupSteps   = 0;
    uint64_t linearVisits  = 0;
    uint64_t indexBuilds   = 0;
    uint64_t indexBytes    = 0;
    uint64_t indexCap      = 0;
    uint64_t linkedBuckets = 0;
    uint64_t linkedNodes   = 0;
    uint64_t linkedBytes   = 0;
    uint64_t buildNs       = 0;
    bool     indexed       = false;

    ~ProbeGuard() {
      const auto ns = std::chrono::duration_cast<std::chrono::nanoseconds>(
          std::chrono::steady_clock::now() - t0).count();
      probe.buildSteps    += buildSteps;
      probe.lookupSteps   += lookupSteps;
      probe.searchSteps   += indexed ? (buildSteps + lookupSteps) : linearVisits;
      probe.indexBuilds   += indexBuilds;
      probe.indexBytes     = std::max(probe.indexBytes, indexBytes);
      probe.indexCap       = std::max(probe.indexCap, indexCap);
      probe.linkedBuckets  = std::max(probe.linkedBuckets, linkedBuckets);
      probe.linkedNodes    = std::max(probe.linkedNodes, linkedNodes);
      probe.linkedBytes    = std::max(probe.linkedBytes, linkedBytes);
      probe.buildNs       += buildNs;
      if(ns>0)
        probe.elapsedNs   += static_cast<uint64_t>(ns);
      }
    } guard{*placedItemsLoadProbe};

  uint32_t magic=0,total=0,count=0;
  uint16_t schema=0;
  std::string worldName;
  fin.read(magic,schema,worldName,total,count);
  if(magic!=0x314c4950 || schema!=1 || worldName!=fin.worldName() || total!=itemArr.size() || count>total)
    throw std::runtime_error("Invalid placed item save header");

  if(placedItemsLoadBypass) {
    std::unordered_set<uint32_t> linked;
    struct LinkedGuard final {
      const std::unordered_set<uint32_t>& set;
      ProbeGuard& out;
      ~LinkedGuard() {
        const uint64_t buckets = static_cast<uint64_t>(set.bucket_count());
        const uint64_t nodes   = static_cast<uint64_t>(set.size());
        out.linkedBuckets = std::max(out.linkedBuckets, buckets);
        out.linkedNodes   = std::max(out.linkedNodes, nodes);
        out.linkedBytes   = std::max(
            out.linkedBytes,
            buckets * uint64_t(sizeof(void*)) +
            nodes * (uint64_t(sizeof(void*)) + uint64_t(sizeof(uint32_t)) + uint64_t(4)));
        }
      } linkedGuard{linked, guard};

    uint32_t previous=0;
    for(uint32_t i=0;i<count;++i) {
      uint32_t index=0,zenId=0;
      fin.read(index,zenId);
      if(index>=total || (i>0 && index<=previous) || !linked.insert(zenId).second)
        throw std::runtime_error("Invalid placed item save identity");
      previous=index;
      auto source=placedItems.end();
      for(auto it=placedItems.begin(); it!=placedItems.end(); ++it) {
        ++guard.linearVisits;
        if(it->zenId==zenId) {
          source=it;
          break;
          }
        }
      if(source==placedItems.end() || source->instance!=itemArr[index]->clsId())
        throw std::runtime_error("Unknown placed item save identity");
      linkPlacedItem(*source,*itemArr[index]);
      }
    placedItemCellsDirty=true;
    return;
    }

  guard.indexed = true;
  if(count==0) {
    placedItemCellsDirty=true;
    return;
    }
  if(placedItems.size()>=size_t(PlacedItemLinkedBit))
    throw std::runtime_error("Too many placed items");

  std::vector<PlacedItemLoadEntry> entries;
  size_t mask = 0;
  if(!placedItems.empty()) {
    const auto buildT0 = std::chrono::steady_clock::now();
    const size_t minCap = std::max<size_t>(16, (placedItems.size() * 3 + 1) / 2);
    const size_t cap    = size_t(1) << std::bit_width(minCap - 1);
    mask = cap - 1;
    entries.resize(cap);
    guard.indexBuilds = 1;
    guard.indexCap    = static_cast<uint64_t>(cap);
    guard.indexBytes  = static_cast<uint64_t>(entries.capacity() * sizeof(PlacedItemLoadEntry));

    for(size_t slot=0; slot<placedItems.size(); ++slot) {
      const uint32_t zenId = placedItems[slot].zenId;
      size_t pos = static_cast<size_t>(hashPlacedZenId(zenId)) & mask;
      for(;;) {
        ++guard.buildSteps;
        auto& e = entries[pos];
        if(e.slot==PlacedItemEmptySlot) {
          e = PlacedItemLoadEntry{zenId, static_cast<uint32_t>(slot)};
          break;
          }
        if(e.zenId==zenId)
          break;
        pos = (pos + 1) & mask;
        }
      }
    const auto buildEndNs = std::chrono::duration_cast<std::chrono::nanoseconds>(
        std::chrono::steady_clock::now() - buildT0).count();
    if(buildEndNs>0)
      guard.buildNs = static_cast<uint64_t>(buildEndNs);
    }

  uint32_t previous=0;
  for(uint32_t i=0; i<count; ++i) {
    uint32_t index=0, zenId=0;
    fin.read(index, zenId);
    if(index>=total || (i>0 && index<=previous))
      throw std::runtime_error("Invalid placed item save identity");
    previous = index;
    if(entries.empty())
      throw std::runtime_error("Unknown placed item save identity");
    size_t pos = static_cast<size_t>(hashPlacedZenId(zenId)) & mask;
    for(;;) {
      ++guard.lookupSteps;
      auto& e = entries[pos];
      if(e.slot==PlacedItemEmptySlot)
        throw std::runtime_error("Unknown placed item save identity");
      if(e.zenId==zenId) {
        if((e.slot & PlacedItemLinkedBit)!=0)
          throw std::runtime_error("Invalid placed item save identity");
        e.slot |= PlacedItemLinkedBit;
        const uint32_t slot = e.slot & ~PlacedItemLinkedBit;
        auto& source = placedItems[slot];
        if(source.instance!=itemArr[index]->clsId())
          throw std::runtime_error("Unknown placed item save identity");
        linkPlacedItem(source, *itemArr[index]);
        break;
        }
      pos = (pos + 1) & mask;
      }
    }
  placedItemCellsDirty=true;
  }

void WorldObjects::loadPlacedItems(Serialize& fin) {
  if(!fin.setEntry("worlds/",fin.worldName(),"/placed-items")) {
    // Legacy saves have no identity. Only an unchanged instance at its exact
    // authored pose can be linked; every other item keeps its legacy physics.
    const auto samePose=[](const PlacedItem& source, const Item& item) {
      const auto& matrix=item.localTransform();
      if(!PhysicsSave::validTransform(matrix))
        return false;
      if(const auto* box=item.bBox()) {
        for(unsigned i=0;i<8;++i) {
          Vec3 original(box[(i&1)!=0].x,box[(i&2)!=0].y,box[(i&4)!=0].z);
          auto saved=original;
          source.origin.project(original);
          matrix.project(saved);
          if((original-saved).quadLength()>.01f*.01f)
            return false;
          }
        return true;
        }
      for(size_t i=0;i<16;++i)
        if((i<12 || i>14) && std::abs(source.origin.data()[i]-matrix.data()[i])>1.e-6f)
          return false;
      const Vec3 distance(source.origin.at(3,0)-matrix.at(3,0),source.origin.at(3,1)-matrix.at(3,1),
                          source.origin.at(3,2)-matrix.at(3,2));
      return distance.quadLength()<=.01f*.01f;
      };
    for(auto& item:itemArr)
      for(auto& source:placedItems)
        if(source.item==nullptr && source.instance==item->clsId() &&
           samePose(source,*item)) {
          linkPlacedItem(source,*item);
          break;
          }
    return;
    }
  if(placedItemsLoadProbe!=nullptr || placedItemsLoadBypass) {
    loadPlacedItemsSlow(fin);
    return;
    }
  uint32_t magic=0,total=0,count=0;
  uint16_t schema=0;
  std::string worldName;
  fin.read(magic,schema,worldName,total,count);
  if(magic!=0x314c4950 || schema!=1 || worldName!=fin.worldName() || total!=itemArr.size() || count>total)
    throw std::runtime_error("Invalid placed item save header");
  if(count==0) {
    placedItemCellsDirty=true;
    return;
    }
  if(placedItems.size()>=size_t(PlacedItemLinkedBit))
    throw std::runtime_error("Too many placed items");

  std::vector<PlacedItemLoadEntry> entries;
  size_t mask = 0;
  if(!placedItems.empty()) {
    const size_t minCap = std::max<size_t>(16, (placedItems.size() * 3 + 1) / 2);
    const size_t cap    = size_t(1) << std::bit_width(minCap - 1);
    mask = cap - 1;
    entries.resize(cap);
    for(size_t slot=0; slot<placedItems.size(); ++slot) {
      const uint32_t zenId = placedItems[slot].zenId;
      size_t pos = static_cast<size_t>(hashPlacedZenId(zenId)) & mask;
      for(;;) {
        auto& e = entries[pos];
        if(e.slot==PlacedItemEmptySlot) {
          e = PlacedItemLoadEntry{zenId, static_cast<uint32_t>(slot)};
          break;
          }
        if(e.zenId==zenId)
          break;
        pos = (pos + 1) & mask;
        }
      }
    }

  uint32_t previous=0;
  for(uint32_t i=0;i<count;++i) {
    uint32_t index=0,zenId=0;
    fin.read(index,zenId);
    if(index>=total || (i>0 && index<=previous))
      throw std::runtime_error("Invalid placed item save identity");
    previous=index;
    if(entries.empty())
      throw std::runtime_error("Unknown placed item save identity");
    size_t pos = static_cast<size_t>(hashPlacedZenId(zenId)) & mask;
    for(;;) {
      auto& e = entries[pos];
      if(e.slot==PlacedItemEmptySlot)
        throw std::runtime_error("Unknown placed item save identity");
      if(e.zenId==zenId) {
        if((e.slot & PlacedItemLinkedBit)!=0)
          throw std::runtime_error("Invalid placed item save identity");
        e.slot |= PlacedItemLinkedBit;
        const uint32_t slot = e.slot & ~PlacedItemLinkedBit;
        auto& source = placedItems[slot];
        if(source.instance!=itemArr[index]->clsId())
          throw std::runtime_error("Unknown placed item save identity");
        linkPlacedItem(source,*itemArr[index]);
        break;
        }
      pos = (pos + 1) & mask;
      }
    }
  placedItemCellsDirty=true;
  }

// Keep the training/arena dependencies in this translation unit, as for the animation tail.
bool WorldObjects::keepsFullSimulation(const Npc& npc) {
  return SimHooks::navDemosFullSimulation(npc) || SimHooks::arenaIsActor(npc);
  }

bool WorldObjects::npcSimulationFixtureActive() {
  return SimHooks::navDemosHasFullSimulationActors() || SimHooks::arenaEnabled();
  }

bool WorldObjects::isFrozenWorld() {
  return SimHooks::arenaFrozenWorld();
  }

bool WorldObjects::keepsNearPolicy(const Npc& npc) {
  return SimHooks::navDemosFullSimulation(npc);
  }

void WorldObjects::tick(uint64_t dt, uint64_t dtPlayer) {
  owner.prepareSocietyTick(dt);
  updateSimTiers(true);
  reservations.tick();
  const auto& logic = NpcLogicAudit::stats();
  const uint64_t logicBefore[] = {logic.ticks,logic.bodyMismatch,logic.weaponMismatch,
                                 logic.early,logic.late,logic.events,logic.eventMismatch,
                                 logic.waitEarly,logic.waitLate,logic.reanchoredCount(),logic.bodySamples,logic.weaponSamples};
  tickPlacedItems();
  auto passive=std::move(sndPerc);
  sndPerc.clear();

  auto       camera  = GameServices::inst().camera();
  const bool freeCam = (camera!=nullptr && camera->isFree());
  const auto pl      = owner.player();
  // Body training with a frozen world: other NPCs (but the hero) and interactive objects stand still.
  const bool frozen  = SimHooks::arenaFrozenWorld();
  tickFarFights(frozen);
  tickNpcs(dt,dtPlayer,pl,freeCam,frozen);
  FrameProfile::add(FrameProfile::Amount::NpcLogicSamples,logic.ticks-logicBefore[0]);
  FrameProfile::add(FrameProfile::Amount::NpcLogicBodyMismatch,logic.bodyMismatch-logicBefore[1]);
  FrameProfile::add(FrameProfile::Amount::NpcLogicWeaponMismatch,logic.weaponMismatch-logicBefore[2]);
  FrameProfile::add(FrameProfile::Amount::NpcLogicEarly,logic.early-logicBefore[3]);
  FrameProfile::add(FrameProfile::Amount::NpcLogicLate,logic.late-logicBefore[4]);
  FrameProfile::add(FrameProfile::Amount::NpcLogicEvents,logic.events-logicBefore[5]);
  FrameProfile::add(FrameProfile::Amount::NpcLogicEventMismatch,logic.eventMismatch-logicBefore[6]);
  FrameProfile::add(FrameProfile::Amount::NpcLogicWaitEarly,logic.waitEarly-logicBefore[7]);
  FrameProfile::add(FrameProfile::Amount::NpcLogicWaitLate,logic.waitLate-logicBefore[8]);
  FrameProfile::add(FrameProfile::Amount::NpcLogicReanchored,logic.reanchoredCount()-logicBefore[9]);
  FrameProfile::add(FrameProfile::Amount::NpcLogicBodySamples,logic.bodySamples-logicBefore[10]);
  FrameProfile::add(FrameProfile::Amount::NpcLogicWeaponSamples,logic.weaponSamples-logicBefore[11]);

  tickMobRoutines();
  simScheduler.advanceSim(owner.tickCount());
  simScheduler.advanceGameTime(owner.time().toInt());

  {
  FrameProfile::Scope timing(FrameProfile::Zone::CollisionZones);
  collisionZn.erase(std::remove_if(collisionZn.begin(), collisionZn.end(), [](CollisionZone* b){
    return b==nullptr;
    }), collisionZn.end());

  for(CollisionZone* z:collisionZn)
    z->tick(dt);
  }

  {
  FrameProfile::Scope timing(FrameProfile::Zone::InteractiveTick);
  if(!frozen) {
    bool added = false;
    if(hasPendingWakeTick.load(std::memory_order_acquire)) {
      std::lock_guard guard(interactiveWakeLock);
      if(!pendingWakeTick.empty()) {
        activeTickInteractives.insert(activeTickInteractives.end(),pendingWakeTick.begin(),pendingWakeTick.end());
        pendingWakeTick.clear();
        added = true;
        }
      hasPendingWakeTick.store(false,std::memory_order_release);
      }
    if(added && activeTickInteractives.size()>1) {
      std::sort(activeTickInteractives.begin(),activeTickInteractives.end(),[](const Interactive* a,const Interactive* b){
        return a->interactiveOrderIndex<b->interactiveOrderIndex;
        });
      }
    uint64_t ticked = 0;
    const size_t n = activeTickInteractives.size();
    for(size_t idx=0; idx<n; ++idx) {
      auto* i = activeTickInteractives[idx];
      if(i->isParked()) {
        i->tick(dt);
        continue;
        }
      ++ticked;
      i->tick(dt);
      }
    size_t write = 0;
    for(size_t idx=0; idx<activeTickInteractives.size(); ++idx) {
      auto* i = activeTickInteractives[idx];
      if(i->isParked()) {
        i->inActiveTick.store(false,std::memory_order_release);
        if(!i->isParked() && !i->inActiveTick.exchange(true,std::memory_order_acq_rel))
          activeTickInteractives[write++] = i;
        continue;
        }
      activeTickInteractives[write++] = i;
      }
    activeTickInteractives.resize(write);
    const uint64_t parked = interactiveObj.size()>ticked ? uint64_t(interactiveObj.size())-ticked : 0;
    FrameProfile::add(FrameProfile::Amount::InteractiveParked,parked);
    }
  }

  {
  FrameProfile::Scope timing(FrameProfile::Zone::TriggersTick);
  for(auto i:triggersTk)
    i->tick(dt);

  tickTriggers(dt);
  }

  if(npcPhysicsFocus && !frozen)
    for(auto& b:bullets)
      if(!b.isFinished())
        b.updateStreaming(*npcPhysicsFocus,dt);
  bullets.remove_if([](Bullet& b){
    return b.isFinished();
    });

  for(size_t i=0; i<effects.size();) {
    if(effects[i].timeUntil<owner.tickCount()) {
      effects[i].eff.setActive(false);
      effects[i] = std::move(effects.back());
      effects.pop_back();
      } else {
      effects[i].eff.tick(dt);
      ++i;
      }
    }

  const auto cpos = camera!=nullptr ? camera->originLwc() : Vec3();
  updateNpcPolicies(pl,pl!=nullptr ? pl->position() : cpos);
  { FrameProfile::Scope timing(FrameProfile::Zone::NpcTickNear); tickNear(dt); }

  if(pl==nullptr)
    return;

  FrameProfile::Scope perception(FrameProfile::Zone::NpcPerception);
  for(auto& ptr:npcNear) {
    Npc& i = *ptr;
    if(i.isPlayer() || i.isDead())
      continue;

    const uint64_t percNextTime = i.percNextTime();
    if(percNextTime<=owner.tickCount()) {
      i.perceptionProcess(*pl);
      }

    if(i.processPolicy()==NpcProcessPolicy::AiNormal) {
      for(auto& r:passive)
        passivePerceptionProcess(r, *ptr, *pl);
      }
    }
  for(auto& r:passive)
    if(r.deed!=nullptr)
      GameHost::inst().emitHeroDeed(*r.deed);
  }

static uint64_t hashNpcPtr(const Npc* ptr) noexcept {
  uint64_t x = static_cast<uint64_t>(reinterpret_cast<uintptr_t>(ptr));
  x ^= x >> 33;
  x *= 0xff51afd7ed558ccdULL;
  x ^= x >> 33;
  x *= 0xc4ceb9fe1a85ec53ULL;
  x ^= x >> 33;
  return x;
  }

static size_t nextSaveNpcIndexCap(size_t n) noexcept {
  const size_t minCap = std::max<size_t>(16, (n * 3 + 1) / 2);
  return size_t(1) << std::bit_width(minCap - 1);
  }

void WorldObjects::SaveNpcIndex::invalidate() noexcept {
  built = false;
  entries.clear();
  mask = 0;
  }

void WorldObjects::SaveNpcIndex::build(const WorldObjects& wo) {
  const bool probed = (wo.npcIdProbe!=nullptr);
  const auto t0 = probed ? std::chrono::steady_clock::now()
                         : std::chrono::steady_clock::time_point{};

  const size_t n   = wo.npcArr.size();
  const size_t cap = nextSaveNpcIndexCap(n);
  mask = cap - 1;
  entries.assign(cap, Entry{});

  for(size_t i=0; i<n; ++i) {
    const Npc* p = wo.npcArr[i].get();
    if(p==nullptr)
      continue;
    size_t pos = static_cast<size_t>(hashNpcPtr(p)) & mask;
    while(entries[pos].ptr!=nullptr)
      pos = (pos + 1) & mask;
    entries[pos] = Entry{p, static_cast<uint32_t>(i)};
    }
  built = true;

  if(probed) {
    const auto ns = std::chrono::duration_cast<std::chrono::nanoseconds>(
        std::chrono::steady_clock::now() - t0).count();
    ++wo.npcIdProbe->indexBuilds;
    if(ns>0)
      wo.npcIdProbe->indexBuildNs += static_cast<uint64_t>(ns);
    wo.npcIdProbe->indexBytes = std::max(
        wo.npcIdProbe->indexBytes,
        static_cast<uint64_t>(entries.capacity() * sizeof(Entry)));
    wo.npcIdProbe->indexCapacity = std::max(
        wo.npcIdProbe->indexCapacity,
        static_cast<uint64_t>(entries.size()));
    }
  }

uint32_t WorldObjects::SaveNpcIndex::lookup(const WorldObjects& wo, const Npc* ptr) {
  if(wo.npcArr.size()<=SmallSaveThreshold) {
    for(size_t i=0; i<wo.npcArr.size(); ++i)
      if(wo.npcArr[i].get()==ptr)
        return static_cast<uint32_t>(i);
    return uint32_t(-1);
    }
  if(!built)
    build(wo);
  size_t pos = static_cast<size_t>(hashNpcPtr(ptr)) & mask;
  for(;;) {
    const Entry& e = entries[pos];
    if(e.ptr==ptr)
      return e.slot;
    if(e.ptr==nullptr)
      return uint32_t(-1);
    pos = (pos + 1) & mask;
    }
  }

uint32_t WorldObjects::SaveNpcIndex::lookupProbed(const WorldObjects& wo, const Npc* ptr, uint64_t& visited) {
  if(wo.npcArr.size()<=SmallSaveThreshold) {
    for(size_t i=0; i<wo.npcArr.size(); ++i) {
      ++visited;
      if(wo.npcArr[i].get()==ptr)
        return static_cast<uint32_t>(i);
      }
    return uint32_t(-1);
    }
  if(!built)
    build(wo);
  size_t pos = static_cast<size_t>(hashNpcPtr(ptr)) & mask;
  for(;;) {
    ++visited;
    const Entry& e = entries[pos];
    if(e.ptr==ptr)
      return e.slot;
    if(e.ptr==nullptr)
      return uint32_t(-1);
    pos = (pos + 1) & mask;
    }
  }

WorldObjects::SaveNpcIndexScope::SaveNpcIndexScope(const WorldObjects& wo) noexcept
  : owner(wo) {
  if(owner.activeSaveNpcIndex==nullptr && !owner.saveNpcIndexBypass) {
    owner.activeSaveNpcIndex = &storage;
    owns = true;
    }
  }

WorldObjects::SaveNpcIndexScope::~SaveNpcIndexScope() noexcept {
  if(owns && owner.activeSaveNpcIndex==&storage)
    owner.activeSaveNpcIndex = nullptr;
  }

uint32_t WorldObjects::npcId(const Npc *ptr) const {
  if(npcIdProbe==nullptr) {
    if(ptr==nullptr)
      return uint32_t(-1);
    if(activeSaveNpcIndex!=nullptr)
      return activeSaveNpcIndex->lookup(*this,ptr);
    for(size_t i=0;i<npcArr.size();++i)
      if(npcArr[i].get()==ptr)
        return static_cast<uint32_t>(i);
    return uint32_t(-1);
    }

  const auto t0 = std::chrono::steady_clock::now();
  ++npcIdProbe->calls;
  uint32_t ret = uint32_t(-1);
  if(ptr!=nullptr) {
    uint64_t visited = 0;
    if(activeSaveNpcIndex!=nullptr) {
      ret = activeSaveNpcIndex->lookupProbed(*this,ptr,visited);
      } else {
      for(size_t i=0;i<npcArr.size();++i) {
        ++visited;
        if(npcArr[i].get()==ptr) {
          ret = static_cast<uint32_t>(i);
          break;
          }
        }
      }
    npcIdProbe->visited += visited;
    }
  if(npcIdProbe->recordedIds!=nullptr)
    npcIdProbe->recordedIds->push_back(ret);
  const auto ns = std::chrono::duration_cast<std::chrono::nanoseconds>(
      std::chrono::steady_clock::now() - t0).count();
  if(ns>0)
    npcIdProbe->elapsedNs += static_cast<uint64_t>(ns);
  return ret;
  }

void WorldObjects::registerNpcEntity(Npc& npc) {
  if(!npc.entityId().valid())
    npc.setEntityId(owner.allocEntityId()); else
    owner.observeEntityId(npc.entityId());
  npcByEntityId[npc.entityId().raw] = &npc;
  }

void WorldObjects::unregisterNpcEntity(const Npc& npc) {
  if(!npc.entityId().valid())
    return;
  auto it = npcByEntityId.find(npc.entityId().raw);
  if(it!=npcByEntityId.end() && it->second==&npc)
    npcByEntityId.erase(it);
  }

void WorldObjects::registerInteractiveEntity(Interactive& obj) {
  if(!obj.entityId().valid())
    obj.setEntityId(owner.allocEntityId()); else
    owner.observeEntityId(obj.entityId());
  mobsiByEntityId[obj.entityId().raw] = &obj;
  }

void WorldObjects::registerItemEntity(Item& item) {
  if(!item.entityId().valid())
    item.setEntityId(owner.allocEntityId()); else
    owner.observeEntityId(item.entityId());
  itemByEntityId[item.entityId().raw] = &item;
  }

void WorldObjects::unregisterItemEntity(const Item& item) {
  if(!item.entityId().valid())
    return;
  auto it = itemByEntityId.find(item.entityId().raw);
  if(it!=itemByEntityId.end() && it->second==&item)
    itemByEntityId.erase(it);
  }

Npc* WorldObjects::findNpcByEntityId(modkit::EntityId id) const {
  if(!id.valid())
    return nullptr;
  auto it = npcByEntityId.find(id.raw);
  return it==npcByEntityId.end() ? nullptr : it->second;
  }

Interactive* WorldObjects::findInteractiveByEntityId(modkit::EntityId id) const {
  if(!id.valid())
    return nullptr;
  auto it = mobsiByEntityId.find(id.raw);
  return it==mobsiByEntityId.end() ? nullptr : it->second;
  }

Item* WorldObjects::findItemByEntityId(modkit::EntityId id) const {
  if(!id.valid())
    return nullptr;
  auto it = itemByEntityId.find(id.raw);
  return it==itemByEntityId.end() ? nullptr : it->second;
  }

void WorldObjects::saveEntityIds(Serialize& fout) const {
  static constexpr uint32_t Magic  = 0x31444945u; // "EID1"
  static constexpr uint16_t Schema = 1;
  fout.setEntry("worlds/",fout.worldName(),"/entity-ids");
  fout.write(Magic,Schema);
  fout.write(uint32_t(npcArr.size()));
  for(const auto& n:npcArr)
    fout.write(n->entityId().raw);
  fout.write(uint32_t(npcInvalid.size()));
  for(const auto& n:npcInvalid)
    fout.write(n->entityId().raw);
  fout.write(uint32_t(itemArr.size()));
  for(const auto& it:itemArr)
    fout.write(it->entityId().raw);
  fout.write(uint32_t(interactiveObj.size()));
  for(const auto* m:interactiveObj)
    fout.write(m->zenId(),m->entityId().raw);
  }

void WorldObjects::loadEntityIds(Serialize& fin) {
  npcByEntityId.clear();
  itemByEntityId.clear();
  mobsiByEntityId.clear();

  for(auto& n:npcArr)
    n->setEntityId({});
  for(auto& n:npcInvalid)
    n->setEntityId({});
  for(auto& it:itemArr)
    it->setEntityId({});

  if(fin.setEntry("worlds/",fin.worldName(),"/entity-ids")) {
    try {
      static constexpr uint32_t Magic  = 0x31444945u; // "EID1"
      static constexpr uint16_t Schema = 1;
      uint32_t magic  = 0;
      uint16_t schema = 0;
      fin.read(magic,schema);
      if(magic==Magic && schema==Schema) {
        uint32_t nCnt = 0;
        fin.read(nCnt);
        std::vector<uint64_t> nIds(nCnt);
        for(auto& id:nIds)
          fin.read(id);

        uint32_t invCnt = 0;
        fin.read(invCnt);
        std::vector<uint64_t> invIds(invCnt);
        for(auto& id:invIds)
          fin.read(id);

        uint32_t itmCnt = 0;
        fin.read(itmCnt);
        std::vector<uint64_t> itmIds(itmCnt);
        for(auto& id:itmIds)
          fin.read(id);

        uint32_t mobCnt = 0;
        fin.read(mobCnt);
        std::vector<std::pair<uint32_t,uint64_t>> mobIds(mobCnt);
        for(auto& [zen,id]:mobIds)
          fin.read(zen,id);

        if(nIds.size()==npcArr.size()) {
          for(size_t i=0; i<npcArr.size(); ++i)
            if(nIds[i]!=0)
              npcArr[i]->setEntityId(modkit::EntityId{nIds[i]});
          }
        if(invIds.size()==npcInvalid.size()) {
          for(size_t i=0; i<npcInvalid.size(); ++i)
            if(invIds[i]!=0)
              npcInvalid[i]->setEntityId(modkit::EntityId{invIds[i]});
          }
        if(itmIds.size()==itemArr.size()) {
          for(size_t i=0; i<itemArr.size(); ++i)
            if(itmIds[i]!=0)
              itemArr[i]->setEntityId(modkit::EntityId{itmIds[i]});
          }

        bool matchedByOrder = (mobIds.size()==interactiveObj.size());
        if(matchedByOrder) {
          size_t idx = 0;
          for(const auto* m:interactiveObj) {
            if(m->zenId()!=mobIds[idx++].first) {
              matchedByOrder = false;
              break;
              }
            }
          }
        if(matchedByOrder) {
          size_t idx = 0;
          for(auto* m:interactiveObj) {
            const uint64_t savedId = mobIds[idx++].second;
            if(savedId!=0)
              m->setEntityId(modkit::EntityId{savedId});
            }
          } else {
          std::unordered_map<uint32_t,uint64_t> byZen;
          byZen.reserve(mobIds.size());
          for(const auto& [zen,id]:mobIds)
            if(zen!=0 && id!=0)
              byZen.emplace(zen,id);
          for(auto* m:interactiveObj) {
            auto it = byZen.find(m->zenId());
            if(it!=byZen.end())
              m->setEntityId(modkit::EntityId{it->second});
            }
          }
        }
      }
    catch(const std::exception& e) {
      Log::e("world entity-ids load: ",e.what());
      }
    }

  for(auto& n:npcArr)
    registerNpcEntity(*n);
  for(auto& n:npcInvalid)
    registerNpcEntity(*n);
  for(auto& it:itemArr)
    registerItemEntity(*it);
  for(auto* m:interactiveObj)
    registerInteractiveEntity(*m);
  }

Npc* WorldObjects::addNpc(size_t npcInstance, std::string_view at) {
  LoadProbe::Startup::Scope startupProbe(LoadProbe::Startup::Npc);
  LoadProbe::Startup::Scope::bytes(LoadProbe::Startup::Npc,sizeof(Npc));
  Npc* npc = new Npc(owner,npcInstance,at);
  if(auto pos = npc->currentTaPoint()) {
    if(pos->isLocked()) {
      auto p = owner.findNextPoint(*pos);
      if(p!=nullptr)
        pos = p;
      }
    npc->setPosition  (pos->position() );
    npc->setDirection (pos->direction());
    npc->attachToPoint(pos);
    npc->updateTransform();
    owner.rules().invokeRefreshAtInsert(*npc);
    invalidateNpcOrder();
    npc->inNpcArr = true;
    npc->npcOrderSeq = nextNpcOrderSeq++;
    npcArr.emplace_back(npc);
    npc->syncWorldItemRefTracking();
    if(npc->hasDeferredAnimation())
      applyDeferredAnimationState(*npc);
    } else {
    const auto sym = owner.rules().symbolName(npcInstance);
    Log::e("addNpc: ", npcInstance, " (", (sym.empty() ? std::string_view("nullptr") : sym ), ") has invalid spawnpoint (", at, ")");
    auto& point = owner.deadPoint();
    npc->attachToPoint(nullptr);
    npc->setPosition(point.position());
    npc->updateTransform();
    npc->suspendLogicalBodyState();
    npcInvalid.emplace_back(npc);
    }

  registerNpcEntity(*npc);
  return npc;
  }

Npc* WorldObjects::addNpc(size_t npcInstance, const Vec3& pos) {
  LoadProbe::Startup::Scope startupProbe(LoadProbe::Startup::Npc);
  LoadProbe::Startup::Scope::bytes(LoadProbe::Startup::Npc,sizeof(Npc));
  auto point = owner.findWayPoint(pos);
  if(point==nullptr) {
    point = owner.findFreePoint(pos, "");
    }

  auto pstr  = point==nullptr ? "" : point->name; // vanilla assign some point to all npc's
  Npc* npc   = new Npc(owner,npcInstance,pstr);
  npc->setPosition  (pos.x,pos.y,pos.z);
  npc->updateTransform();
  owner.rules().invokeRefreshAtInsert(*npc);

  invalidateNpcOrder();
  npc->inNpcArr = true;
  npc->npcOrderSeq = nextNpcOrderSeq++;
  npcArr.emplace_back(npc);
  npc->syncWorldItemRefTracking();
  if(npc->hasDeferredAnimation())
    applyDeferredAnimationState(*npc);
  registerNpcEntity(*npc);
  return npc;
  }

Npc* WorldObjects::insertPlayer(std::unique_ptr<Npc> &&npc, std::string_view at) {
  auto pos = owner.findPoint(at);
  if(pos==nullptr) {
    Log::e("insertPlayer: invalid waypoint, using fallback");
    // freemine.zen
    pos = &owner.startPoint();
    }

  if(pos->isLocked()) {
    auto p = owner.findNextPoint(*pos);
    if(p)
      pos=p;
    }
  npc->setPosition  (pos->groundPos  );
  npc->setDirection (pos->direction());
  npc->attachToPoint(pos);
  npc->updateTransform();
  invalidateNpcOrder();
  npc->inNpcArr = true;
  npc->npcOrderSeq = nextNpcOrderSeq++;
  npcArr.emplace_back(std::move(npc));
  Npc* raw = npcArr.back().get();
  raw->syncWorldItemRefTracking();
  if(raw->hasDeferredAnimation())
    applyDeferredAnimationState(*raw);
  registerNpcEntity(*raw);
  return raw;
  }

std::unique_ptr<Npc> WorldObjects::takeNpc(const Npc* ptr) {
  for(size_t i=0; i<npcArr.size(); ++i){
    auto& npc=*npcArr[i];
    if(&npc==ptr){
      if(auto* district=owner.residentDistrict())
        district->forget(npc);
      npc.wakeSociety();
      npc.suspendRagdoll();
      npc.simTick().pending = npc.pendingSimTick();
      npc.simTick().idleParked = false;
      npc.inNpcCellMembers = false;
      npc.cellDeferred = false;
      npc.inSocietyPoseDebts = false;
      if(npc.inNpcCombat) {
        npcCombat.erase(&npc);
        npc.inNpcCombat = false;
        }
      npc.inNpcBodyCandidates = false;
      npc.inNpcNearMembers = false;
      npc.npcCellPtr = nullptr;
      npc.npcPassCellChange = false;
      npc.setAnimationLodTargeted(false);
      std::erase(animLodPinned,&npc);
      noteNpcRagdoll(npc,false);
      noteNpcMeleeWindow(npc,false);
      if(heroCache==&npc)
        heroCache = nullptr;
      npc.inNpcArr = false;
      npc.syncWorldItemRefTracking();
      removeDeferredAnimation(npc);
      invalidateNpcOrder();
      auto ret=std::move(npcArr[i]);
      npcArr.erase(npcArr.begin() + int32_t(i));
      unregisterNpcEntity(*ret);
      return ret;
      }
    }
  return nullptr;
  }

void WorldObjects::removeNpc(Npc& npc) {
  if(npc.farOpponent || npc.farAttackers>0)
    stopFarFight(npc);
  if(npc.societySleeping)
    npc.wakeSociety();
  auto ptr = takeNpc(&npc);
  if(ptr==nullptr)
    return;
  npc.stopActivityEvents(ActivityEvents::Interrupted);
  // The removed NPC is kept for dangling references, not destroyed: its object is free for others now.
  npc.setInteraction(nullptr,true);
  npc.endMeleeAiSpecial();
  BodyObservations::forget(&npc);
  auto& point = owner.deadPoint();
  npc.attachToPoint(nullptr);
  npc.setPosition(point.position());
  npc.updateTransform();
  npc.suspendLogicalBodyState();
  npcRemoved.emplace_back(std::move(ptr));
  }

void WorldObjects::tickNear(uint64_t /*dt*/) {
  if(npcNear.empty() || collisionZn.empty())
    return;
  nearNpcBoundsScratch.clear();
  nearNpcBoundsScratch.reserve(npcNear.size());
  Vec3 nearMin( std::numeric_limits<float>::infinity());
  Vec3 nearMax(-std::numeric_limits<float>::infinity());
  for(Npc* i:npcNear) {
    const auto* bbox = i->bBox();
    const auto  cpos = i->centerPosition();
    Vec3 p = cpos;
    Vec3 sz(0);
    if(bbox!=nullptr) {
      sz = (bbox[1]-bbox[0])*0.5f;
      p += (bbox[1]+bbox[0])*0.5f;
      }
    nearNpcBoundsScratch.push_back({i,p,sz});
    nearMin.x = std::min(nearMin.x,p.x-sz.x);
    nearMin.y = std::min(nearMin.y,p.y-sz.y);
    nearMin.z = std::min(nearMin.z,p.z-sz.z);
    nearMax.x = std::max(nearMax.x,p.x+sz.x);
    nearMax.y = std::max(nearMax.y,p.y+sz.y);
    nearMax.z = std::max(nearMax.z,p.z+sz.z);
    }
  const size_t initialZones = collisionZn.size();
  activeNearZonesScratch.clear();
  for(size_t r=0; r<initialZones; ++r) {
    CollisionZone* z = collisionZn[r];
    if(z!=nullptr && z->overlapsAabb(nearMin,nearMax))
      activeNearZonesScratch.push_back(r);
    }
  if(activeNearZonesScratch.empty())
    return;
  for(const auto& nb:nearNpcBoundsScratch) {
    // note collisionZn might be changed by callbacks - need to be careful
    for(const size_t r:activeNearZonesScratch) {
      if(r>=collisionZn.size())
        continue;
      CollisionZone* z = collisionZn[r];
      if(z!=nullptr && z->checkPos(nb.pos,nb.size))
        z->onIntersect(*nb.npc);
      }
    for(size_t r=initialZones; r<collisionZn.size(); ++r) {
      CollisionZone* z = collisionZn[r];
      if(z!=nullptr && z->checkPos(nb.pos,nb.size))
        z->onIntersect(*nb.npc);
      }
    }
  }

void WorldObjects::triggerEvent(const TriggerEvent &e) {
  triggerEvents.push_back(e);
  }

void WorldObjects::tickTriggers(uint64_t /*dt*/) {
  execDelayedEvents();

  auto evt = std::move(triggerEvents);
  triggerEvents.clear();

  for(auto& e:evt)
    owner.execTriggerEvent(e);
  }

void WorldObjects::execDelayedEvents() {
  auto def = std::move(triggersDef);
  triggersDef.clear();
  for(auto i:def) {
    i->processDelayedEvents();
    if(i->hasDelayedEvents())
      triggersDef.push_back(i);
    }
  }

bool WorldObjects::execTriggerEvent(const TriggerEvent& e) {
  bool emitted=false;

  for(auto& i:triggers) {
    auto& t = *i;
    if(t.name()!=e.target)
      continue; // NOTE: trigger name is not unique - more then one trigger can be activated
    t.processEvent(e);
    emitted = true;
    }

  return emitted;
  }

static bool animationProbed(const Npc& npc) {
  // Test-bench probes sample this NPC's solved pose every frame.
  const void* p = &npc;
  return p==Pose::probeNpc || p==Gaze::probeNpc || p==Lean::probeNpc || p==Flinch::probeNpc ||
         p==Aim::probeNpc || p==TalkGestures::probeNpc || p==EyeBlink::probeNpc || p==LipSync::probeNpc;
  }

bool WorldObjects::makeAnimationLodView(AnimationLod::View& view) const {
  const auto* camera = GameHost::inst().sessionCamera(owner.gameSession());
  if(camera==nullptr)
    return false;
  const Tempest::Vec3* sun = nullptr;
  Tempest::Vec3 sunDir;
  if(auto* wview = owner.view()) {
    sunDir = wview->mainLight().dir();
    sun    = &sunDir;
    }
  view.make(camera->viewProj(),camera->originLwc(),sun);
  return true;
  }

bool WorldObjects::mustUpdateAnimation(const Npc& npc, const AnimationLod::View& view, bool allowSettledFurniture) const {
  // NpcProcessPolicy::AiNormal is the hero's 30 m ring: perceptions, living
  // bodies, dialogs and native combat around the hero read the pose there.
  return npc.processPolicy()!=NpcProcessPolicy::AiFar && npc.processPolicy()!=NpcProcessPolicy::AiFar2 ? true :
         npc.animationLodPinned(allowSettledFurniture) || view.nearCamera(npc) || BodyObservations::watched(npc) ||
         SimHooks::arenaIsActor(npc) || SimHooks::navDemosFullSimulation(npc) || animationProbed(npc);
  }

bool WorldObjects::bodyNeedsSimulation(const Npc& npc, const AnimationLod::View& view, bool resting) const {
  // The hero can move before its process-policy ring is refreshed.
  const auto* hero = owner.player();
  if(resting && hero && npc.qDistTo(*hero)<NpcNearPolicyRadius*NpcNearPolicyRadius)
    return true;
  return mustUpdateAnimation(npc,view,resting && npc.settledFurniturePose()) || view.visible(npc);
  }

bool WorldObjects::animationPassSkips(const Npc& npc, const Npc* player, bool skipFar, bool frozen) {
  // Headless body training may skip NPCs beyond the far range (>60 m from the hero)
  // that are not arena actors: nobody sees them, and they are most of the world.
  if(npc.societyPoseSuspended ||
     (skipFar && npc.processPolicy()==NpcProcessPolicy::AiFar2 && !BodyObservations::watched(npc)))
    return true;
  return frozen && &npc!=player && !SimHooks::arenaIsActor(npc);
  }

void WorldObjects::updateAnimation(uint64_t dt) {
  FrameProfile::Scope timing(FrameProfile::Zone::ParallelAnimation);
  static bool doAnim=true;
  if(!doAnim)
    return;
  if(dt==0)
    return;
  static const bool skipFar = [] {
    const char* v = std::getenv("OPENGOTHIC_ANIM_SKIP_FAR");
    return v!=nullptr && v[0]=='1';
    }();
  const bool frozen = SimHooks::arenaFrozenWorld();
  const auto pl     = owner.player();
  const bool persistent = owner.persistentIdleEnabled();
  if(persistent)
    owner.updateSocietyInterest();
  bool animationProbe=FrameProfile::enabled();
  const auto& lodCfg = AnimationLod::config();
  const bool societyAnim = owner.societyAnimationEnabled() && !frozen && !skipFar;
  AnimationLod::View view;
  const bool hasView = (lodCfg.enabled || animationProbe || societyAnim) && makeAnimationLodView(view);
  // Coverage uses the active camera, which can differ from the session's.
  // Keep the projection shared, but sample each actor after its pose update.
  AnimationLod::View coverage;
  const AnimationLod::View* coverageView=nullptr;
  if(AnimCoverage::enabled()) {
    if(auto* gs=GameServices::tryInst(); gs && gs->camera()) {
      coverage.make(gs->camera()->viewProj(),gs->camera()->originLwc(),nullptr);
      coverageView=&coverage;
      }
    }
  const bool lod     = lodCfg.enabled && hasView && !frozen;
  const bool societyLod = societyAnim && hasView;
  const uint32_t rate  = lodCfg.rate;
  const uint64_t gestureLead = 4*rate*dt;
  const uint32_t frame = animationLodFrame++;
  const auto now = owner.tickCount();
  if(lod || societyLod || persistent || Settings::physicsFlags().meleeBladeShadow || Settings::physicsFlags().meleePhysicsHits)
    pinAnimationLodTargets();
  // Animation uses the step before the game-clock multiplier is applied.
  npcAnimationClock += dt;
  societyPoseWakePending = false;
  const bool keepShadow = animationTailKeepsShadow();
  // What the steps after the pass have to do for each NPC (world/animationtail.h); the pass
  // decides it at the end of its work on that NPC, the skipped ones included.
  const bool sparseTail = persistent && !AnimationTail::checking();
  if(persistent)
    refreshSocietyPoseDispatch();
  if(sparseTail) {
    if(tailPlan.size()!=npcArr.size())
      tailPlan.assign(npcArr.size(),0);
    } else {
    tailPlan.assign(npcArr.size(),0);
    }
  tailAnyStep.store(0,std::memory_order_relaxed);
  alignas(64) std::atomic<uint64_t> deferred{0};
  alignas(64) std::atomic<uint64_t> societyDeferred{0};
  FrameProfile::Scope npcPass(FrameProfile::Zone::AnimationNpcPass);
  AnimationLod::beginPass();
  const auto recordPlan = [&](uint8_t& slot, uint8_t value) {
    slot = value;
    if(value!=0 && (tailAnyStep.load(std::memory_order_relaxed)&value)!=value)
      tailAnyStep.fetch_or(value,std::memory_order_relaxed);
    };
  const auto updateNpc = [&](std::unique_ptr<Npc>& i){
    auto& plan = tailPlan[size_t(&i-npcArr.data())];
    plan = 0;
    if(i->farOpponent)
      return;
    if(animationPassSkips(*i,pl,skipFar,frozen)) {
      recordPlan(plan,i->animationTailPlan(true,keepShadow));
      return;
      }
    if(i->restingBodySuspended()) {
      i->deferDistantAnimation(dt,now);
      deferred.fetch_add(1,std::memory_order_relaxed);
      recordPlan(plan,uint8_t(i->animationTailPlan(true,keepShadow) | (i->npcPassCellChange ? AnimationTail::CellChange : 0)));
      return;
      }
    const bool society = societyLod && i->processPolicy()==NpcProcessPolicy::AiFar2 &&
                         !i->needsLayerPoseUpdate() && owner.societyHoldsAnimation(*i,gestureLead);
    // Once Society releases an actor, its next native pose bypasses the cadence gate.
    const bool nativeLod = lod && i.get()!=pl && !i->hasSocietyAnimationDebt();
    const bool deferNative = nativeLod && (frame+AnimationLod::phase(*i))%rate!=0;
    const bool farLod = nativeLod && i->processPolicy()==NpcProcessPolicy::AiFar2;
    const bool outside = (society || deferNative || farLod) && !view.visible(*i);
    const bool furniture = i->interactive()!=nullptr;
    const bool pauseFurniture = outside && farLod && furniture && i->settledFurniturePose() && i->canPauseDistantPose(gestureLead);
    const bool pauseFar = pauseFurniture || (outside && farLod && !deferNative && !furniture && i->canPauseDistantPose(gestureLead));
    if(outside && (society || deferNative || pauseFar) && !mustUpdateAnimation(*i,view,pauseFurniture)) {
      // Outside the frustum and its shadow: the next update applies this dt.
      if(society) {
        i->deferSocietyAnimation(dt);
        societyDeferred.fetch_add(1,std::memory_order_relaxed);
        } else {
        // At a skipped cadence slot the actor was outside earshot, so this
        // sound window would already have expired even without a pose pause.
        if(pauseFar)
          i->deferDistantAnimation(dt,now);
        else
          i->deferAnimation(dt);
        deferred.fetch_add(1,std::memory_order_relaxed);
        }
      // The same bones the shadow loop would pose this body from in place.
      i->prepareMeleeShadowBody();
      recordPlan(plan,uint8_t(i->animationTailPlan(false,keepShadow) | (i->npcPassCellChange ? AnimationTail::CellChange : 0)));
      return;
      }
    if(animationProbe) {
      // Conservative body sphere in world coordinates; no occlusion test.
      const bool visible=view.probeVisible(*i);
      const auto started=std::chrono::steady_clock::now();
      i->updateAnimation(dt,false,coverageView);
      const auto ns=std::chrono::duration_cast<std::chrono::nanoseconds>(std::chrono::steady_clock::now()-started).count();
      FrameProfile::npcAnimation(size_t(i->simTier()),size_t(i->processPolicy()),visible,uint64_t(ns));
      } else {
      i->updateAnimation(dt,false,coverageView);
      }
    // The melee shadow loop below publishes this body unless its bones move first.
    i->prepareMeleeShadowBody();
    recordPlan(plan,uint8_t(i->animationTailPlan(false,keepShadow) | (i->npcPassCellChange ? AnimationTail::CellChange : 0)));
    };
  static const bool meleeBenchActive = [] {
    const char* v = std::getenv("OPENGOTHIC_MELEE_BENCH");
    return v!=nullptr && v[0]!=0 && std::string_view(v)!="0";
    }();
  inAnimPass = true;
  anyPassCellChanges.store(false,std::memory_order_relaxed);
  {
    // Worker animation updates only issue read-only physics queries (ray/navigationRay/landRay/rayStatic);
    // Ragdoll::moveKinematic stages targets locally without mutating Jolt.
    // Use finer grain/step (24/4) than default (64/16): nativePoseIndices has ~400-520 NPCs with
    // heterogeneous cost (heavy full visible rigs vs fast deferred NPCs).
    DynamicWorld::ReadOnlyQueryScope readOnly(meleeBenchActive ? nullptr : owner.physic());
    if(persistent) {
      Workers::parallelFor(nativePoseIndices,[&](size_t i) { updateNpc(npcArr[i]); },24,4);
      } else {
      Workers::parallelFor(npcArr,updateNpc,24,4);
      }
    }
  inAnimPass = false;
  drainDeferredAnimations();
  if(anyPassCellChanges.load(std::memory_order_relaxed)) {
    const auto drainPassCellChange = [&](size_t idx) {
      if(tailPlan[idx]&AnimationTail::CellChange) {
        auto* npc = npcArr[idx].get();
        npc->npcPassCellChange = false;
        if(!npcDispatchDirty && idx<npcSpatial.size())
          npcSpatial.updatePosition(idx,npc->position(),bool(npc->walkInterval));
        npcCellChanges.push_back(npc);
        }
      };
    if(persistent) {
      for(size_t idx:nativePoseIndices)
        drainPassCellChange(idx);
      } else {
      for(size_t idx=0; idx<tailPlan.size(); ++idx)
        drainPassCellChange(idx);
      }
    }
  AnimationLod::endPass();
  npcPass.finish();
  if(lod && hasView) {
    lastAnimPassView    = view;
    lastAnimPassCellSeq = npcCellChangeSeq;
    } else {
    lastAnimPassView.reset();
    }
  const auto deferredBySociety = societyDeferred.load(std::memory_order_relaxed);
  animationLodDeferred = deferred.load(std::memory_order_relaxed)+deferredBySociety;
  FrameProfile::add(FrameProfile::Amount::NpcAnimDeferred,animationLodDeferred);
  if(deferredBySociety!=0)
    FrameProfile::add(FrameProfile::Amount::SocietyAnimDeferred,deferredBySociety);
  updateAnimationTail(dt,pl,skipFar,frozen,sparseTail);
  }

void WorldObjects::catchUpAnimation() {
  if(!farStrikes.empty())
    updateFarFightInterest();
  // Runs after the camera has moved for this frame and before anything is
  // drawn: an NPC the turn has brought into view gets its pose now.
  FrameProfile::add(FrameProfile::Amount::NpcAnimSyncOnRead,AnimationLod::takeSyncs());
  const bool persistent = owner.persistentIdleEnabled();
  const bool hadSocietyWake = societyPoseWakePending;
  const bool catchUp = animationLodDeferred!=0 || hadSocietyWake || societyWalkOwnedCount!=0;
  societyPoseWakePending = false;
  if(!catchUp && !npcBodiesSuspended)
    return;
  FrameProfile::Scope timing(FrameProfile::Zone::NpcAnimationCatchUp);
  AnimationLod::View view;
  if(!makeAnimationLodView(view))
    return;
  const bool postPassCellChanges = npcCellsDirty || npcCellChangeSeq!=lastAnimPassCellSeq;
  if(npcBodiesSuspended) {
    // A camera turn can bring a suspended body into view in the same frame.
    // Restore the collision entry on this thread before the parallel pose pass.
    const auto* hero = owner.player();
    const bool heroChanged = bodyCheckHero!=hero || (hero!=nullptr && hero->position()!=bodyCheckHeroPos);
    const bool needBodyScan = bodyCheckDirty || npcBodyCandidatesDirty || npcDispatchDirty ||
                              postPassCellChanges || heroChanged ||
                              !bodyCheckView || !bodyCheckView->sameView(view) ||
                              BodyObservations::watchedCount()!=0 ||
                              SimHooks::arenaFrozenWorld() || npcSimulationFixtureActive();
    if(needBodyScan) {
      refreshNpcCells();
      if(npcBodyCandidatesDirty || npcDispatchDirty) {
        refreshSocietyDispatch();
        npcBodyCandidatesOrder.assign(npcBodyCandidates.begin(),npcBodyCandidates.end());
        std::sort(npcBodyCandidatesOrder.begin(),npcBodyCandidatesOrder.end(),[](const Npc* a,const Npc* b) {
          return a->societyDispatchIndex<b->societyDispatchIndex;
          });
        npcBodyCandidatesDirty = false;
        }
      bool resumedAny = false;
      for(auto* npc:npcBodyCandidatesOrder)
        if(!npc->farOpponent && npc->bodySuspended() && bodyNeedsSimulation(*npc,view,npc->restingBodySuspended())) {
          npc->resumeBody();
          resumedAny = true;
          }
      bodyCheckView    = view;
      bodyCheckHero    = hero;
      bodyCheckHeroPos = hero!=nullptr ? hero->position() : Tempest::Vec3{};
      bodyCheckDirty   = resumedAny;
      }
    }
  if(!catchUp)
    return;
  if(!hadSocietyWake && societyWalkOwnedCount==0 && !postPassCellChanges &&
     lastAnimPassView && lastAnimPassView->sameView(view) && societyPoseDebts.empty()) {
    FrameProfile::add(FrameProfile::Amount::NpcLatePoseCandidates,cachedLatePoses.size());
    return;
    }
  const auto& candidates = collectLatePoses(view,persistent);
  FrameProfile::add(FrameProfile::Amount::NpcLatePoseCandidates,candidates.size());
  const auto needsPose = [&](const Npc& npc) {
    if(npc.societyWalkOwned())
      return view.visible(npc) || view.nearCamera(npc) || mustUpdateAnimation(npc,view) ||
             !owner.societyHoldsAnimation(npc);
    if(!npc.hasDeferredAnimation())
      return false;
    const bool societyWake = npc.hasSocietyAnimationDebt() &&
                             (npc.needsLayerPoseUpdate() || !owner.societyHoldsAnimation(npc) || mustUpdateAnimation(npc,view));
    return societyWake || view.visible(npc) || view.nearCamera(npc);
    };
#ifndef NDEBUG
  for(const auto& npc:npcArr) {
    if(npc->societyWalkOwned())
      continue;
    if((!persistent || !npc->societyPoseSuspended) && needsPose(*npc))
      assert(std::binary_search(candidates.begin(),candidates.end(),npc.get(),[](const Npc* a,const Npc* b) {
        return a->societyDispatchIndex<b->societyDispatchIndex;
        }));
    }
#endif
  if(candidates.empty())
    return;
  latePoses.clear();
  for(auto* npc:candidates) {
    if(!needsPose(*npc))
      continue;
    if(npc->societyWalkOwned()) {
      npc->wakeSociety();
      if(!needsPose(*npc))
        continue;
      }
    latePoses.push_back(npc);
    }
  if(latePoses.empty())
    return;
  latePosesDirty = true;
  static const bool meleeBenchActive = [] {
    const char* v = std::getenv("OPENGOTHIC_MELEE_BENCH");
    return v!=nullptr && v[0]!=0 && std::string_view(v)!="0";
    }();
  AnimationLod::beginPass();
  inAnimPass = true;
  anyPassCellChanges.store(false,std::memory_order_relaxed);
  {
    DynamicWorld::ReadOnlyQueryScope readOnly(meleeBenchActive ? nullptr : owner.physic());
    Workers::parallelTasks(latePoses,[&](Npc* npc) {
      npc->updateAnimation(0);
      });
    }
  inAnimPass = false;
  drainDeferredAnimations();
  if(anyPassCellChanges.load(std::memory_order_relaxed)) {
    for(auto* npc:latePoses) {
      if(npc->npcPassCellChange) {
        npc->npcPassCellChange = false;
        npcCellChanges.push_back(npc);
        }
      }
    }
  AnimationLod::endPass();
  FrameProfile::add(FrameProfile::Amount::NpcAnimCatchUp,latePoses.size());
  }

void WorldObjects::noteNpcDeferredAnimation(Npc& npc) {
  if(inAnimPass) {
    if(!npc.deferredAnimPendingChange.exchange(true,std::memory_order_acq_rel)) {
      std::lock_guard guard(deferredAnimLock);
      deferredAnimChanges.push_back(&npc);
      }
    return;
    }
  applyDeferredAnimationState(npc);
  }

void WorldObjects::applyDeferredAnimationState(Npc& npc) {
  const bool want = npc.inNpcArr && npc.hasDeferredAnimation();
  const bool have = npc.deferredAnimIdx!=uint32_t(-1);
  if(want==have)
    return;
  if(want) {
    npc.deferredAnimIdx = uint32_t(deferredAnimations.size());
    deferredAnimations.push_back(&npc);
    } else {
    const uint32_t idx = npc.deferredAnimIdx;
    Npc* moved = deferredAnimations.back();
    deferredAnimations[idx] = moved;
    moved->deferredAnimIdx = idx;
    deferredAnimations.pop_back();
    npc.deferredAnimIdx = uint32_t(-1);
    }
  }

void WorldObjects::applyWorldItemRefState(Npc& npc, bool want) {
  const bool have = npc.worldItemRefIdx!=uint32_t(-1);
  if(want==have)
    return;
  if(want) {
    npc.worldItemRefIdx = uint32_t(worldItemRefNpcs.size());
    worldItemRefNpcs.push_back(&npc);
    } else {
    const uint32_t idx = npc.worldItemRefIdx;
    Npc* moved = worldItemRefNpcs.back();
    worldItemRefNpcs[idx] = moved;
    moved->worldItemRefIdx = idx;
    worldItemRefNpcs.pop_back();
    npc.worldItemRefIdx = uint32_t(-1);
    }
  }

void WorldObjects::removeDeferredAnimation(Npc& npc) {
  if(npc.deferredAnimPendingChange.exchange(false,std::memory_order_acq_rel))
    std::erase(deferredAnimChanges,&npc);
  if(npc.deferredAnimIdx!=uint32_t(-1)) {
    const uint32_t idx = npc.deferredAnimIdx;
    Npc* moved = deferredAnimations.back();
    deferredAnimations[idx] = moved;
    moved->deferredAnimIdx = idx;
    deferredAnimations.pop_back();
    npc.deferredAnimIdx = uint32_t(-1);
    }
  }

void WorldObjects::drainDeferredAnimations() {
  if(deferredAnimChanges.empty())
    return;
  for(Npc* npc:deferredAnimChanges) {
    npc->deferredAnimPendingChange.store(false,std::memory_order_relaxed);
    applyDeferredAnimationState(*npc);
    }
  deferredAnimChanges.clear();
  }

void WorldObjects::syncDeferredAnimation() {
  lastDeferredSyncVisitedCount = 0;
  drainDeferredAnimations();
  if(deferredAnimations.empty())
    return;
  if(deferredAnimations.size()>1) {
    std::sort(deferredAnimations.begin(),deferredAnimations.end(),[](const Npc* a,const Npc* b) {
      return a->npcOrderSeq<b->npcOrderSeq;
      });
    }
  deferredSyncScratch.clear();
  deferredSyncScratch.swap(deferredAnimations);
  for(Npc* npc:deferredSyncScratch)
    npc->deferredAnimIdx = uint32_t(-1);
  for(Npc* npc:deferredSyncScratch) {
    if(!npc->inNpcArr || !npc->hasDeferredAnimation())
      continue;
    ++lastDeferredSyncVisitedCount;
    if(deferredSyncOrderProbe!=nullptr)
      deferredSyncOrderProbe->push_back(npc->npcOrderSeq);
    npc->updateAnimation(0);
    if(npc->inNpcArr && npc->hasDeferredAnimation())
      applyDeferredAnimationState(*npc);
    }
  deferredSyncScratch.clear();
  }

bool WorldObjects::isTargeted(Npc& dst) {
  if(!npcPoliciesRebuild) {
    for(auto* npc:npcNear)
      if(isTargetedBy(*npc,dst))
        return true;
    return false;
    }
  for(auto& i:npcArr)
    if(isTargetedBy(*i,dst))
      return true;
  return false;
  }

bool WorldObjects::isTargetedBy(Npc& npc, Npc& dst) {
  if(npc.target()!=&dst)
    return false;
  if(npc.processPolicy()!=NpcProcessPolicy::AiNormal || npc.weaponState()==WeaponState::NoWeapon)
    return false;
  if(!npc.isAttack())
    return false;
  return true;
  }

Npc *WorldObjects::findHero() {
  if(heroCache!=nullptr && heroCache->processPolicy()==NpcProcessPolicy::Player)
    return heroCache;
  heroCache = nullptr;
  for(auto& i:npcArr){
    if(i->processPolicy()==NpcProcessPolicy::Player) {
      heroCache = i.get();
      return heroCache;
      }
    }
  return nullptr;
  }

Npc *WorldObjects::findNpcByInstance(size_t instance, size_t n) {
  if(!npcDispatchDirty && npcSpatial.size()==npcArr.size() && instance<=size_t(uint32_t(-1))) {
    const size_t idx = npcSpatial.findByInstance(uint32_t(instance),n);
    return idx<npcArr.size() ? npcArr[idx].get() : nullptr;
    }
  for(auto& i:npcArr) {
    if(i->instanceSymbol()==instance) {
      if(n==0)
        return i.get();
      --n;
      }
    }
  return nullptr;
  }

Item* WorldObjects::findItemByInstance(size_t instance, size_t n) {
  for(auto& i:itemArr) {
    if(i->clsId()==instance) {
      if(n==0)
        return i.get();
      --n;
      }
    }
  return nullptr;
  }

void WorldObjects::detectNpcNear(const std::function<void(Npc&)>& f) {
  for(auto& i:npcNear)
    if(!i->inTransit())
      f(*i);
  }

void WorldObjects::detectItem(const float x, const float y, const float z,
                              const float r, const std::function<void(Item&)>& f) {
  const Vec3 center(x,y,z);
  const float maxDist=r*r;
  std::vector<Item*> nearby;
  items.find(center,r,[&](Item& item) {
    const auto qDist = (item.position()-center).quadLength();
    if(qDist<maxDist)
      nearby.push_back(&item);
    });
  // Spell callbacks can create bodies and invalidate this same spatial index.
  for(auto* item:nearby)
    f(*item);
  }

void WorldObjects::enableCharacterItems(const Vec3& center, float r, bool skipPlaced) {
  const float maxDist = r*r;
  if(skipPlaced) {
    if(unenabledNonPlacedItems.empty())
      return;
    characterItemsScratch.clear();
    size_t write = 0;
    for(size_t i=0; i<unenabledNonPlacedItems.size(); ++i) {
      auto* item = unenabledNonPlacedItems[i];
      if(!item->inWorldItems || item->isDynamic() || item->isPlacedItem()) {
        item->inUnenabledNonPlaced = false;
        continue;
        }
      unenabledNonPlacedItems[write++] = item;
      if((item->position()-center).quadLength()<maxDist)
        characterItemsScratch.push_back(item);
      }
    unenabledNonPlacedItems.resize(write);
    for(auto* item:characterItemsScratch)
      item->setPhysicsEnable(owner);
    return;
    }
  characterItemsScratch.clear();
  items.findStatic(center,r,[&](Item& item) {
    if(!item.isDynamic() && (item.position()-center).quadLength()<maxDist)
      characterItemsScratch.push_back(&item);
    });
  for(auto* item:characterItemsScratch)
    item->setPhysicsEnable(owner);
  }

void WorldObjects::detectMover(const std::function<void(MoveTrigger&)>& f) {
  for(auto* trigger:triggers)
    if(auto* mover = dynamic_cast<MoveTrigger*>(trigger))
      f(*mover);
  }

void WorldObjects::addTrigger(AbstractTrigger* tg) {
  triggers.emplace_back(tg);
  }

void WorldObjects::enableDefTrigger(AbstractTrigger& t) {
  for(auto& i:triggersDef)
    if(i==&t)
      return;
  triggersDef.push_back(&t);
  }

bool WorldObjects::triggerOnStart(bool firstTime) {
  bool ret = false;
  TriggerEvent evt("","",firstTime ? TriggerEvent::T_StartupFirstTime : TriggerEvent::T_Startup);
  for(auto& i:triggers) {
    if(auto ts = dynamic_cast<TriggerWorldStart*>(i)) {
      ts->processEvent(evt);
      ret = true;
      }
    }
  return ret;
  }

void WorldObjects::enableTicks(AbstractTrigger& t) {
  for(auto& i:triggersTk)
    if(i==&t)
      return;
  triggersTk.push_back(&t);
  }

void WorldObjects::disableTicks(AbstractTrigger& t) {
  for(auto& i:triggersTk)
    if(i==&t) {
      i = triggersTk.back();
      triggersTk.pop_back();
      return;
      }
  }

void WorldObjects::setCurrentCs(CsCamera* cs) {
  currentCsCamera = cs;
  }

CsCamera* WorldObjects::currentCs() const {
  return currentCsCamera;
  }

void WorldObjects::enableCollizionZone(CollisionZone& z) {
  collisionZn.push_back(&z);
  }

void WorldObjects::disableCollizionZone(CollisionZone& z) {
  for(auto& i:collisionZn)
    if(i==&z) {
      i = nullptr;
      return;
      }
  }

void WorldObjects::runEffect(Effect&& ex) {
  ex.setBullet(nullptr,owner);

  EffectState e;
  e.eff       = std::move(ex);
  e.timeUntil = owner.tickCount()+e.eff.effectPrefferedTime();
  effects.push_back(std::move(e));
  }

void WorldObjects::stopEffect(const VisualFx& vfx) {
  for(auto& i:npcArr)
    i->stopEffect(vfx);
  }

Item* WorldObjects::addItem(const asset::VItem& vob) {
  size_t inst = owner.rules().findSymbolIndex(vob.instance);
  Item*  it   = addItem(inst,"");
  if(it==nullptr)
    return nullptr;
  auto m = Tempest::Matrix4x4(vob.rotation.columns[0].x, vob.rotation.columns[1].x, vob.rotation.columns[2].x, vob.position.x,
                              vob.rotation.columns[0].y, vob.rotation.columns[1].y, vob.rotation.columns[2].y, vob.position.y,
                              vob.rotation.columns[0].z, vob.rotation.columns[1].z, vob.rotation.columns[2].z, vob.position.z,
                              0, 0, 0, 1);
  it->setObjMatrix(m);
  PlacedItem source;
  source.zenId=vob.id;
  source.instance=inst;
  source.visual=it->handle().visual;
  source.origin=m;
  source.item=it;
  it->placedZenId=vob.id;
  untrackUnenabledNonPlacedItem(*it);
  placedItems.push_back(std::move(source));
  return it;
  }

std::unique_ptr<Item> WorldObjects::takeItem(Item &it) {
  const uint32_t idx = it.itemArrIdx;
  if(idx==uint32_t(-1) || size_t(idx)>=itemArr.size() || itemArr[idx].get()!=&it)
    return nullptr;

  auto ret = std::move(itemArr[idx]);
  const size_t lastIdx = itemArr.size()-1;
  if(size_t(idx)!=lastIdx) {
    itemArr[idx] = std::move(itemArr[lastIdx]);
    itemArr[idx]->itemArrIdx = idx;
    }
  itemArr.pop_back();
  ret->itemArrIdx = uint32_t(-1);

  items.del(ret.get());
  ret->inWorldItems = false;
  untrackUnenabledNonPlacedItem(*ret);
  unregisterItemEntity(*ret);
  ret->setEntityId({});
  ret->setPhysicsDisable();
  if(ret->isPlacedItem()) {
    for(auto& source:placedItems)
      if(source.item==ret.get()) {
        source.item=nullptr;
        break;
        }
    ret->placedZenId=uint32_t(-1);
    ret->placedAllowed=true;
    placedItemCellsDirty=true;
    }
  onItemRemoved(*ret);
  return ret;
  }

void WorldObjects::removeItem(Item &it) {
  if(auto ptr=takeItem(it)){
    (void)ptr;
    }
  }

size_t WorldObjects::hasItems(std::string_view tag, size_t itemCls) {
  for(auto& i:interactiveObj)
    if(i->tag()==tag) {
      return i->inventory().itemCount(itemCls);
      }
  return 0;
  }

void WorldObjects::onItemRemoved(const Item& itm) {
  lastItemRemovedVisitedCount = 0;
  for(size_t i = worldItemRefNpcs.size(); i > 0; ) {
    --i;
    if(i>=worldItemRefNpcs.size())
      continue;
    ++lastItemRemovedVisitedCount;
    worldItemRefNpcs[i]->onWldItemRemoved(itm);
    }
  owner.rules().onWldItemRemoved(itm);
  }

Bullet& WorldObjects::shootBullet(const Item& itmId, const Vec3& pos, const Vec3& dir, float tgRange, float speed) {
  bullets.emplace_back(owner,itmId,pos);
  auto& b = bullets.back();

  const float rgnBias = 0.f;
  const float l = dir.length();
  b.setDirection(dir*speed/l);
  b.setTargetRange(tgRange + rgnBias);
  return b;
  }

bool WorldObjects::hasActiveProjectileFrom(const Npc& npc) const {
  return std::any_of(bullets.begin(),bullets.end(),[&npc](const Bullet& bullet) {
    return bullet.origin()==&npc && !bullet.isFinished();
    });
  }

Item *WorldObjects::addItem(size_t itemInstance, std::string_view at) {
  Item* item = nullptr;
  Tempest::Vec3 pos;
  Tempest::Vec3 dir;
  const WayPoint* waypoint = owner.findPoint(at);

  if(waypoint != nullptr) {
    pos = waypoint->position();
    dir = waypoint->direction();
    }

  item = addItem(itemInstance, pos, dir);
  return item;
  }

Item* WorldObjects::addItem(size_t itemInstance, const Tempest::Vec3& pos) {
  return addItem(itemInstance, pos, {0,0,0});
  }

Item* WorldObjects::addItem(size_t itemInstance, const Tempest::Vec3& pos, const Tempest::Vec3& dir) {
  if(itemInstance==size_t(-1))
    return nullptr;

  std::unique_ptr<Item> ptr{new Item(owner,itemInstance,Item::T_World)};
  auto* it=ptr.get();
  assert(itemArr.size() < size_t(uint32_t(-1)));
  itemArr.emplace_back(std::move(ptr));
  it->itemArrIdx = uint32_t(itemArr.size()-1);
  it->inWorldItems = true;
  items.add(itemArr.back().get());
  trackUnenabledNonPlacedItem(*it);
  registerItemEntity(*it);

  it->setPosition (pos.x, pos.y, pos.z);
  it->setDirection(dir.x, dir.y, dir.z);

  return it;
  }

Item* WorldObjects::addItemDyn(size_t itemInstance, const Tempest::Matrix4x4& pos, size_t ownerNpc) {
  //size_t ItLsTorchburned  = owner.rules().findSymbolIndex("ItLsTorchburned");
  size_t ItLsTorchburning = owner.rules().findSymbolIndex("ItLsTorchburning");

  if(itemInstance==size_t(-1))
    return nullptr;

  std::unique_ptr<Item> ptr;
  if(itemInstance==ItLsTorchburning)
    ptr.reset(new ItemTorchBurning(owner,itemInstance,Item::T_WorldDyn,pos)); else
    ptr.reset(new Item(owner,itemInstance,Item::T_WorldDyn,pos));

  auto* it=ptr.get();
  it->handle().owner = ownerNpc==size_t(-1) ? 0 : int32_t(ownerNpc);
  assert(itemArr.size() < size_t(uint32_t(-1)));
  itemArr.emplace_back(std::move(ptr));
  it->itemArrIdx = uint32_t(itemArr.size()-1);
  it->inWorldItems = true;
  items.add(itemArr.back().get());
  if(!it->isDynamic())
    trackUnenabledNonPlacedItem(*it);
  registerItemEntity(*it);

  it->setObjMatrix(pos);

  return it;
  }

void WorldObjects::noteInteractiveWake(Interactive& obj) {
  if(!obj.inActiveTick.exchange(true,std::memory_order_acq_rel)) {
    std::lock_guard guard(interactiveWakeLock);
    pendingWakeTick.push_back(&obj);
    hasPendingWakeTick.store(true,std::memory_order_release);
    }
  if(!obj.inActiveAnim.exchange(true,std::memory_order_acq_rel)) {
    std::lock_guard guard(interactiveWakeLock);
    pendingWakeAnim.push_back(&obj);
    hasPendingWakeAnim.store(true,std::memory_order_release);
    }
  }

void WorldObjects::noteInteractiveTickActive(Interactive& obj) {
  if(!obj.inActiveTick.exchange(true,std::memory_order_acq_rel)) {
    std::lock_guard guard(interactiveWakeLock);
    pendingWakeTick.push_back(&obj);
    hasPendingWakeTick.store(true,std::memory_order_release);
    }
  }

void WorldObjects::addInteractive(Interactive* obj) {
  if(activeSaveMobsiIndex!=nullptr)
    activeSaveMobsiIndex->invalidate();
  if(obj!=nullptr)
    obj->interactiveOrderIndex = uint32_t(interactiveObj.size());
  interactiveObj.add(obj);
  if(obj!=nullptr) {
    registerInteractiveEntity(*obj);
    noteInteractiveWake(*obj);
    }
  }

void WorldObjects::addStatic(StaticObj* obj) {
  objStatic.push_back(obj);
  }

void WorldObjects::addRoot(const std::shared_ptr<asset::VirtualObject>& vob, bool startup) {
  auto p = Vob::load(nullptr,owner,*vob,(startup ? Vob::Startup : Vob::None) | Vob::Static);
  if(p==nullptr)
    return;
  rootVobs.emplace_back(std::move(p));
  mobStateIndex.invalidate();
  }

void WorldObjects::invalidateMobStateIndex() {
  mobStateIndex.invalidate();
  }

void WorldObjects::rebuildMobStateIndex() {
  mobStateIndex.interactivesByScheme.clear();
  mobStateIndex.animatedStatics.clear();
  const uint64_t mobRev = owner.contentRegistry().mobRevision();

  std::vector<Interactive*> interactives;
  interactives.reserve(interactiveObj.size());
  for(auto& root : rootVobs)
    root->collectMobStateReceivers(interactives, mobStateIndex.animatedStatics);

  for(auto* inter : interactives) {
    if(inter->cachedSchemeRev != mobRev)
      inter->refreshSchemeCache();
    const std::string_view sc = inter->cachedSchemeNameQuiet();
    auto it = mobStateIndex.interactivesByScheme.find(sc);
    if(it == mobStateIndex.interactivesByScheme.end())
      it = mobStateIndex.interactivesByScheme.emplace(std::string(sc), std::vector<Interactive*>{}).first;
    it->second.push_back(inter);
    }

  std::stable_sort(mobStateIndex.animatedStatics.begin(), mobStateIndex.animatedStatics.end(),
                   [](const StaticObj* a, const StaticObj* b) {
                     return a->schemeName() < b->schemeName();
                     });

  mobStateIndex.registryRev = mobRev;
  mobStateIndex.dirty       = false;
  if(mobStateProbe != nullptr)
    ++mobStateProbe->indexBuilds;
  }

std::vector<Vob::AttachmentSnapshot> WorldObjects::vobAttachmentSnapshot(uint32_t zenId) const {
  std::vector<Vob::AttachmentSnapshot> result;
  for(const auto& root:rootVobs)
    if(root->attachmentSnapshot(zenId,result))break;
  return result;
  }

void WorldObjects::invalidateVobIndex() {
  items.invalidate();
  interactiveObj.invalidate();
  }

Interactive* WorldObjects::validateInteractive(Interactive *def) {
  return interactiveObj.hasObject(def) ? def : nullptr;
  }

Npc *WorldObjects::validateNpc(Npc *def) {
  if(def==nullptr)
    return nullptr;
  for(auto& i:npcArr)
    if(i.get()==def)
      return def;
  return nullptr;
  }

Item *WorldObjects::validateItem(Item *def) {
  return items.hasObject(def) ? def : nullptr;
  }

bool WorldObjects::testFocusNpc(const Npc &pl, Npc* def, const SearchOpt& opt) {
  if(def && testObj(*def,pl,opt))
    return true;
  return false;
  }

Interactive* WorldObjects::findInteractive(const Npc &pl, Interactive* def, const SearchOpt& opt) {
  def = validateInteractive(def);
  if(def && testObj(*def,pl,opt))
    return def;
  if(owner.physic()==nullptr)
    return nullptr;
  if(!bool(opt.collectType&TARGET_TYPE_ALL))
    return nullptr;

  Interactive* ret  = nullptr;
  float        rlen = opt.rangeMax*opt.rangeMax;
  interactiveObj.find(pl.position(),opt.rangeMax,[&](Interactive& n){
    float nlen = rlen;
    if(testObj(n,pl,opt,nlen)){
      rlen = nlen;
      ret  = &n;
      }
    return false;
    });
  return ret;
  }

Npc* WorldObjects::findNpcNear(const Npc& pl, Npc* def, const SearchOpt& opt) {
  def = validateNpc(def);
  if(def) {
    auto xopt  = opt;
    xopt.flags = SearchFlg(xopt.flags | SearchFlg::NoAngle | SearchFlg::NoRay);
    if(def && testObj(*def,pl,xopt))
      return def;
    }
  auto r = findObj(npcNear,pl,opt);
  if(r!=nullptr && (!Settings::options().hideFocus || !r->isDead() ||
                     r->inventory().iterator(Inventory::T_Ransack).isValid()))
    return r;
  return nullptr;
  }

Item *WorldObjects::findItem(const Npc &pl, Item *def, const SearchOpt& opt) {
  def = validateItem(def);
  if(def && testObj(*def,pl,opt))
    return def;
  if(owner.physic()==nullptr)
    return nullptr;
  if(!bool(opt.collectType&(TARGET_TYPE_ALL|TARGET_TYPE_ITEMS)))
    return nullptr;

  Item* ret  = nullptr;
  float rlen = opt.rangeMax*opt.rangeMax;
  items.find(pl.position(),opt.rangeMax,[&](Item& n){
    float nlen = rlen;
    if(testObj(n,pl,opt,nlen)){
      rlen = nlen;
      ret  = &n;
      }
    return false;
    });
  return ret;
  }

void WorldObjects::marchInteractives(DbgPainter &p) const {
  static bool ddraw=false;
  if(!ddraw)
    return;
  for(auto& i:interactiveObj) {
    auto m = p.mvp;
    m.mul(i->transform());

    float x=0,y=0,z=0;
    m.project(x,y,z);

    if(z<0.f || z>1.f)
      continue;

    x = (0.5f*x+0.5f)*float(p.w);
    y = (0.5f*y+0.5f)*float(p.h);

    p.setBrush(Tempest::Color(1,1,1,1));
    p.painter.drawRect(int(x),int(y),1,1);

    i->marchInteractives(p);
    }
  }

void WorldObjects::marchCsCameras(DbgPainter& p) const {
  for(auto& i:triggers)
    if(auto c = dynamic_cast<CsCamera*>(i)) {
      c->debugDraw(p);
      }
  }

void WorldObjects::drawMeleeShadow(DbgPainter& p) const {
  for(auto& i:npcNear)
    i->drawMeleeShadow(p,owner.tickCount());
  }

void WorldObjects::drawVobBoxNpcNear(DbgPainter& p) const {
  for(auto& i:npcNear)
    i->drawVobBox(p);

  auto camera = GameServices::inst().camera();
  const float nearDist = 3000*3000;
  for(auto& i:interactiveObj) {
    auto bbox = i->bBox();
    auto pos  = (bbox[0]+bbox[1])*0.5f;
    if((pos-camera->originLwc()).quadLength() > nearDist)
      continue;
    i->drawVobBox(p);
    }

  for(auto& i:items) {
    auto pos = i->midPosition();
    if((pos-camera->originLwc()).quadLength() > nearDist)
      continue;
    i->drawVobBox(p);
    }

  for(auto& i:collisionZn) {
    if(i==nullptr)
      continue;
    auto pos = i->position();
    if((pos-camera->originLwc()).quadLength() > nearDist)
      continue;
    i->drawVobBox(p);
    }
  }

Interactive *WorldObjects::availableMob(const Npc &pl, std::string_view dest) {
  if(auto* probe = NpcActivityProbe::instance)
    probe->mobLookup(pl,dest);

  const float  dist = MOBSI_SEARCH_DISTANCE;
  Interactive* ret  = nullptr;

  if(auto i = pl.interactive()){
    if(i->checkMobName(dest))
      return i;
    }
  // A routine activity walks to the object it reserved; others do not get it meanwhile.
  if(auto i = reservations.reserved(pl); i!=nullptr && i->checkMobName(dest) && i->isAvailable())
    return i;

  float curDist=dist*dist;
  interactiveObj.find(pl.position(),dist,[&](Interactive& i){
    if(i.checkMobName(dest) && reservations.isFree(i,pl)) {
      float d = pl.qDistTo(i);
      if(d<curDist){
        ret    = &i;
        curDist = d;
        }
      }
    return false;
    });

  if(ret==nullptr)
    return nullptr;
  return ret;
  }

void WorldObjects::tickMobRoutines() {
  if(routines.empty())
    return;
  const gtime now = owner.time();
  if(!mobRoutinesDirty && !(now<lastMobRoutineCheck) && now<nextMobRoutineAt)
    return;
  lastMobRoutineCheck = now;
  mobRoutinesDirty    = false;

  const gtime   tod        = now.timeInDay();
  const int64_t day        = now.day();
  gtime         nextChange = gtime::endOfTime();

  for(auto& i:routines) {
    const auto s = i.stateByTime(now);
    if(s!=i.curState) {
      setMobState(i.scheme,s);
      i.curState = s;
      }
    if(i.routines.empty())
      continue;
    gtime earliest = i.routines.front().time;
    bool  hasLater = false;
    gtime nextToday = gtime::endOfTime();
    for(const auto& r:i.routines) {
      if(r.time<earliest)
        earliest = r.time;
      if(tod<r.time && r.time<nextToday) {
        nextToday = r.time;
        hasLater  = true;
        }
      }
    gtime candidate(hasLater ? day : day+1, 0, 0);
    const int64_t offset = (hasLater ? nextToday : earliest).toInt();
    if(offset>0)
      candidate.addMilis(uint64_t(offset));
    if(candidate<nextChange)
      nextChange = candidate;
    }
  nextMobRoutineAt = nextChange;
  }

void WorldObjects::setMobRoutine(gtime time, std::string_view scheme, int32_t state) {
  MobRoutine r;
  r.time  = time;
  r.state = state;
  mobRoutinesDirty = true;

  for(auto& i:routines) {
    if(i.scheme==scheme) {
      i.routines.push_back(r);
      std::sort(i.routines.begin(),i.routines.end(),[](const MobRoutine& l, const MobRoutine& r){
        return l.time<r.time;
        });
      return;
      }
    }
  MobStates st;
  st.scheme = scheme;
  st.routines.push_back(r);
  routines.emplace_back(std::move(st));
  }

void WorldObjects::sendPassivePerc(Npc &self, Npc &other, Npc* victim, Item* itm, int32_t perc, std::shared_ptr<HeroDeed> deed) {
  // Vanilla use-mob handlers assume OTHER is the hero. A server-command theft
  // snapshots its own witnesses instead; opening and closing its chest must
  // never feed the NPC culprit to those scripts.
  if(perc==PERC_ASSESSUSEMOB && !other.isPlayer() && other.isServerDeed("take_item"))
    return;
  PerceptionMsg m;
  m.deed = std::move(deed);
  if(m.deed==nullptr && other.isPlayer()) {
    if(perc==PERC_ASSESSTHEFT)
      m.deed = HeroDeed::capture(other,"take_item",nullptr,itm);
    if(perc==PERC_ASSESSMURDER)
      m.deed = HeroDeed::capture(other,"murder",victim);
    if(perc==PERC_ASSESSUSEMOB) {
      auto* mob = other.interactive();
      if(mob!=nullptr && mob->isContainer() && mob->heroUseDeed()==nullptr) {
        m.deed = HeroDeed::capture(other,"use_mob",nullptr,nullptr,mob);
        mob->setHeroUseDeed(m.deed);
        }
      }
    }
  m.what   = perc;
  m.pos    = self.position();
  m.self   = &self;
  m.other  = &other;
  m.victim = victim;
  if(itm!=nullptr)
    m.item   = itm->clsId();
  sndPerc.push_back(m);
  }

void WorldObjects::sendImmediatePerc(Npc& self, Npc& other, Npc& victim, Item* itm, int32_t perc) {
  const auto pl = owner.player();
  if(pl==nullptr)
    return;

  PerceptionMsg r;
  r.what   = perc;
  r.pos    = self.position();
  r.self   = &self;
  r.other  = &other;
  r.victim = &victim;
  if(itm!=nullptr)
    r.item   = itm->clsId();

  for(auto& ptr:npcNear) {
    passivePerceptionProcess(r, *ptr, *pl);
    }
  }

void WorldObjects::passivePerceptionProcess(PerceptionMsg& msg, Npc& npc, Npc& pl) {
  if(npc.isPlayer() || npc.isDown())
    return;

  if(npc.processPolicy()!=NpcProcessPolicy::AiNormal)
    return;

  if(msg.self==&npc)
    return;

  const float distance = npc.qDistTo(msg.pos);
  const float range    = npc.perceptionRange(PercType(msg.what));

  if(distance > range*range)
    return;

  if(msg.other==nullptr)
    return;

  //NOTE: in vanilla "passive perceptions" are ignoring INpc::senses
  if((msg.what==PERC_ASSESSENTERROOM || msg.what==PERC_ASSESSQUIETSOUND) &&
     ((SensesBit(npc.handle().senses) & SensesBit::SENSE_HEAR)==SensesBit::SENSE_NONE)) {
    //return;
    }

  if(msg.item!=size_t(-1) && msg.other!=nullptr)
    owner.rules().setInstanceItem(*msg.other,msg.item);
  npc.perceptionProcess(*msg.other,msg.victim,distance,PercType(msg.what),msg.deed);
  }

void WorldObjects::emitPhysicsNoise(const PhysicsNoise& noise) {
  // Only fully simulated NPCs can respond; the cheap radius/gate checks precede rays.
  for(auto* npc:npcNear) {
    if(npc==noise.culprit || !npc->canHearPhysicsNoise())
      continue;
    const float distance = npc->qDistTo(noise.position);
    if(distance>noise.radius*noise.radius)
      continue;
    const float occlusion = owner.physic()->soundOclusion(npc->mapHeadBone(),noise.position);
    const float audibleRadius = noise.radius*std::max(0.f,1.f-occlusion);
    if(distance>audibleRadius*audibleRadius)
      continue;
    npc->hearPhysicsNoise(noise);
    }
  }

void WorldObjects::resetPositionToTA() {
  invalidateNpcOrder();
  for(auto& r:routines)
    r.curState = 0;

  // [GAME] body_traces: a clock leap (sleep, Wld_SetTime, world re-entry) neither retires
  // the dead nor carries them to their routine point. Bodies lie where they fell and
  // leave by the three-day rule (World::sweepBodies). Off: vanilla OpenGothic.
  const bool keepBodies = Settings::physicsFlags().bodyTraces;
  std::vector<std::unique_ptr<Npc>> retired;
  for(auto& i:npcInvalid) {
    if(i->handlePtr().use_count()<=1) {
      unregisterNpcEntity(*i);
      npcRemoved.push_back(std::move(i));
      }
    else if(keepBodies && i->isDead())
      retired.push_back(std::move(i)); // retired earlier: it would only be retired again
    else {
      Npc* raw = i.get();
      raw->inNpcArr = true;
      raw->npcOrderSeq = nextNpcOrderSeq++;
      npcArr.push_back(std::move(i));
      raw->syncWorldItemRefTracking();
      if(raw->hasDeferredAnimation())
        applyDeferredAnimationState(*raw);
      }
    }
  npcInvalid = std::move(retired);

  for(auto& i : npcArr) {
    i->attachToPoint(nullptr);
    }

  for(size_t i=0;i<npcArr.size();) {
    auto& n = *npcArr[i];
    LoadProbe::Startup::Detail::Scope detail("placement_npc",[&]{
      const auto symbol=owner.rules().symbolName(n.instanceSymbol());
      return symbol.empty() ? std::to_string(n.instanceSymbol()) : std::string(symbol);
      });
    if(keepBodies && n.isDead() && !n.isPlayer()) {
      owner.rules().startupFloorBeforeKeep(n);
      ++i;
      continue;
      }
    if(n.resetPositionToTA()){
      LoadProbe::Startup::Detail::Scope sync("logical_sync");
      n.syncLogicalBodyState(true);
      sync.stop();
      if(LoadProbe::enabled()) {
        const auto pos=n.position();
        detail.position(pos.x,pos.y,pos.z,n.isPlayer());
        }
      ++i;
      } else {
      npcArr[i]->inNpcArr = false;
      npcArr[i]->syncWorldItemRefTracking();
      removeDeferredAnimation(*npcArr[i]);
      npcInvalid.emplace_back(std::move(npcArr[i]));
      npcArr.erase(npcArr.begin()+int(i));

      auto& point = owner.deadPoint();
      auto& npc   = *npcInvalid.back();
      owner.rules().startupFloorBeforeResetMove(npc,point.position());
      npc.suspendRagdoll();
      npc.attachToPoint(nullptr);
      npc.setPosition(point.position());
      npc.updateTransform();
      npc.suspendLogicalBodyState();
      }
    }
  LoadProbe::Startup::Detail::Scope mobs("placement_mobs");
  for(auto& i:routines) {
    auto s = i.stateByTime(owner.time());
    i.curState = s;
    }
  if(routines.empty()) {
    for(auto& i:interactiveObj)
      i->resetPositionToTA(-1);
    } else if(resetRoutineLookupBypass) {
    for(auto& i:interactiveObj) {
      int32_t state = -1;
      for(auto& r:routines) {
        if(mobStateProbe != nullptr)
          ++mobStateProbe->resetRoutineComparisons;
        if(i->schemeName()==r.scheme)
          state = r.curState;
        }
      i->resetPositionToTA(state);
      }
    } else {
    struct RoutineSlot final {
      const std::string* key   = nullptr;
      size_t             hash  = 0;
      int32_t            state = -1;
      };
    const size_t rCount = routines.size();
    size_t cap = 16;
    while(cap / 2 < rCount)
      cap <<= 1;
    std::array<RoutineSlot, 16> stackSlots{};
    std::vector<RoutineSlot>    heapSlots;
    RoutineSlot*                slots = stackSlots.data();
    if(cap > stackSlots.size()) {
      heapSlots.resize(cap);
      slots = heapSlots.data();
      }
    const size_t mask = cap - 1;
    for(const auto& r : routines) {
      const size_t h = std::hash<std::string_view>{}(r.scheme);
      size_t idx = h & mask;
      while(slots[idx].key != nullptr) {
        if(slots[idx].hash == h && *slots[idx].key == r.scheme) {
          slots[idx].state = r.curState;
          break;
          }
        idx = (idx + 1) & mask;
        }
      if(slots[idx].key == nullptr) {
        slots[idx].key   = &r.scheme;
        slots[idx].hash  = h;
        slots[idx].state = r.curState;
        }
      }
    for(auto& i:interactiveObj) {
      const std::string_view sc = i->schemeName();
      const size_t h = std::hash<std::string_view>{}(sc);
      size_t idx = h & mask;
      int32_t state = -1;
      while(slots[idx].key != nullptr) {
        if(mobStateProbe != nullptr)
          ++mobStateProbe->resetRoutineComparisons;
        if(slots[idx].hash == h && *slots[idx].key == sc) {
          state = slots[idx].state;
          break;
          }
        idx = (idx + 1) & mask;
        }
      i->resetPositionToTA(state);
      }
    }
  }

void WorldObjects::setMobState(std::string_view scheme, int32_t st) {
  if(mobStateIndexBypass) {
    for(auto& i:rootVobs)
      i->setMobState(scheme,st);
    return;
    }
  const uint64_t mobRev = owner.contentRegistry().mobRevision();
  if(mobStateIndex.dirty || mobStateIndex.registryRev != mobRev)
    rebuildMobStateIndex();

  if(auto it = mobStateIndex.interactivesByScheme.find(scheme);
     it != mobStateIndex.interactivesByScheme.end()) {
    for(auto* inter : it->second) {
      if(mobStateProbe != nullptr)
        ++mobStateProbe->interactiveVisits;
      inter->applyMobStateSelf(st);
      }
    }

  auto staticIt = std::lower_bound(
      mobStateIndex.animatedStatics.begin(), mobStateIndex.animatedStatics.end(), scheme,
      [](const StaticObj* obj, std::string_view prefix) {
        return obj->schemeName() < prefix;
        });
  for(; staticIt != mobStateIndex.animatedStatics.end(); ++staticIt) {
    if(!(*staticIt)->schemeName().starts_with(scheme))
      break;
    if(mobStateProbe != nullptr)
      ++mobStateProbe->staticVisits;
    (*staticIt)->applyMobStateSelf(st);
    }
  }

template<class T>
static T& deref(std::unique_ptr<T>& x){ return *x; }

template<class T>
static T& deref(T* x){ return *x; }

template<class T>
static T& deref(T& x){ return x; }

template<class T>
static bool checkFlag(T&,WorldObjects::SearchFlg){ return true; }

static bool checkFlag(Npc& n,WorldObjects::SearchFlg f){
  if(n.handle().no_focus)
    return false;
  if(bool(f&WorldObjects::NoDeath) && n.isDead())
    return false;
  if(bool(f&WorldObjects::NoUnconscious) && n.isUnconscious())
    return false;
  return true;
  }

static bool checkFlag(Interactive& i,WorldObjects::SearchFlg f){
  if(bool(f&WorldObjects::FcOverride) && !i.overrideFocus())
    return false;
  return true;
  }

template<class T>
static bool checkTargetType(T&, TargetType) { return true; }

static bool checkTargetType(Npc& n, TargetType t) {
  return n.isTargetableBySpell(t);
  }

template<class T>
static bool canSee(const Npc&,const T&){ return true; }

static bool canSee(const Npc& pl, const Npc& n){
  return pl.canSeeNpc(n,true) || pl.canSeeNpcOverEdge(n);
  }

static bool canSee(const Npc& pl, const Interactive& n){
  return n.canSeeNpc(pl,true);
  }

static bool canSee(const Npc& pl, const Item& n){
  return pl.canSeeItem(n,true);
  }

template<class T>
auto WorldObjects::findObj(T &src,const Npc &pl, const SearchOpt& opt) -> typename std::remove_reference<decltype(src[0])>::type {
  typename std::remove_reference<decltype(src[0])>::type ret=nullptr;
  float rlen = opt.rangeMax*opt.rangeMax;
  if(owner.physic()==nullptr)
    return nullptr;

  if(opt.collectAlgo==TARGET_COLLECT_NONE || opt.collectAlgo==TARGET_COLLECT_CASTER)
    return nullptr;

  for(auto& n:src){
    float nlen = rlen;
    if(testObj(n,pl,opt,nlen)){
      rlen = nlen;
      ret = n;
      }
    }
  return ret;
  }

template<class T>
bool WorldObjects::testObj(T &src, const Npc &pl, const WorldObjects::SearchOpt &opt) {
  float rlen = opt.rangeMax*opt.rangeMax;
  return testObj(src,pl,opt,rlen);
  }

template<class T>
bool WorldObjects::testObj(T &src, const Npc &pl, const WorldObjects::SearchOpt &opt,float& rlen){
  const float qmax  = opt.rangeMax*opt.rangeMax;
  const float qmin  = opt.rangeMin*opt.rangeMin;
  const float plAng = pl.rotationRad();
  const float ang   = float(std::cos(double(opt.azi)*M_PI/180.0));

  auto& npc=deref(src);
  if(reinterpret_cast<void*>(&npc)==reinterpret_cast<const void*>(&pl))
    return false;

  if(!checkFlag(npc,opt.flags))
    return false;
  if(!checkTargetType(npc,opt.collectType))
    return false;

  float l = pl.qDistTo(npc);
  if(l>qmax || l<qmin)
    return false;

  auto pos   = npc.position();
  auto dpos  = pos - pl.position();
  auto angle = std::atan2(dpos.z,dpos.x);

  if(std::cos(plAng-angle)<ang && !bool(opt.flags&SearchFlg::NoAngle))
    return false;

  l = std::sqrt(l);
  if(l<rlen && (bool(opt.flags&SearchFlg::NoRay) || canSee(pl,npc))){
    rlen=l;
    return true;
    }
  return false;
  }


size_t WorldObjects::probeVobBytes() const {
  size_t bytes=rootVobs.capacity()*sizeof(rootVobs[0]);
  for(const auto& vob:rootVobs) bytes+=vob->probeBaseBytes();
  return bytes;
  }
