"""Scene 04: common letter patterns. A table of whole-word patterns and the word each
usually is; then the letter before a long word's final R and the first letter of a long
word whose second is T, as pies; then O_, whose ON is eaten once N is known to be missing;
then a long word's -_N_ ending, its S and T cases eaten in turn.

Opens on 03's last frame, the four apostrophe shapes and their pies, rebuilt live from
03first_guess.py (`_end_of_03`, the user's call, 2026-11-12); a sends it off the top as
the title comes up. It ends with the last pie up:
05 opens on this frame (rebuilt from this file's `_with_dots` and `_pie`) and sends it
off the top, so a change to the end of 04 changes 05's first beat too.

BEAT MAP
  a send      — 03's last frame (on from the first frame) off the top as "Common Letter
                Patterns" comes up from the bottom, under the standard whoosh (the user,
                2026-11-12, over the script's "Start with title": the Doc needs a beat)
  b row_t     — the table's first row's pattern, T__ (the user split the script's beat
                in two, 2026-11-12: the Doc needs a beat here). No row stripes, and the
                letters a word adds to its pattern in dark green (the user's calls)
  c row_t_word — its word and %: THE 92%
  d row_e     — __E: THE 90%
  e row_to    — T_: TO
  f row_and   — _N_: AND
  g row_for   — __R: FOR (e-g: the script's one beat in three, the user, 2026-11-12:
                the Doc needs two more beats)
  h row_a     — _: A
  i row_a2    — (not first word) _: A
  j ends      — the title and table off the top; from the bottom, ...R on the left (three
                dotted tiles on navy, fading out to the left, then _R) and _T... on the
                right
  k pie_r_e   — the pie of the letter before the R: its E slice
  l pie_r_o   — its O slice
  m pie_r_rest — its A and Other slices (the user split the script's one beat in three)
  n pie_t     — the pie of the letter before the T
  o o_        — all off the top; O_ up from the bottom on the left
  p pie_o     — the pie of the O_ words on the right
  q n_miss    — a red-bordered N comes up from the bottom, in a missed letter's look (02m)
  r no_n      — the ON wedge is eaten, the pie still starting at the top (resize_sectors)
                (the user split the script's one beat in two)
  s ing       — all off the top; ..._N_ and its pie, already formed, up from the bottom
  t no_s      — a red-bordered S comes up from the bottom as q's N does (the user, 2026-11-06:
                the script's S being called and missing) as the cases with an S are
                eaten, together (the user, 2026-11-12)
  u no_t      — the same for T, beside the S, as the cases with a T are eaten

NUMBERS: every one from assets/letter_patterns_cache.json, written by
assets/letter_patterns_data.py from math/regular_patterns.py `pattern_counts` (the counting
behind regular.ipynb's pattern tables) over scene 03's puzzles. Starts and endings are of
words of 6+ letters. A case is its own wedge when over 5% at any stage of its pie, the rest
Other; each later stage is the same pattern with more letters called, so a removal is
counted, not renormalised. Every % shown whole.

REUSE MAP
  title                   — 03i's look: crisp_text TITLE_SIZE bold white at TITLE_Y; up
                            from the bottom in a as 03k's does (03first_guess.py's `title`)
  03's last frame (a)     — rebuilt from 03first_guess.py (`_end_of_03`), as 05 rebuilds
                            04's; off the top as 03's sends are
  tiles, cells, legends   — assets/tiles.py (03's `_tiles`, `_cell`, `_legend_label`,
                            `_pie`, `_fits`, promoted there for this scene)
  table rows              — 03e/q's: rows FadeIn(shift=UP * 0.3), several LaggedStart lag
                            0.12 (03first_guess.py:631); no stripes here (the user)
  sends off the top       — 03f/i/t's: everything shift UP * OFF, the new thing up from
                            DOWN * OFF, under WHOOSH (03first_guess.py:649)
  pies                    — 03's legend pies (assets/tiles.legend_pie), fan_all as 03p
                            (03first_guess.py:816); the R pie slice by slice as 03j-m
                            (hide_all, fan_sectors, fan_group); colours PIE_COLORS, Other
                            MUTED_GREY
  the N                   — scoreboard.miss_box's look (white tile, MISS_BORDER border, the
                            board's glyph) with the WRONG sound (config.play_miss); up from
                            below the frame's bottom edge (the user's call, 2026-11-06, as
                            05's misses; it had come in from the left)
  the S and T (t, u)      — q's N exactly, at ..._N_'s tile scale, the pair centred where the
                            N was (`_ing_misses`, which 05 also builds 04's last frame from)
  eaten wedges            — bpkfigures pie_chart `resize_sectors`
  dotted tiles            — new: a blank tile with a black dot, faded (the script's "3
                            boxes with dots in the middle of each, with increasing levels
                            of fading from right to left")

Render:  render 04a --fast
"""
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from assets.board import Board, TILE_W, TILE_H, TILE_GAP, TILE_STROKE, LETTER_FONT_SIZE
from assets.scoreboard import MISS_BORDER
from assets.tiles import tiles, cell, legend_pie, fits, pct

from assets.letter_patterns_data import load
import importlib.util

_spec = importlib.util.spec_from_file_location(
    "first_guess_03", Path(__file__).resolve().parent / "03first_guess.py")
P03 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P03)


def _end_of_03():
    """03's last frame (03zb's end): the four apostrophe shapes in the 2x2 grid, each
    with its pie, built from 03's own constants and helpers so it follows that scene."""
    shapes = [P03.tiles(sh, P03.Q_TILE).move_to(at)
              for sh, at in zip(P03.GRID_SHAPES, P03.GRID_AT)]
    pies = [P03._shape_pie(sh, at[0], at[1] + P03.GRID_PIE_DY, P03.GRID_PIE_R,
                           scale=P03.GRID_TILE, size=P03.GRID_LABEL, gap=P03.GRID_GAP)
            for sh, at in zip(P03.GRID_SHAPES, P03.GRID_AT)]
    return VGroup(*shapes, *pies)

DATA = load()
ROWS = {r["row"]: r for r in DATA["table"]}
PIES = DATA["pies"]

OFF = 9.5                              # a shift that takes a thing off the top/bottom
TITLE_Y, TITLE_SIZE = 3.5, 44          # 03i's title

# ── a-e: the table ────────────────────────────────────────────────────────────
TABLE_ROWS = ["T__", "__E", "T_", "_N_", "__R", "_", "_ not first"]
TABLE_TOP, TABLE_PITCH = 2.3, 0.8      # row 1's y, and the row pitch
TABLE_TILE = 0.55                      # 03e's table tile
PATTERN_RIGHT = -0.7                   # the patterns' right edge
WORD_LEFT = 0.3                        # the words' left edge
PCT_LEFT = 2.6                         # the %s' left edge
NOT_FIRST = "(not first word)"         # the user's wording
CELL_SIZE = 30                         # 03's table text
ADDED_COLOR = LETTER_GREEN             # a word's letters its pattern does not show (the
                                       # user's "dark green", darker than the board's)

# ── f-h: ...R and _T... ───────────────────────────────────────────────────────
HALF_X = 4.0                           # the halves' centres
END_Y, END_TILE = 2.8, 0.7
DOT_FADES = [0.2, 0.45, 0.7]           # the dotted tiles' opacity, outermost first
DOT_R = 0.09                           # a dot's radius on a full-size tile
PIE_Y, PIE_R = -0.9, 1.4               # 03r's pies

# ── i-n: O_ and ..._N_ ────────────────────────────────────────────────────────
SIDE_AT = np.array([-4.5, 0.6, 0])     # the pattern on the left
SIDE_TILE = 1.2                        # 03o's
ING_TILE = 0.85                        # ..._N_ is six tiles, so smaller
MISS_AT = np.array([-4.5, -1.6, 0])    # the N, under O_
ING_MISSES = "ST"                      # p, q: the letters called and missed, in order
ING_MISS_GAP = 0.15                    # between them; the pair centred where the N was
SIDE_PIE_X, SIDE_PIE_R = 3.0, 1.7      # 03p's

PIE_COLORS = [LIGHT_ORANGE, LIGHT_GREEN, LIGHT_PURPLE, LIGHT_RED, LIGHT_YELLOW]   # 03's
OTHER_COLOR = MUTED_GREY


def _dotted(scale, fade):
    """A blank tile with a black dot in its middle, faded to `fade`: one of the letters a
    long word has beyond its start or ending."""
    t = tiles("_", scale)
    t.add(Dot(t.cells[0].get_center(), radius=DOT_R * scale, color=BLACK))
    t.set_opacity(fade)
    t.back.set_opacity(0)           # no light green behind them: the navy shows (the user)
    return t


def _with_dots(shape, scale, ending):
    """`shape`'s tiles with three dotted tiles before it (`ending`) or after it (a
    start), the furthest the most faded."""
    word = tiles(shape, scale)
    pitch = (TILE_W + TILE_GAP) * scale
    end, side = (word.cells[0], LEFT) if ending else (word.cells[-1], RIGHT)
    dots = VGroup()
    for k, fade in enumerate(reversed(DOT_FADES)):          # nearest first
        d = _dotted(scale, fade)
        d.shift(end.get_center() + side * pitch * (k + 1) - d.cells[0].get_center())
        dots.add(d)
    return VGroup(dots, word)


def _pie(name, stage, region_x, y, radius, *, letter=False, what):
    """Pie `name` at `stage`: its wedges and values from the cache (a wedge named by its
    first letter when `letter`)."""
    p = PIES[name]
    names = [w if w == "Other" or not letter else w[0] for w in p["wedges"]]
    colors = PIE_COLORS[:len(names) - 1] + [OTHER_COLOR]
    return legend_pie(names, p["stages"][stage]["values"], colors, region_x, y, radius,
                      what=what)


def _miss(letter, scale):
    """scoreboard.miss_box's look: a white board tile, MISS_BORDER border, the glyph."""
    tile = Rectangle(width=TILE_W, height=TILE_H, stroke_color=MISS_BORDER,
                     stroke_width=TILE_STROKE, fill_color=WHITE, fill_opacity=1)
    return VGroup(tile, Board._glyph(letter, tile, LETTER_FONT_SIZE)).scale(
        scale, scale_stroke=True)


def _ing_misses():
    """t's and u's missed S and T, at their places: q's look at ..._N_'s tile scale, the
    pair centred on MISS_AT, S first. Scene 05 builds 04's last frame from this too."""
    boxes = [_miss(l, ING_TILE) for l in ING_MISSES]
    pitch = boxes[0].width + ING_MISS_GAP
    for k, b in enumerate(boxes):
        b.move_to(MISS_AT + RIGHT * (k - (len(boxes) - 1) / 2) * pitch)
    return boxes


def _from_below(box):
    """`box` moved straight down to just below the frame's bottom edge, to come up from
    there; returns where it was."""
    home = box.get_center()
    box.shift(DOWN * (config.frame_y_radius + box.get_top()[1]))
    return home


class LetterPatterns(WheelOfFortuneScene):
    """BEAT MAP
    send    — 03's last frame off the top; the title up from the bottom
    row_t   — the table's first row's pattern, T__, under the title
    row_t_word — its word and %
    row_e   — __E
    row_to  — T_
    row_and — _N_
    row_for — __R
    row_a   — _
    row_a2  — (not first word) _
    ends    — all off the top; ...R left and _T... right up from the bottom
    pie_r_e — the letter before the R: E
    pie_r_o — O
    pie_r_rest — A and Other
    pie_t   — the letter before the T
    o_      — all off the top; O_ up on the left
    pie_o   — the O_ pie on the right
    n_miss  — the missed N up from the bottom
    no_n    — ON is eaten
    ing     — all off the top; ..._N_ and its pie up together
    no_s    — the missed S up from the bottom as the S cases are eaten
    no_t    — the missed T up from the bottom as the T cases are eaten
    """

    def setup_scene(self):
        self.prev = _end_of_03()        # 03's last frame, on from the first frame
        self.add(self.prev)

    # ── helpers ───────────────────────────────────────────────────────────────
    def _send_sfx(self, run_time):
        self.sfx(WHOOSH_SFX, at=max(0, run_time / 2 - WHOOSH_PEAK), gain=WHOOSH_GAIN)

    def _row_y(self, i):
        return TABLE_TOP - i * TABLE_PITCH

    def _rows_in(self, names, run_time):
        self.play_items([self.table_parts[n] for n in names], run_time=run_time)

    # a : 03's last frame off the top as the title comes up from the bottom
    def _setup_send(self):
        self.title = crisp_text("Common Letter Patterns", font_size=TITLE_SIZE, color=WHITE,
                                weight=BOLD).move_to([0, TITLE_Y, 0])
        fits(self.title, "the title")
        self.title.shift(DOWN * OFF)

    @subscene
    def send(self):
        self._setup_send()
        self._send_sfx(1.5)
        self.play(self.prev.animate.shift(UP * OFF), self.title.animate.shift(UP * OFF),
                  run_time=1.5)
        self.remove(self.prev)
        self.prev = None

    # b : the table's first row's pattern, under the title
    def _setup_row_t(self):
        self.table_parts = {}
        for i, name in enumerate(TABLE_ROWS):
            r, y = ROWS[name], self._row_y(i)
            pattern = tiles(r["pattern"], TABLE_TILE)
            pattern.move_to([0, y, 0]).align_to(np.array([PATTERN_RIGHT, 0, 0]), RIGHT)
            word = tiles(r["top"], TABLE_TILE)
            for cell, ch in zip(word.cells, r["pattern"]):
                if ch == "_":               # a letter the pattern does not show
                    cell[1].set_color(ADDED_COLOR)
            word.move_to([0, y, 0]).align_to(np.array([WORD_LEFT, 0, 0]), LEFT)
            p = crisp_text(pct(r["pct"]), font_size=CELL_SIZE, color=WHITE)
            p.move_to([0, y, 0]).align_to(np.array([PCT_LEFT, 0, 0]), LEFT)
            row = VGroup(pattern, word, p)
            if r["not_first"]:
                row.add(crisp_text(NOT_FIRST, font_size=CELL_SIZE, color=WHITE)
                        .next_to(pattern, LEFT, buff=0.3))
            self.table_parts[name] = row
        fits(VGroup(*self.table_parts.values()), "the table")

    @subscene
    def row_t(self):
        self._setup_row_t()
        self.play_items([self.table_parts["T__"][0]], run_time=0.5)    # the pattern

    # c : the first row's word and %
    @subscene
    def row_t_word(self):
        row = self.table_parts["T__"]
        self.play_items([VGroup(row[1], row[2])], run_time=0.5)

    # d : __E
    @subscene
    def row_e(self):
        self._rows_in(["__E"], 0.5)

    # e : T_
    @subscene
    def row_to(self):
        self._rows_in(["T_"], 0.5)

    # f : _N_
    @subscene
    def row_and(self):
        self._rows_in(["_N_"], 0.5)

    # g : __R
    @subscene
    def row_for(self):
        self._rows_in(["__R"], 0.5)

    # h : _
    @subscene
    def row_a(self):
        self._rows_in(["_"], 0.5)

    # i : (not first word) _
    @subscene
    def row_a2(self):
        self._rows_in(["_ not first"], 0.5)

    # j : the title and table off the top; ...R and _T... up from the bottom
    def _setup_ends(self):
        self.end_r = _with_dots("_R", END_TILE, True).move_to([-HALF_X, END_Y, 0])
        self.start_t = _with_dots("_T", END_TILE, False).move_to([HALF_X, END_Y, 0])
        fits(VGroup(self.end_r, self.start_t), "the ends")
        self.end_r.shift(DOWN * OFF)
        self.start_t.shift(DOWN * OFF)

    @subscene
    def ends(self):
        self._setup_ends()
        leaving = VGroup(self.title, *self.table_parts.values())
        self._send_sfx(1.5)
        self.play(leaving.animate.shift(UP * OFF), self.end_r.animate.shift(UP * OFF),
                  self.start_t.animate.shift(UP * OFF), run_time=1.5)
        self.remove(leaving)
        self.title = self.table_parts = None

    # k : the R pie's E slice
    def _setup_pie_r_e(self):
        self.pie_r = _pie("before_r", 0, -HALF_X, PIE_Y, PIE_R, letter=True,
                          what="the R pie")
        self.pie_r.hide_all()

    @subscene
    def pie_r_e(self):
        self._setup_pie_r_e()
        self.pie_r.fan_sectors(self, [0], 1.0)

    # l : the R pie's O slice
    @subscene
    def pie_r_o(self):
        self.pie_r.fan_sectors(self, [1], 1.0)

    # m : the R pie's A and Other slices, from one origin
    @subscene
    def pie_r_rest(self):
        self.pie_r.fan_group(self, [2, 3], 1.0)

    # n : the letter before the T
    @subscene
    def pie_t(self):
        self.pie_t = _pie("second_t", 0, HALF_X, PIE_Y, PIE_R, letter=True,
                          what="the T pie")
        self.pie_t.fan_all(self, 1.2)

    # o : all off the top; O_ up from the bottom on the left
    def _setup_o_(self):
        self.side = tiles("O_", SIDE_TILE).move_to(SIDE_AT)
        fits(self.side, "O_")
        self.side.shift(DOWN * OFF)

    @subscene
    def o_(self):
        self._setup_o_()
        leaving = VGroup(self.end_r, self.start_t, self.pie_r, self.pie_t)
        self._send_sfx(1.5)
        self.play(leaving.animate.shift(UP * OFF), self.side.animate.shift(UP * OFF),
                  run_time=1.5)
        self.remove(leaving)
        self.end_r = self.start_t = self.pie_r = self.pie_t = None

    # p : the O_ pie on the right
    @subscene
    def pie_o(self):
        self.pie = _pie("o_", 0, SIDE_PIE_X, 0, SIDE_PIE_R, what="the O_ pie")
        self.pie.fan_all(self, 1.2)

    # q : the missed N comes up from the bottom
    def _setup_n_miss(self):
        self.miss = _miss("N", SIDE_TILE).move_to(MISS_AT)
        fits(self.miss, "the N")
        _from_below(self.miss)

    @subscene
    def n_miss(self):
        self._setup_n_miss()
        self.sfx(WRONG[0], gain=WRONG[1])
        self.play(self.miss.animate.move_to(MISS_AT), run_time=0.8)

    # r : the ON wedge is eaten
    @subscene
    def no_n(self):
        self.pie.resize_sectors(self, PIES["o_"]["stages"][1]["values"], 1.2)

    # s : all off the top; ..._N_ and its pie, already formed, up from the bottom
    def _setup_ing(self):
        self.ing = _with_dots("_N_", ING_TILE, True).move_to(SIDE_AT)
        fits(self.ing, "..._N_")
        # built in place (a pie redraws round its own centre), then moved off below;
        # its rise brings it back to exactly where it was built
        self.ing_pie = _pie("ing", 0, SIDE_PIE_X, 0, SIDE_PIE_R, what="the -_N_ pie")
        VGroup(self.ing, self.ing_pie).shift(DOWN * OFF)

    @subscene
    def ing(self):
        self._setup_ing()
        leaving = VGroup(self.side, self.miss, self.pie)
        self._send_sfx(1.5)
        self.play(leaving.animate.shift(UP * OFF),
                  VGroup(self.ing, self.ing_pie).animate.shift(UP * OFF), run_time=1.5)
        self.remove(leaving)
        self.side = self.miss = None
        self.pie, self.ing_pie = self.ing_pie, None

    # t : a red-bordered S comes up from the bottom (as q's N) as the S cases are eaten
    def _setup_no_s(self):
        self.miss_s, self.miss_t = _ing_misses()
        fits(VGroup(self.miss_s, self.miss_t), "the S and T")
        self.miss_s_home = _from_below(self.miss_s)

    @subscene
    def no_s(self):
        self._setup_no_s()
        self.sfx(WRONG[0], gain=WRONG[1])
        self.pie.resize_sectors(self, PIES["ing"]["stages"][1]["values"], 1.2,
                                extra=[self.miss_s.animate.move_to(self.miss_s_home)])

    # u : a red-bordered T comes up from the bottom beside it as the T cases are eaten
    def _setup_no_t(self):
        self.miss_t_home = _from_below(self.miss_t)

    @subscene
    def no_t(self):
        self._setup_no_t()
        self.sfx(WRONG[0], gain=WRONG[1])
        self.pie.resize_sectors(self, PIES["ing"]["stages"][2]["values"], 1.2,
                                extra=[self.miss_t.animate.move_to(self.miss_t_home)])
