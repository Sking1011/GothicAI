# Live world behind the main menu

## How it works now

**What it does.** The main menu shows a place of NEWWORLD with the hero in it instead of `STARTSCREEN.TGA`. The place is one of ten, random at every launch. The menu opens at once on a dark screen. The world loads on a thread of its own and fades in when it is ready. If it cannot be loaded, the menu shows `STARTSCREEN.TGA` and the log says why (`menu world: ...`).

A place sets the hero's point, the direction behind him, the hour and his pose. The hour stands still while the menu is open. The weather, the light and the picture settings are the engine's own. The sun of this engine goes down at 21:33, so the sunsets are set to 21:30. In the original game, where the places were chosen, the same light is at 18:25. In this engine it rises at 4:45, the dawns are set between 5:06 and 5:18. Four places are at sunset, three at dawn, three at night (23:00), and the name says which.

The hero stands in the right half of the frame, full height, unarmed, in his starting clothes, facing the camera. The camera is counted from the spot where he really stands. The world has no other inhabitants: the scripts of the start of a game are not run.

**The look.** Out of a game the menu has its own look: a dark gradient on the left, the name of the game, a column of rows. Options, saves and questions open as a window in the middle. Sizes are pixels of a screen 1080 high and grow with it. Unavailable rows are dim. The mouse chooses a row, presses the arrows of a choice and drags a slider; the keys work as before. The rows, their values and actions still come from `MENU.DAT` through `SystemScreens`. In a game the menu keeps the original look. The name of the game is one line at the top of `common/ui/frontmenu.cpp`.

**The font.** The font is [Kurale](https://github.com/google/fonts/tree/main/ofl/kurale) under the [SIL Open Font License](../assets/engine-core/fonts/Kurale-OFL.txt), `assets/engine-core/fonts/Kurale-Regular.ttf`, compiled into the game. Without the file the menu uses Palatino Linotype or Georgia of Windows, and with none of them it keeps the original look. The log names the font (`menu font: ...`). `OPENGOTHIC_MENU_FONT=<file>` tries another one.

**It is not a game.** `Gothic::isInGame()` is false: saving and continuing stay unavailable, and Esc does not close the menu. The session has no sound device and tells the AI bridge nothing. Films, chapter screens and zone music of the start of a game are held back.

**Modules.**
- [`common/ui/menuscenes.*`](../OpenGothic/common/ui/menuscenes.h): the ten places, the camera of a place, the choice.
- [`common/ui/menuhero.*`](../OpenGothic/common/ui/menuhero.h): puts the hero in his place, holds his pose, the hour and the camera.
- [`common/ui/menubackdrop.*`](../OpenGothic/common/ui/menubackdrop.h): the loading thread, its cancellation, a step of the world, the fade. `Gothic` owns the object, `MainWindow::tickMenuBackdrop` takes the loaded session and steps it although the menu holds the pause.
- [`common/ui/frontmenu.*`](../OpenGothic/common/ui/frontmenu.h): the look and the places under the mouse. `GameMenu` owns it. `frontdraw.*` draws the lines and ornament, `frontfont.*` the letters.
- `GameSession(file, scene)` builds the session.

**New game, loading, exit.** The backdrop is cancelled first: a load in progress stops at its next checkpoint and the thread is joined, so two worlds never load at once. The options may be changed during the load: `Settings` guards its values with a lock, and world objects compare `Settings::revision()` instead of subscribing to `onSettingsChanged` from the loading thread.

**How to disable.** `OPENGOTHIC_MENU_WORLD=0`. `OPENGOTHIC_MENU_SCENE=<name>` picks a place: `lighthouse-sunset`, `falls-sunset`, `lake-dawn`, `harbour-night`, `harbour-dawn`, `pier-sunset`, `stones-sunset`, `monastery-dawn`, `shore-night`, `lighthouse-night`. An unknown name gives a random place.

**Checks.** `gothic-menu-scenes-test` covers the camera, the hours, the poses and the choice without a device or game data. The look is checked by pictures of the menu window with each `OPENGOTHIC_MENU_SCENE`.

**Limitations.**
- The new look needs every row of a screen to be of a known kind. A mod's own kinds of rows get the original look for that screen.
- Only at launch. After a game ends into the menu, or a load fails, the menu shows its picture.
- Not in standalone games, benchmarks, or when the game starts in another world.
- Starting a game right after launch waits for the next checkpoint of the backdrop's load.

## Plan and log

- 2026-12-24. First version.
- 2026-12-24. Timing on an RTX 4070 at 1920×1080, three runs each way: the menu is drawn after 1.2 s with and without the world (one run without it took 1.5 s). The world replaces the picture 4.3 s after the menu is ready, 14.9 s on the first cold load. The swap holds the window for at most 0.1 s.
- 2026-12-24. The hero, the hour of a place and an empty world were added, and the menu got its own look. The sunset was moved to 21:30 after a series of pictures: at 18:25 this engine still has full daylight, at 21:40 the warm light is gone.
- 2026-12-24. Kurale added. The harbour, the monastery and the lake moved from sunset to dawn, chosen by pictures of all seven sunsets at 4:51 and 5:18 and of these three at 5:07 and 5:36. To give a sunset back, set its hour to 21.5 and rename the place to `-sunset` in `common/ui/menuscenes.cpp`.
