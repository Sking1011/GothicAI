#pragma once

#include <atomic>
#include <cstdint>
#include <memory>
#include <mutex>
#include <string_view>
#include <thread>

class GameSession;
namespace MenuScenes { struct Scene; }

// The live world behind the main menu. It is loaded on a thread of its own while the menu already works, and the
// menu keeps its picture until then. The session is not a game: Gothic::isInGame() is false for it, it has no sound,
// no story events and its hero is away (World::sendHeroAway).
//
// OPENGOTHIC_MENU_WORLD=0 turns it off, OPENGOTHIC_MENU_SCENE=<name> picks the place (ui/menuscenes.cpp).
class MenuBackdrop final {
  public:
    MenuBackdrop();
    ~MenuBackdrop();

    // not turned off, and the game starts in the world the scenes are made for
    static bool availableFor(std::string_view defaultWorld);
    // true on the loading thread: what the start of a new game shows or plays is held back
    static bool isLoadingThread();
    // a step of the loading; throws if the load is cancelled
    static void checkpoint();

    void start();
    bool isLoading() const { return state.load()==State::Loading; }
    // the loaded session, once; null while it loads or if it failed
    auto take() -> std::unique_ptr<GameSession>;
    // waits until the load is over, the session stays to be taken
    void wait();
    // stops the load and drops the session; any thread, also several at once: `sync` gives the thread one owner.
    // Returns when nothing is left
    void cancel();

    // how dark the menu keeps the screen: 1 until the world is shown, then it fades to 0
    static float darkness();

    // one step of the world on the screen; false: the step waits for the terrain
    static bool tick(GameSession& game, uint64_t dt);

  private:
    enum class State : uint8_t { Idle, Loading, Ready, Failed };

    void load(const MenuScenes::Scene& scene) noexcept;

    std::mutex                   sync;    // the thread, its join and the session
    std::thread                  th;
    std::atomic<State>           state{State::Idle};
    std::atomic_bool             stop{false};
    std::unique_ptr<GameSession> session;
    uint64_t                     startedAt = 0;
  };
