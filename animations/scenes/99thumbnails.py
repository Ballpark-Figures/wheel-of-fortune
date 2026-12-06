"""Scene 99 — YouTube thumbnails (static, NOT animated).

One `@thumbnail` per thumbnail, each a static composition from a clean frame.

    render 99a              # 4K PNG, the upload asset (media/images/99thumbnails/2160p/)
    render 99a --fast       # quick low-res check

BEAT MAP
  a beating_the_odds — the wheel view: BEATING / THE ODDS (two lines: the user) with
                        every letter but G H O showing, no score boxes, no
                        category, the board centred between the frame's top and the yellow
                        pointer's; the Round 1 wheel landed on 18's $800 under yellow's
                        pointer (its black border on), the wheel in full colour, the blue and
                        red pointers faint; the $800 copied upright to the bottom-left corner
                        (the user, 2026-12-06)
  b beating_the_odds_plain — a without the logo: the small copy on the bonus video's
                        thumbnail (the user, 2026-12-06)

REUSE MAP
  background    WheelOfFortuneScene (BG_COLOR, navy)
  board         ScoreboardView(BOARD_LINES, CATEGORY), as 18's (18million.py:290), moved
                into the wheel view with to_wheel_view applied at once (09's _done, as
                18million.py:301); only view.board is shown; Board.show_letters (18:291)
  wheel         Wheel(round=1), Pointers, show_at_top(top_for(...)), place_wheel and its
                rise (18million.py:296-300)
  the $800      18's STEP_POS (18million.py:198), copied by take_wedge's end state
                (scoreboard.py:302: upright, WEDGE_SCALE, at wedge_spot, z WEDGE_Z)
  logo          bpkfigures.logo_mark.corner_logo("navy", net=BLACK): the light-blue donut, black lines, top left
  dims          the end state of spin_dims (scoreboard.py:369): the other pointers and
                flappers at POINTER_DIM, the landed space's border at full; the wheel's own
                dim (WHEEL_DIM) left off (the user: the wheel in full colour)
"""
import importlib.util
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from bpkfigures.logo_mark import corner_logo
from assets.wheel import Wheel, Pointers
from assets.scoreboard import (ScoreboardView, place_wheel, to_wheel_view, take_wedge,
                               POINTER_DIM, VIEW_SCALE)


def _module(name, file):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).resolve().parent / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


P18 = _module("million_18", "18million.py")                        # the $800

# a: every letter of the phrase but these (the user)
PHRASE = "BEATING THE ODDS"                    # the user's
BOARD_LINES = "BEATING\nTHE ODDS"              # two lines (the user), as 18's BOARD_LINES
CATEGORY = "WHAT ARE YOU DOING?"               # ScoreboardView needs one; not shown (the user)
HIDDEN = "GHO"
SHOWN = "".join(sorted(set(PHRASE) - set(HIDDEN) - {" "}))
SEAT = "yellow"
BOARD_GROW = 1.3    # the board over its wheel-view size (the user: bigger)
WHEEL_GROW = 1.05   # the wheel over its wheel-view size (the user: a bit smaller than 1.15)
assert set(HIDDEN) <= set(PHRASE)


class Thumbnails(WheelOfFortuneScene):

    # a : BEATING THE ODDS over the wheel, landed on $800, the $800 in the corner
    @thumbnail
    def beating_the_odds(self):
        self._beating_the_odds()
        self.add(corner_logo("navy", net=BLACK))

    # b : a without the corner logo: the small copy on the bonus video's thumbnail
    #     (bonus/scenes/99thumbnails.py, the user)
    @thumbnail
    def beating_the_odds_plain(self):
        self._beating_the_odds()

    def _beating_the_odds(self):
        view = ScoreboardView(BOARD_LINES, CATEGORY)
        view.board.show_letters(SHOWN)
        P18.P09._done(to_wheel_view(view))

        w = Wheel(round=1)
        pointers = Pointers(w)
        w.show_at_top(w.top_for(P18.STEP_POS, SEAT))
        rise = place_wheel(w, pointers)
        VGroup(w, pointers).shift(rise)
        pointers.others(SEAT).set_opacity(POINTER_DIM)
        w.borders[P18.STEP_POS].set_stroke(opacity=1)

        # the wheel slightly bigger than the wheel view's, about its centre on the frame's
        # bottom edge (the user)
        VGroup(w, pointers).scale(WHEEL_GROW, about_point=w.ring.get_center(), scale_stroke=True)

        # the board slightly bigger than the wheel view's, centred between the frame's top
        # and the yellow pointer's top (the user); no category (the user)
        top = pointers.of(SEAT).get_top()[1]
        gap = view.box_gap * VIEW_SCALE
        board = view.board
        board.scale(BOARD_GROW, scale_stroke=True)
        board.set_y((config.frame_y_radius + top) / 2)

        # take_wedge's end state: the space upright (18's _upright assumes an unturned
        # wheel, and this one is turned to the $800); then bigger, from the same gap
        # over the frame's bottom up to the yellow pointer's top (level with the board's
        # gap), centred between the frame's left edge and the red pointer's (the user)
        wedge, take = take_wedge(view, w, P18.STEP_POS)
        take.begin()
        take.finish()
        bottom = -config.frame_y_radius + gap
        wedge.scale((top - bottom) / wedge.height, scale_stroke=True)
        red_left = pointers.of("red").get_left()[0]
        wedge.move_to([(-config.frame_x_radius + red_left) / 2, (top + bottom) / 2, 0])

        self.add(view.board, w, pointers, wedge)
