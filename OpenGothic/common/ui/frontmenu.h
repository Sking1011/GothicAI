#pragma once

#include <Tempest/Painter>
#include <Tempest/Point>
#include <Tempest/Rect>

#include <cstddef>
#include <string>
#include <string_view>
#include <vector>

#include "ui/frontdraw.h"
#include "ui/frontfont.h"
#include "ui/systemscreens.h"

// The look of the menu out of a game: the name of the game and its rows on the left over the living picture
// (ui/menubackdrop.h), options, saves and questions in a window. Only the look and the mouse: the rows, their values
// and what they do stay with SystemScreens. In a game the menu keeps the original look.
class FrontMenu final {
  public:
    // A place under the mouse: a row, an arrow of a choice (`step`), or a bar
    struct Hit {
      size_t        item  = 0;
      size_t        value = 0; // the item whose value the bar shows
      int           step  = 0;
      bool          bar   = false;
      Tempest::Rect rect;
      };

    // not in a game, there is a font, and every row is of a kind this look has
    static bool supports(const SystemScreens::State& st);

    void        paint(SystemScreens::State& st, Tempest::Painter& p, int w, int h);
    const Hit*  at(const Tempest::Point& pos) const;
    // moves the bar's knob to `x`
    static void slide(SystemScreens::State& st, const Hit& bar, int x);

  private:
    using Item  = SystemScreens::Item;
    using State = SystemScreens::State;

    struct Row {
      size_t      item  = 0;
      const Item* value = nullptr;
      };
    struct Page {
      std::string      title;
      std::vector<Row> rows, buttons;
      bool             saves = false, values = false;
      };

    FrontDraw        draw;
    std::vector<Hit> hits;

    static Page read(State& st);
    static std::string opener(const State& st);

    void column (State& st, const Page& page, Tempest::Painter& p);
    void window (State& st, const Page& page, Tempest::Painter& p, int w, int h);
    void value  (State& st, const Row& row, Tempest::Painter& p, const Tempest::Rect& r, float size);
    void save   (State& st, const Row& row, Tempest::Painter& p, const Tempest::Rect& r, float size);
    void details(State& st, Tempest::Painter& p, const Tempest::Rect& r);
    void buttons(State& st, const Page& page, Tempest::Painter& p, int middle, int y);

    FrontFont::Style style(float size, float spacing=0) const { return {size*draw.scale(),size*spacing*draw.scale()}; }
    void text(Tempest::Painter& p, const FrontFont::Style& st, int x, int y, int h, std::string_view txt, const Tempest::Color& c) const {
      FrontFont::get()->draw(p,st,x,y,h,txt,c);
      }
  };
