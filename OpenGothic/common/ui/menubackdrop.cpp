#include "menubackdrop.h"

#include "game/bodycontroller.h"
#include "game/bodyobservations.h"
#include "game/gamesession.h"
#include "gothic.h"
#include "resources.h"
#include "settings.h"
#include "ui/menuhero.h"
#include "ui/menuscenes.h"
#include "utils/ascii.h"
#include "utils/workers.h"
#include "world/objects/npc.h"
#include "world/world.h"

#include <Tempest/Application>
#include <Tempest/Log>

#include <algorithm>
#include <cstdlib>
#include <random>
#include <stdexcept>

using namespace Tempest;

namespace {
struct Cancelled : std::runtime_error {
  Cancelled():std::runtime_error("cancelled") {}
  };

// the stop flag of the load this thread runs
thread_local const std::atomic_bool* loadStop = nullptr;

// the fade in, as on the reference page
constexpr float FadeDelay = 200, FadeTime = 1200;
std::atomic_bool awaited{false};   // the world has not been shown yet
uint64_t         shownAt = 0;      // its first step
}

MenuBackdrop::MenuBackdrop() = default;

MenuBackdrop::~MenuBackdrop() {
  cancel();
  }

bool MenuBackdrop::availableFor(std::string_view defaultWorld) {
  if(const char* v = std::getenv("OPENGOTHIC_MENU_WORLD"); v!=nullptr && std::string_view(v)=="0")
    return false;
  return std::ranges::equal(defaultWorld,MenuScenes::World,{},GothicText::asciiLower,GothicText::asciiLower) &&
         Resources::hasWorld(MenuScenes::World);
  }

bool MenuBackdrop::isLoadingThread() {
  return loadStop!=nullptr;
  }

void MenuBackdrop::checkpoint() {
  if(loadStop!=nullptr && loadStop->load())
    throw Cancelled();
  }

void MenuBackdrop::start() {
  cancel();
  const char* name  = std::getenv("OPENGOTHIC_MENU_SCENE");
  const auto& scene = MenuScenes::choose(name!=nullptr ? name : "",std::random_device()());
  std::lock_guard<std::mutex> guard(sync);
  stop.store(false);
  place     = &scene;
  startedAt = Application::tickCount();
  awaited.store(true);
  state.store(State::Loading);
  try {
    th = std::thread([this,&scene]() noexcept { load(scene); });
    }
  catch(const std::system_error& e) {
    Log::e("menu world: ",e.what());
    state.store(State::Failed);
    awaited.store(false);
    }
  }

void MenuBackdrop::load(const MenuScenes::Scene& scene) noexcept {
  Workers::setThreadName("Menu world");
  loadStop = &stop;
  try {
    auto next = std::make_unique<GameSession>(std::string(MenuScenes::World),GameSession::Scenery{
      .time      = MenuHero::time(scene),
      .character = std::string(Gothic::inst().defaultPlayer()),
      .arrange   = [&scene](GameSession& s) {
        MenuHero::place(*s.world(),scene);
        MenuHero::aim(s,scene);
        }});
    checkpoint();
    session = std::move(next);
    Log::i("menu world: ",scene.name," ready in ",Application::tickCount()-startedAt," ms");
    state.store(State::Ready);
    }
  catch(const Cancelled&) {
    Log::i("menu world: cancelled after ",Application::tickCount()-startedAt," ms");
    state.store(State::Failed);
    }
  catch(const std::exception& e) {
    // the menu goes on with its picture
    Log::e("menu world: ",e.what());
    state.store(State::Failed);
    }
  if(state.load()==State::Failed)
    awaited.store(false);
  loadStop = nullptr;
  }

float MenuBackdrop::darkness() {
  if(awaited.load())
    return 1.f;
  if(shownAt==0)
    return 0.f;
  const float t = std::clamp((float(Application::tickCount()-shownAt)-FadeDelay)/FadeTime,0.f,1.f);
  return 1.f-t*t*(3.f-2.f*t);
  }

bool MenuBackdrop::show() {
  if(state.load()!=State::Ready)
    return false;
  std::unique_lock<std::mutex> guard(sync,std::try_to_lock);
  if(!guard.owns_lock() || state.load()!=State::Ready) // another thread cancels it
    return false;
  if(th.joinable())
    th.join();
  if(auto* w = session->world())
    w->adoptComponentThread();
  state.store(State::Shown);
  shown.store(session.get());
  return true;
  }

std::unique_ptr<GameSession> MenuBackdrop::hide() {
  std::lock_guard<std::mutex> guard(sync);
  if(shown.exchange(nullptr)==nullptr)
    return nullptr;
  state.store(State::Idle);
  return std::move(session);
  }

void MenuBackdrop::wait() {
  std::lock_guard<std::mutex> guard(sync);
  if(th.joinable())
    th.join();
  }

void MenuBackdrop::cancel() {
  stop.store(true); // before the lock: its owner may be waiting for this load
  std::lock_guard<std::mutex> guard(sync);
  stop.store(true); // a start in between has cleared it
  if(th.joinable())
    th.join();
  shown.store(nullptr);
  if(session!=nullptr) {
    if(auto* w = session->world())
      w->adoptComponentThread();
    session.reset();
    }
  state.store(State::Idle);
  awaited.store(false);
  }

bool MenuBackdrop::tick(uint64_t dt) {
  auto* game = shown.load();
  if(game==nullptr)
    return false;
  BodyController::pumpWatchdogs();
  const auto previous = BodyObservations::currentStep();
  BodyObservations::beginStep(previous+1);
  Settings::inst().refreshPhysicsFlags();
  const auto* hero = game->player();
  const auto  was  = hero!=nullptr ? hero->position() : Vec3();
  if(game->tickScenery(dt)) { // the hero is stepped here, once, like every NPC
    MenuHero::pose(*game,*place,was);
    if(awaited.exchange(false))
      shownAt = Application::tickCount();
    return true;
    }
  BodyObservations::beginStep(previous);
  return false;
  }
