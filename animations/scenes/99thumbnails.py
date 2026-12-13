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
  c boards_rings — a's BEATING THE ODDS board with only the empty puzzle boards ABOVE it,
                        and a's wheel (landed on $800, at C_WHEEL of a's, no wedge) in place
                        of the bottom: rings round the middle board, the first a 4x4 grid of
                        half-scale boards, then one board thick, each half the scale of the
                        last (1/4 .. 1/64); each corner board of the first ring and every
                        board beyond it in that corner left out (room for the logo, top
                        left); the newest regular wheel-round puzzles going out, newest
                        first, clockwise from each ring's top-left; the middle board's cell
                        from the yellow pointer's top, the rings reaching the frame's top
                        (the user, 2026-12-10)
  d boards_rings_thirds — c with the first ring a 5x5 grid of third-scale boards, then
                        each half the last (1/6 .. 1/96) (the user, 2026-12-10)
  e wedge_vs_mdw      — the $800 wedge, a > sign, the Million Dollar Wedge, left to right
                        (the user, 2026-12-13)

REUSE MAP
  background    WheelOfFortuneScene (BG_COLOR, navy)
  board         ScoreboardView(BOARD_LINES, CATEGORY), as 18's (18million.py:290), moved
                into the wheel view with to_wheel_view applied at once (09's _done, as
                18million.py:301); only view.board is shown; Board.show_letters (18:291)
  wheel         Wheel(round=1), Pointers, show_at_top(top_for(...)), place_wheel and its
                rise (18million.py:296-300)
  the $800      18's STEP_POS (18million.py:198), copied by take_wedge's end state
                (scoreboard.py:302: upright, WEDGE_SCALE, at wedge_spot, z WEDGE_Z)
  c's wheel     a's (_landed_wheel, split out of _beating_the_odds unchanged)
  c's boards    Board() + layout() (assets/board.py): show_puzzle's look (white tiles, punctuation
                on its tile) without its hidden letter glyphs; the puzzles from
                assets/thumb_boards_cache.json (thumb_boards_data.py)
  e's wedges    18's _upright (18million.py:246), as 18q's MDW (Wheel(celebrity_mdw=True)'s
                CELEBRITY_MDW_POS[0], 18million.py:731) and 18r's $800 (Wheel(round=1)'s
                STEP_POS, 18million.py:762); both scaled alike, so their sizes stay as on
                the wheel
  e's >         crisp_text, bold white (no precedent for a symbol in this video's thumbnails)
  logo          bpkfigures.logo_mark.corner_logo("navy"): the light-blue donut, black lines (its default), top left
  dims          the end state of spin_dims (scoreboard.py:369): the other pointers and
                flappers at POINTER_DIM, the landed space's border at full; the wheel's own
                dim (WHEEL_DIM) left off (the user: the wheel in full colour)
"""
import importlib.util
import json
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from bpkfigures.logo_mark import corner_logo
from assets.wheel import Wheel, Pointers, CELEBRITY_MDW_POS
from assets.board import Board, layout, FRAME_WIDTH, FRAME_HEIGHT, MARK_FONT_SIZE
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

# c, d: the rings of empty boards
RING_SCALES_C = [1 / 2 ** k for k in range(1, 7)]   # each half the last (the user)
RING_SCALES_D = [1 / 3 / 2 ** k for k in range(6)]  # 1/3, then half the last (the user)
C_WHEEL = 0.8       # c's wheel over a's, about its centre (the user: smaller, the
                     # boards bigger, which follows: they fill down to its pointer)
BOARD_FILL = 0.92    # a board's frame over its cell, leaving a gap between boards
# e: the $800 > the MDW
E_HEIGHT = 7.0       # the taller wedge's height (the frame is 9)
E_GAP = 0.7          # between each wedge and the > sign
E_SIGN_HEIGHT = 2.2  # the > sign's height
PUZZLES = json.loads((Path(__file__).resolve().parent.parent / "assets"
                      / "thumb_boards_cache.json").read_text())


class Thumbnails(WheelOfFortuneScene):

    # a : BEATING THE ODDS over the wheel, landed on $800, the $800 in the corner
    @thumbnail
    def beating_the_odds(self):
        self._beating_the_odds()
        self.add(corner_logo("navy"))

    # b : a without the corner logo: the small copy on the bonus video's thumbnail
    #     (bonus/scenes/99thumbnails.py, the user)
    @thumbnail
    def beating_the_odds_plain(self):
        self._beating_the_odds()

    # c : the BEATING THE ODDS board ringed by ever smaller empty boards, newest going out
    @thumbnail
    def boards_rings(self):
        self._boards_rings(RING_SCALES_C)

    # d : c with the first ring at 1/3, then halving
    @thumbnail
    def boards_rings_thirds(self):
        self._boards_rings(RING_SCALES_D)

    # e : the $800 wedge > the Million Dollar Wedge
    @thumbnail
    def wedge_vs_mdw(self):
        step = P18._upright(Wheel(round=1), P18.STEP_POS)
        mdw = P18._upright(Wheel(celebrity_mdw=True), CELEBRITY_MDW_POS[0])
        f = E_HEIGHT / max(step.height, mdw.height)
        step.scale(f, scale_stroke=True)
        mdw.scale(f, scale_stroke=True)
        sign = crisp_text(">", font_size=200, color=WHITE, weight=BOLD)
        sign.scale(E_SIGN_HEIGHT / sign.height)
        row = VGroup(step, sign, mdw).arrange(RIGHT, buff=E_GAP, aligned_edge=ORIGIN)
        row.move_to(ORIGIN)
        sign.set_y(0)
        self.add(row, corner_logo("navy"))

    def _boards_rings(self, scales):
        def board(width, phrase, shown=None):
            b = Board()
            if shown is None:          # empty: show_puzzle's look, no letter glyphs
                for row, col, ch in layout(phrase):
                    t = b.tile(row, col)
                    t.set_fill(WHITE, opacity=1)
                    if not ch.isalnum():
                        b.add(Board._glyph(ch, t, MARK_FONT_SIZE))
            else:
                b.show_puzzle(phrase)
                b.show_letters(shown)
            return b.scale(width / FRAME_WIDTH, scale_stroke=True)

        # a's wheel in place of the bottom (the user); the middle board's cell from the
        # yellow pointer's top, the rings above it reaching the frame's top
        wheel, pointers = self._landed_wheel()
        VGroup(wheel, pointers).scale(C_WHEEL, about_point=wheel.ring.get_center(),
                                      scale_stroke=True)
        floor = pointers.of(SEAT).get_top()[1]
        h = (config.frame_y_radius - floor) / (1 + sum(scales))
        w = h * FRAME_WIDTH / FRAME_HEIGHT
        y0 = floor + h / 2                        # the middle board's centre
        boards = [board(w * BOARD_FILL, BOARD_LINES, SHOWN).set_y(y0)]
        puzzles = iter(PUZZLES)
        hx, hy = w / 2, h / 2                     # the half-extents filled so far
        rooms = []
        for scale in scales:
            cw, ch = w * scale, h * scale
            m = round(2 * hx / cw) + 2            # cells across (and down) this ring
            xs = [-hx - cw / 2 + i * cw for i in range(m)]
            ys = [hy + ch / 2 - i * ch for i in range(m)]
            # clockwise from the top-left: top row, right column, bottom row, left column
            cells = ([(x, ys[0]) for x in xs] + [(xs[-1], y) for y in ys[1:-1]]
                     + [(x, ys[-1]) for x in reversed(xs)]
                     + [(xs[0], y) for y in reversed(ys[1:-1])])
            for x, y in cells:
                answer = next(puzzles)["answer"]   # taken even off frame, keeping the order
                if scale == scales[0] and x in (xs[0], xs[-1]) and y in (ys[0], ys[-1]):
                    # each corner of the first ring comes out, and every board beyond its
                    # inner edges in that corner (the user: first the logo's, then all four)
                    sx, sy = np.sign(x), np.sign(y)
                    rooms.append((sx, sy, x - sx * cw / 2, y - sy * ch / 2))
                    continue
                if any(sx * x > sx * ex and sy * y > sy * ey for sx, sy, ex, ey in rooms):
                    continue
                if y < h / 2:
                    continue        # only the boards above the middle one (the user)
                if (abs(x) - cw / 2 < config.frame_x_radius
                        and abs(y0 + y) - ch / 2 < config.frame_y_radius):
                    boards.append(board(cw * BOARD_FILL, answer).move_to([x, y0 + y, 0]))
            hx, hy = hx + cw, hy + ch
        self.add(*boards, wheel, pointers, corner_logo("navy"))

    def _landed_wheel(self):
        """a's wheel: Round 1's, landed on 18's $800 under yellow's pointer."""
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
        return w, pointers

    def _beating_the_odds(self):
        view = ScoreboardView(BOARD_LINES, CATEGORY)
        view.board.show_letters(SHOWN)
        P18.P09._done(to_wheel_view(view))
        w, pointers = self._landed_wheel()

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
