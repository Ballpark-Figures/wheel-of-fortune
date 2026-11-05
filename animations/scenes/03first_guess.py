"""Scene 03: the first guess of the first round. The puzzles in the sample as dots; the
letters most likely in a word of each length; a puzzle's likeliest letters, word by
word, assuming independence; the model's top consonant over every puzzle, with an
example puzzle for each; then what an apostrophe tells you.

Follows talking head THB, so it opens with 03a's board already on screen; THC follows,
so it ends with the 2x2 pies up.

BEAT MAP
  a dots        — the first puzzle's board (blank) is one dot of a large grid; the
                  whole grid shrinks to fit the frame (a pure zoom about one fixed
                  point), the board becoming the first dot. 4x5 blocks of 25x40 dots:
                  the top-left block holds "18,586 Puzzles / 6,291 Episodes", which
                  fades in after; the other 19 hold the dots, the last only 586
  b zoom_in     — the text fades; the zoom back in on the first dot, which becomes a
                  board with a single 6-letter word
  c to_left     — the rest of the board fades as the 6 tiles move to the middle left
  d bars        — the top 5 letters for 6-letter words, bars growing up, on the right
  e table       — the bars go; the table rises in, a row per word length 1-10: the
                  blanks (right-aligned) and the top 5 letters with their %; the 6
                  tiles shrink into their row
  f given       — everything off the top as a half-size board (A GIVEN PUZZLE,
                  blank) comes up from the bottom on the left
  g bars_words  — the top 10 letters by the puzzle's chance in a column on the
                  right; word 1's tiles turn colour 1 and each letter's bar grows by
                  P(in word 1); word 2 in colour 2, the bars extended by
                  P(not in 1) * P(in 2); word 3 the same
  h consonants  — the vowels fade; the consonants move up and four more come up from
                  the bottom to make the top 10 consonants
  i title       — everything off the top; "Top Starting Letters" comes up on the left
  j t_slice     — the pie (the model's top consonant over every puzzle) fills its T
                  slice as a blank puzzle where T is the top pick comes up on the right
  k n_slice     — the N slice, the puzzle off the top, the N puzzle up from the bottom
  l r_slice     — the R slice, likewise for R
  m rest        — the S and Other slices, the puzzle off the top
  n its         — a blank puzzle with IT'S in it comes up on the right
  o zoom_its    — everything else fades as the IT'S tiles grow to the centre
  p its_pie     — the tiles move left; a pie of the __'_ words on the right
  q table_s     — the pie off the right; the tiles shrink into a table of the shapes
                  ending in '_ (1-1 to 7-1), right-aligned; "Most Common Letter" and
                  "S 100%" come in, then the other rows
  r pie_31      — every row but 3-1 and 1-1 goes; 3-1 moves to the top of the left
                  half, 1-1 to the top of the right; the pie of the 3-1 words
  s pie_11      — the pie of the 1-1 words
  t grid_2      — the pies and shapes off the top; _'__, __'__, ___'__ and ____'__
                  come up in a 2x2 grid, room left under each for its pie
  u pie_12 / v pie_22 / w pie_32 / x pie_42 — each shape's pie, one a beat

NUMBERS: every one from assets/first_guess_cache.json, written by
assets/first_guess_data.py from math/first_guess.py (regular.ipynb's word-structure
model and its puzzles): the counts, the first puzzle, the by-length tops, A GIVEN
PUZZLE's per-word parts, the top-consonant split, the example puzzles, and the
apostrophe shapes' top letters and words. Every % is shown whole (the user's call).

REUSE MAP
  boards                  — assets/board.py `Board.show_puzzle` (blank), scaled with
                            scale_stroke as scoreboard.place_wheel does
  loose tiles (c, o-x, e) — `_tiles`: board.py's TILE_W / TILE_H / TILE_STROKE / TILE_GAP
                            and `Board._glyph` for the apostrophe, white as a puzzle's
                            tile. A candidate to promote into board.py (ask first)
  dots                    — new (the script's): one VMobject per block, fill
                            LIGHT_BLUE (the board frame's fill), no stroke
  text                    — crisp_text, white; titles bold
  bar chart (d)           — bpkfigures.bar_graph `get_bar_chart`, entrance `grow_bars`,
                            exit `shrink_bars`; bars LIGHT_BLUE (no chart precedent
                            in this video: flagged)
  stacked bars (g, h)     — bar_graph `get_stacked_bar`, each word's segments grown
                            with `grow_bars(edge=LEFT)`; word colours
                            CATEGORICAL_PALETTE[0..2]
  tables (e, q)           — wordle 10word_lengths.py:503's entrance: rows
                            LaggedStart(FadeIn(shift=UP * 0.3), lag 0.12), with
                            bpkfigures.table `row_stripes`
  pies (j-x)              — bpkfigures.pie_chart `get_pie_chart`, `hide_all` +
                            `fan_sectors` for the slice-by-slice build (j-m, with the
                            new `extra=`), `fan_all` for the rest; slices
                            CATEGORICAL_PALETTE in order, Other MUTED_GREY
  sounds                  — config.py WHOOSH_* under the sends off the top (f, i, t)
                            and the pie off (q); QUICK_WHOOSH_* under each puzzle's
                            rise (j-n)
  ENTRANCES / EXITS (no chart or table precedent in this video; the script's
  directions where it gives them):
    board in (f, j-n)     — up from below the frame (the script)
    sends (f, i, k-m, t)  — a shift up off the top (the script; as 02za's boxes)
    rows / shapes in      — the wordle rise above; the 2x2 shapes rise from the bottom
    title (i)             — up from the bottom (the script)
    fades (c, h, o, r)    — FadeOut

Render:  render 03a --fast
"""
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from bpkfigures.bar_graph import get_bar_chart, grow_bars, shrink_bars, get_stacked_bar
from bpkfigures.pie_chart import get_pie_chart
from bpkfigures.table import row_stripes
from assets.board import (Board, TILE_W, TILE_H, TILE_GAP, TILE_STROKE, MARK_FONT_SIZE,
                          FRAME_WIDTH)
from assets.first_guess_data import load

DATA = load()

# ── a, b: the dot grid ────────────────────────────────────────────────────────
BLOCK_ROWS, BLOCK_COLS = 4, 5          # the script's 4x5 grid of blocks
DOT_ROWS, DOT_COLS = 25, 40            # each block 25x40 dots (rows x columns)
DOT_PITCH = 0.072                      # fits 208 pitches across the frame
BLOCK_GAP = 2                          # pitches of space between blocks
DOT_D = 0.05                           # a dot's diameter
DOT_COLOR = LIGHT_BLUE
TEXT_BLOCK = (0, 0)                    # the block holding the counts
COUNT_SIZE = 30
FADE_FROM, FADE_TO = 12.0, 2.0         # the board fades into the first dot between these
                                       # zooms (on-screen dot diameter 0.6 to 0.1)
SINGLE_WORD = "XXXXXX"                 # b: one 6-letter word, never shown

# ── c-e: one word length, then the table ──────────────────────────────────────
WORD_LEFT = np.array([-4.5, 0, 0])     # c: the 6 tiles at the middle left
BARS_CENTER = np.array([3.6, -0.3, 0])
BARS_W, BARS_H = 6.0, 4.5
TABLE_TOP, TABLE_PITCH = 3.6, 0.8      # e: row 1's y, and the row pitch
TABLE_TILE = 0.55                      # a table tile's scale
BLANKS_RIGHT = -2.2                    # the blanks' right edge
CELL_X0, CELL_DX = -1.1, 1.75          # the five letter cells' centres
CELL_SIZE = 30
STRIPE_PAD = 0.3

# ── f-h: A GIVEN PUZZLE ───────────────────────────────────────────────────────
HALF = 0.5                             # a half-size board
LEFT_BOARD = np.array([-4.0, 0, 0])
RIGHT_BOARD = np.array([4.0, 0, 0])
OFF = 9.5                              # a shift that takes a thing off the top/bottom
LETTER_X = 0.9                         # g: the letter column
BAR_X0, BAR_FULL = 1.4, 6.2            # a bar's left edge, and a 100% bar's length
ROW_TOP, ROW_PITCH = 3.4, 0.75
BAR_H = 0.42
LETTER_SIZE = 32
WORD_COLORS = CATEGORICAL_PALETTE[:3]

# ── i-m: the top-consonant pie ────────────────────────────────────────────────
TITLE_AT = np.array([-4.0, 3.5, 0])
TITLE_SIZE = 44
PIE_AT = np.array([-3.6, -0.6, 0])
PIE_R = 1.8
PIE_LABEL = 26
PIE_LABELS = "callout"          # labels in side columns with leader lines: the
                                 # outside labels collided (S and Other, the 2x2 pies)
OTHER_COLOR = MUTED_GREY

# ── o-x: apostrophes ──────────────────────────────────────────────────────────
ZOOM_TILE = 2.0                        # o: IT'S's tiles, big at the centre
SIDE_TILE = 1.2                        # p: at the left
SHAPE_LEFT = np.array([-4.0, 0, 0])
SHAPE_PIE_AT = np.array([3.6, 0, 0])
SHAPE_PIE_R = 1.7
SHAPE_ROWS = ["_'_", "__'_", "___'_", "____'_", "_____'_", "______'_", "_______'_"]
Q_TOP, Q_PITCH, Q_TILE = 2.4, 0.85, 0.6
Q_RIGHT = -0.5                         # q: every shape's right edge (right-aligned)
Q_CELL_X = 2.2
Q_HEADER_Y = 3.5
HALF_TOP = 3.3                         # r: a shape at the top of its half
R_PIE_X, R_PIE_Y, R_PIE_R = 3.8, -0.8, 1.5
R_LABEL = 24
GRID_SHAPES = ["_'__", "__'__", "___'__", "____'__"]
GRID_AT = [np.array([-4.0, 3.6, 0]), np.array([4.0, 3.6, 0]),
           np.array([-4.0, -0.3, 0]), np.array([4.0, -0.3, 0])]
GRID_PIE_DY, GRID_PIE_R = -1.85, 1.0
GRID_LABEL = 20


def _pct(v):
    return f"{v:.0f}%"


def _tiles(shape, scale):
    """A word's tiles on their own, as a puzzle's (white, black border): `_` a blank,
    any other character shown on its tile, as Board.show_puzzle does."""
    g = VGroup()
    for i, ch in enumerate(shape):
        t = Rectangle(width=TILE_W, height=TILE_H, stroke_color=BLACK,
                      stroke_width=TILE_STROKE, fill_color=WHITE, fill_opacity=1)
        t.move_to(RIGHT * i * (TILE_W + TILE_GAP))
        cell = VGroup(t)
        if ch != "_":
            cell.add(Board._glyph(ch, t, MARK_FONT_SIZE))
        g.add(cell)
    return g.scale(scale, scale_stroke=True)


def _board(phrase, scale=1.0, at=ORIGIN):
    b = Board()
    b.show_puzzle(phrase)
    return b.scale(scale, scale_stroke=True).move_to(at)


def _words(board):
    """The puzzle's words, each a list of (row, col): runs of tiles in a row."""
    out = []
    for row, col, ch in board.puzzle:
        if out and out[-1][-1][0] == row and out[-1][-1][1] == col - 1:
            out[-1].append((row, col))
        else:
            out.append([(row, col)])
    return out


def _dot_home(br, bc, r, c):
    """A dot's centre in the fitted grid."""
    w = (BLOCK_COLS * DOT_COLS - 1 + (BLOCK_COLS - 1) * BLOCK_GAP) * DOT_PITCH
    h = (BLOCK_ROWS * DOT_ROWS - 1 + (BLOCK_ROWS - 1) * BLOCK_GAP) * DOT_PITCH
    x = -w / 2 + (bc * (DOT_COLS + BLOCK_GAP) + c) * DOT_PITCH
    y = h / 2 - (br * (DOT_ROWS + BLOCK_GAP) + r) * DOT_PITCH
    return np.array([x, y, 0.0])


def _grid():
    """(blocks, first dot, counts text): the puzzles as dots, block by block in reading
    order, the first dot on its own so the board can become it."""
    circle = Circle(radius=DOT_D / 2).points
    blocks = [(br, bc) for br in range(BLOCK_ROWS) for bc in range(BLOCK_COLS)
              if (br, bc) != TEXT_BLOCK]
    left = DATA["n_puzzles"]
    group, first = VGroup(), None
    for br, bc in blocks:
        n = min(left, DOT_ROWS * DOT_COLS)
        left -= n
        centres = [_dot_home(br, bc, k // DOT_COLS, k % DOT_COLS) for k in range(n)]
        if first is None:
            first = Circle(radius=DOT_D / 2, fill_color=DOT_COLOR, fill_opacity=1,
                           stroke_width=0).move_to(centres[0])
            centres = centres[1:]
        if centres:
            block = VMobject(fill_color=DOT_COLOR, fill_opacity=1, stroke_width=0)
            block.set_points(np.concatenate([circle + p for p in centres]))
            group.add(block)
    assert left == 0, left
    tl, br_ = _dot_home(*TEXT_BLOCK, 0, 0), _dot_home(*TEXT_BLOCK, DOT_ROWS - 1, DOT_COLS - 1)
    text = VGroup(crisp_text(f"{DATA['n_puzzles']:,} Puzzles", font_size=COUNT_SIZE,
                             color=WHITE, weight=BOLD),
                  crisp_text(f"{DATA['n_episodes']:,} Episodes", font_size=COUNT_SIZE,
                             color=WHITE, weight=BOLD))
    text.arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to((tl + br_) / 2)
    return group, first, text


def _zoom(board, grid, first, s0, s1):
    """The board as the first dot of the grid, zoomed from s0 to s1 (0: the board fills
    the frame; 1: the grid fits). A pure zoom about the one point that takes the first
    dot from the centre of the frame to its place; the board's strokes scale with it,
    and it fades into the dot as it shrinks. The board comes in full size at the
    origin; the grid and dot at their fitted places."""
    p = first.get_center()
    k = DOT_D / FRAME_WIDTH            # the board, fitted, is a dot across
    z0 = 1 / k
    q = p * z0 / (z0 - 1)              # the fixed point: the dot is at the origin at z0
    homes = [(m, p + m.points * k, True, m.get_stroke_width() * k,
              m.get_fill_opacity(), m.get_stroke_opacity())
             for m in board.get_family() if len(m.points)]
    homes += [(m, m.points.copy(), False, 0, None, None) for m in [*grid, first]]

    def step(_, a):
        s = s0 + (s1 - s0) * a
        z = z0 ** (1 - s)
        fade = float(np.clip((z - FADE_TO) / (FADE_FROM - FADE_TO), 0, 1))
        for m, home, is_board, w, fo, so in homes:
            m.points = q + (home - q) * z
            if is_board:
                m.set_stroke(width=w * z, opacity=so * fade, family=False)
                m.set_fill(opacity=fo * fade, family=False)
        first.set_fill(opacity=1 - fade)

    return UpdateFromAlphaFunc(VGroup(board, *grid, first), step)


class FirstGuess(WheelOfFortuneScene):
    """BEAT MAP
    dots        — the board is a dot; the grid shrinks to fit; the counts fade in
    zoom_in     — the counts go; back in on the first dot: a board with one 6-letter word
    to_left     — the board fades as the 6 tiles move to the middle left
    bars        — the top 5 letters for 6-letter words, bars up, on the right
    table       — the bars go; the table of lengths 1-10 rises in
    given       — all off the top; A GIVEN PUZZLE up from the bottom on the left
    bars_words  — the top 10 letters; word by word, its colour and its part of each bar
    consonants  — the vowels go; the consonants up, four more up from the bottom
    title       — all off the top; Top Starting Letters up on the left
    t_slice     — the T slice; the T puzzle up on the right
    n_slice     — the N slice; T puzzle off the top, N puzzle up
    r_slice     — the R slice; N puzzle off, R puzzle up
    rest        — the S and Other slices; the R puzzle off the top
    its         — the IT'S puzzle up on the right
    zoom_its    — all else fades; IT'S's tiles grow to the centre
    its_pie     — the tiles left; the __'_ words' pie on the right
    table_s     — the pie off; the table of shapes ending in '_
    pie_31      — all but 3-1 and 1-1 go; they move to the tops; the 3-1 pie
    pie_11      — the 1-1 pie
    grid_2      — all off the top; the four '__ shapes up in a 2x2 grid
    pie_12      — the 1-2 pie
    pie_22      — the 2-2 pie
    pie_32      — the 3-2 pie
    pie_42      — the 4-2 pie
    """

    def setup_scene(self):
        # THB precedes: the first puzzle's board is up from the first frame
        self.board = _board(DATA["first_puzzle"]["answer"])
        self.add(self.board)

    # a : the grid shrinks to fit, the board becoming its first dot; the counts
    def _setup_dots(self):
        self.grid, self.first_dot, self.counts = _grid()
        self.zoom = _zoom(self.board, self.grid, self.first_dot, 0, 1)
        self.zoom.interpolate(0)

    @subscene
    def dots(self):
        self._setup_dots()
        self.add(*self.grid, self.first_dot)
        self.bring_to_front(self.board)
        self.play(self.zoom, run_time=5.0)
        self.remove(self.board)
        self.board = self.zoom = None
        self.play(FadeIn(self.counts), run_time=0.8)

    # b : back in on the first dot, which becomes a board with one 6-letter word
    def _setup_zoom_in(self):
        self.word_board = _board(SINGLE_WORD)
        self.zoom = _zoom(self.word_board, self.grid, self.first_dot, 1, 0)
        self.zoom.interpolate(0)

    @subscene
    def zoom_in(self):
        self._setup_zoom_in()
        self.play(FadeOut(self.counts), run_time=0.6)
        self.add(self.word_board)
        self.play(self.zoom, run_time=4.0)
        self.remove(*self.grid, self.first_dot)
        self.grid = self.first_dot = self.counts = self.zoom = None

    # c : the rest of the board fades as the 6 tiles move to the middle left
    def _setup_to_left(self):
        b = self.word_board
        cells = _words(b)[0]
        self.word6 = _tiles("_" * 6, 1.0)
        for tile, (r, c) in zip(self.word6, cells):
            tile.move_to(b.tile(r, c))

    @subscene
    def to_left(self):
        self._setup_to_left()
        self.add(self.word6)
        self.play(FadeOut(self.word_board), self.word6.animate.move_to(WORD_LEFT),
                  run_time=1.2)
        self.word_board = None

    # d : the top 5 letters for 6-letter words, bars going up
    def _setup_bars(self):
        items = [(l, v) for l, v in DATA["by_length"]["6"]]
        self.chart = get_bar_chart(items, center=BARS_CENTER, width=BARS_W, height=BARS_H,
                                   y_max=100, bar_color=LIGHT_BLUE, ink_color=WHITE,
                                   value_labels=True, value_fmt=_pct,
                                   label_factory=lambda s: crisp_text(
                                       s, font_size=LETTER_SIZE, color=WHITE, weight=BOLD))

    @subscene
    def bars(self):
        self._setup_bars()
        grow_bars(self, self.chart.bars, 1.2, lag=0.08,
                  extra=[FadeIn(self.chart.labels), FadeIn(self.chart.values)])

    # e : the bars go; the table of word lengths rises in, the 6 tiles into their row
    def _row_y(self, n):
        return TABLE_TOP - (n - 1) * TABLE_PITCH

    def _setup_table(self):
        self.table_rows, self.table_cells = {}, {}
        for n in range(1, 11):
            y = self._row_y(n)
            blanks = _tiles("_" * n, TABLE_TILE)
            blanks.move_to([0, y, 0]).align_to(np.array([BLANKS_RIGHT, 0, 0]), RIGHT)
            cells = VGroup(*[
                crisp_text(f"{l} {_pct(v)}", font_size=CELL_SIZE, color=WHITE)
                .move_to([CELL_X0 + i * CELL_DX, y, 0])
                for i, (l, v) in enumerate(DATA["by_length"][str(n)])])
            self.table_rows[n], self.table_cells[n] = blanks, cells
        longest = self.table_rows[10]
        right = CELL_X0 + 4 * CELL_DX + 0.9
        stripes = row_stripes([self._row_y(n) for n in range(1, 11)],
                              longest.get_left()[0] - STRIPE_PAD, right, TABLE_PITCH)
        stripes.set_z_index(-1)
        stripe_of = dict(zip(range(2, 11, 2), stripes))
        self.table_parts = [VGroup(*([self.table_rows[n]] if n != 6 else []),
                                   self.table_cells[n],
                                   *([stripe_of[n]] if n in stripe_of else []))
                            for n in range(1, 11)]

    @subscene
    def table(self):
        self._setup_table()
        shrink_bars(self, self.chart.bars, 0.6,
                    extra=[FadeOut(self.chart.labels), FadeOut(self.chart.values)])
        self.remove(self.chart)
        self.chart = None
        target = self.table_rows[6]
        self.play(self.word6.animate.scale(TABLE_TILE, scale_stroke=True).move_to(target),
                  LaggedStart(*[FadeIn(p, shift=UP * 0.3) for p in self.table_parts],
                              lag_ratio=0.12),
                  run_time=1.6)
        self.remove(self.word6)
        self.add(target)
        self.word6 = None
        self.table_all = VGroup(*self.table_parts, target)
        self.table_parts = self.table_rows = self.table_cells = None

    # f : everything off the top; A GIVEN PUZZLE up from the bottom on the left
    def _setup_given(self):
        ex = DATA["example"]
        self.given = _board(ex["phrase"], HALF, LEFT_BOARD).shift(DOWN * OFF)

    @subscene
    def given(self):
        self._setup_given()
        self.sfx(WHOOSH_SFX, at=max(0, 1.5 / 2 - WHOOSH_PEAK), gain=WHOOSH_GAIN)
        self.play(self.table_all.animate.shift(UP * OFF),
                  self.given.animate.shift(UP * OFF), run_time=1.5)
        self.remove(self.table_all)
        self.table_all = None

    # g : the top 10 letters, then word by word its colour and its part of each bar
    def _letter_row(self, letter, parts, slot):
        y = ROW_TOP - slot * ROW_PITCH
        lab = crisp_text(letter, font_size=LETTER_SIZE, color=WHITE, weight=BOLD)
        lab.move_to([LETTER_X, y, 0])
        bar = get_stacked_bar(parts, WORD_COLORS, length=BAR_FULL, height=BAR_H)
        bar.shift([BAR_X0, y, 0])
        row = VGroup(lab, bar)
        row.letter, row.bar = letter, bar
        return row

    def _setup_bars_words(self):
        ex = DATA["example"]
        self.letter_rows = [self._letter_row(l, parts, i)
                            for i, (l, parts) in enumerate(ex["top"])]
        for row in self.letter_rows:
            for seg in row.bar.segments:
                seg.save_state()
                seg.stretch(1e-3, dim=0, about_edge=LEFT)
        self.word_cells = _words(self.given)

    def _tint(self, cells, color):
        """The board's tiles at `cells` turning `color` (played on the board itself, so
        its tiles stay its own)."""
        tiles = [self.given.tile(r, c) for r, c in cells]
        start = [t.get_fill_color() for t in tiles]

        def step(_, a):
            for t, c0 in zip(tiles, start):
                t.set_fill(interpolate_color(c0, color, a))
        return UpdateFromAlphaFunc(self.given, step)

    def _word_bars(self, k, run_time):
        self.play(self._tint(self.word_cells[k], WORD_COLORS[k]), run_time=0.6)
        self.play(*[Restore(row.bar.segments[k]) for row in self.letter_rows],
                  run_time=run_time)

    @subscene
    def bars_words(self):
        self._setup_bars_words()
        labels = [row[0] for row in self.letter_rows]
        bars = [row.bar for row in self.letter_rows]
        self.add(*bars)
        self.play(LaggedStart(*[FadeIn(l, shift=UP * 0.3) for l in labels], lag_ratio=0.08),
                  run_time=1.2)
        self._word_bars(0, 1.0)
        self._word_bars(1, 1.0)
        self._word_bars(2, 1.0)

    # h : the vowels go; the consonants move up, four more come up from the bottom
    def _setup_consonants(self):
        ex = DATA["example"]
        have = {row.letter: row for row in self.letter_rows}
        self.vowel_rows = [row for row in self.letter_rows if row.letter in "AEIOU"]
        self.kept, self.new_rows = [], []
        for slot, (l, parts) in enumerate(ex["top_consonants"]):
            if l in have:
                self.kept.append((have[l], ROW_TOP - slot * ROW_PITCH))
            else:
                row = self._letter_row(l, parts, slot).shift(DOWN * OFF)
                self.new_rows.append(row)

    @subscene
    def consonants(self):
        self._setup_consonants()
        self.play(*[FadeOut(r) for r in self.vowel_rows], run_time=0.8)
        self.play(*[row.animate.set_y(y) for row, y in self.kept],
                  *[row.animate.shift(UP * OFF) for row in self.new_rows], run_time=1.4)
        self.letter_rows = [row for row, _ in self.kept] + self.new_rows
        self.vowel_rows = self.kept = self.new_rows = self.word_cells = None

    # i : everything off the top; Top Starting Letters up on the left
    def _setup_title(self):
        self.title = crisp_text("Top Starting Letters", font_size=TITLE_SIZE, color=WHITE,
                                weight=BOLD).move_to(TITLE_AT).shift(DOWN * OFF)

    @subscene
    def title(self):
        self._setup_title()
        leaving = VGroup(self.given, *self.letter_rows)
        self.sfx(WHOOSH_SFX, at=max(0, 1.5 / 2 - WHOOSH_PEAK), gain=WHOOSH_GAIN)
        self.play(leaving.animate.shift(UP * OFF), self.title.animate.shift(UP * OFF),
                  run_time=1.5)
        self.remove(leaving)
        self.given = self.letter_rows = None

    # j-m : the top-consonant pie, slice by slice, an example puzzle for each
    def _setup_t_slice(self):
        names = [l for l, _ in DATA["top_consonant"]]
        values = [v for _, v in DATA["top_consonant"]]
        colors = CATEGORICAL_PALETTE[:len(names) - 1] + [OTHER_COLOR]
        labels = [n if n != "other" else "Other" for n in names]
        self.pie = get_pie_chart(values, colors=colors, labels=labels, radius=PIE_R,
                                 center=PIE_AT, label_font_size=PIE_LABEL,
                                 label_mode=PIE_LABELS)
        self.pie.hide_all()
        self.puzzle = self._example("T")

    def _example(self, letter):
        return _board(DATA["examples"][letter]["answer"], HALF, RIGHT_BOARD).shift(DOWN * OFF)

    def _rise_sfx(self, run_time):
        self.sfx(QUICK_WHOOSH_SFX, at=max(0, run_time / 2 - QUICK_WHOOSH_PEAK),
                 gain=QUICK_WHOOSH_GAIN)

    @subscene
    def t_slice(self):
        self._setup_t_slice()
        self._rise_sfx(1.2)
        self.pie.fan_sectors(self, [0], 1.2, extra=[self.puzzle.animate.shift(UP * OFF)])

    def _swap_puzzle(self, letter):
        old, self.puzzle = self.puzzle, self._example(letter)
        return old, [old.animate.shift(UP * OFF), self.puzzle.animate.shift(UP * OFF)]

    @subscene
    def n_slice(self):
        old, moves = self._swap_puzzle("N")
        self._rise_sfx(1.2)
        self.pie.fan_sectors(self, [1], 1.2, extra=moves)
        self.remove(old)

    @subscene
    def r_slice(self):
        old, moves = self._swap_puzzle("R")
        self._rise_sfx(1.2)
        self.pie.fan_sectors(self, [2], 1.2, extra=moves)
        self.remove(old)

    @subscene
    def rest(self):
        self.pie.fan_sectors(self, [3, 4], 1.0, extra=[self.puzzle.animate.shift(UP * OFF)])
        self.remove(self.puzzle)
        self.puzzle = None

    # n : a blank puzzle with IT'S in it comes up on the right
    @subscene
    def its(self):
        self.puzzle = self._example("S")
        self._rise_sfx(1.2)
        self.play(self.puzzle.animate.shift(UP * OFF), run_time=1.2)

    # o : everything else fades as the IT'S tiles grow to the centre
    def _setup_zoom_its(self):
        chars = {(r, c): ch for r, c, ch in self.puzzle.puzzle}
        cells = next(w for w in _words(self.puzzle)
                     if "".join(chars[rc] for rc in w) == "IT'S")
        self.shape = _tiles("__'_", HALF)
        for tile, (r, c) in zip(self.shape, cells):
            tile.move_to(self.puzzle.tile(r, c))

    @subscene
    def zoom_its(self):
        self._setup_zoom_its()
        self.add(self.shape)
        self.play(FadeOut(self.puzzle), FadeOut(self.pie), FadeOut(self.title),
                  self.shape.animate.scale(ZOOM_TILE / HALF, scale_stroke=True)
                  .move_to(ORIGIN), run_time=1.6)
        self.puzzle = self.pie = self.title = None

    # p : the tiles left; the __'_ words' pie on the right
    def _shape_pie(self, shape, center, radius, font_size):
        s = DATA["shapes"][shape]
        names = [w for w, _ in s["pie"]]
        values = [v for _, v in s["pie"]]
        if s["pie_other"] >= 0.05:
            names.append("Other")
            values.append(s["pie_other"])
        colors = [CATEGORICAL_PALETTE[i % len(CATEGORICAL_PALETTE)]
                  for i in range(len(s["pie"]))]
        if len(names) > len(s["pie"]):
            colors.append(OTHER_COLOR)
        return get_pie_chart(values, colors=colors, labels=names, radius=radius,
                             center=center, label_font_size=font_size,
                             label_mode=PIE_LABELS)

    def _setup_its_pie(self):
        self.pie = self._shape_pie("__'_", SHAPE_PIE_AT, SHAPE_PIE_R, PIE_LABEL)

    @subscene
    def its_pie(self):
        self._setup_its_pie()
        self.play(self.shape.animate.scale(SIDE_TILE / ZOOM_TILE, scale_stroke=True)
                  .move_to(SHAPE_LEFT), run_time=1.0)
        self.pie.fan_all(self, 1.2)

    # q : the pie off the right; the table of shapes ending in '_
    def _q_y(self, i):
        return Q_TOP - i * Q_PITCH

    def _setup_table_s(self):
        self.q_rows, self.q_cells = [], []
        for i, shape in enumerate(SHAPE_ROWS):
            y = self._q_y(i)
            tiles = _tiles(shape, Q_TILE)
            tiles.move_to([0, y, 0]).align_to(np.array([Q_RIGHT, 0, 0]), RIGHT)
            s = DATA["shapes"][shape]
            cell = crisp_text(f"{s['top_letter']} {_pct(s['top_pct'])}",
                              font_size=CELL_SIZE, color=WHITE).move_to([Q_CELL_X, y, 0])
            self.q_rows.append(tiles)
            self.q_cells.append(cell)
        self.q_header = crisp_text("Most Common Letter", font_size=CELL_SIZE, color=WHITE,
                                   weight=BOLD).move_to([Q_CELL_X, Q_HEADER_Y, 0])
        left = self.q_rows[-1].get_left()[0] - STRIPE_PAD
        right = self.q_header.get_right()[0] + STRIPE_PAD
        self.q_stripes = row_stripes([self._q_y(i) for i in range(len(SHAPE_ROWS))],
                                     left, right, Q_PITCH).set_z_index(-1)

    @subscene
    def table_s(self):
        self._setup_table_s()
        mine = SHAPE_ROWS.index("__'_")
        target = self.q_rows[mine]
        self.sfx(WHOOSH_SFX, at=max(0, 1.2 / 2 - WHOOSH_PEAK), gain=WHOOSH_GAIN)
        self.play(self.pie.animate.shift(RIGHT * 2 * OFF),
                  self.shape.animate.scale(Q_TILE / SIDE_TILE, scale_stroke=True)
                  .move_to(target), run_time=1.2)
        self.remove(self.pie, self.shape)
        self.add(target)
        self.pie = self.shape = None
        self.play(FadeIn(self.q_header), FadeIn(self.q_cells[mine]), run_time=0.8)
        stripe_of = dict(zip(range(1, len(SHAPE_ROWS), 2), self.q_stripes))
        parts = [VGroup(*([self.q_rows[i]] if i != mine else []),
                        *([self.q_cells[i]] if i != mine else []),
                        *([stripe_of[i]] if i in stripe_of else []))
                 for i in range(len(SHAPE_ROWS))]
        self.play(LaggedStart(*[FadeIn(p, shift=UP * 0.3) for p in parts], lag_ratio=0.12),
                  run_time=1.6)

    # r : all but 3-1 and 1-1 go; they move to the tops of their halves; the 3-1 pie
    def _setup_pie_31(self):
        self.pie31 = self._shape_pie("___'_", np.array([-R_PIE_X, R_PIE_Y, 0]), R_PIE_R,
                                     R_LABEL)
        self.pie11 = self._shape_pie("_'_", np.array([R_PIE_X, R_PIE_Y, 0]), R_PIE_R,
                                     R_LABEL)

    @subscene
    def pie_31(self):
        self._setup_pie_31()
        i31, i11 = SHAPE_ROWS.index("___'_"), SHAPE_ROWS.index("_'_")
        self.s31, self.s11 = self.q_rows[i31], self.q_rows[i11]
        going = [m for i, m in enumerate(self.q_rows) if i not in (i31, i11)]
        self.play(*[FadeOut(m) for m in going + self.q_cells],
                  FadeOut(self.q_header), FadeOut(self.q_stripes),
                  self.s31.animate.move_to([-4.0, HALF_TOP, 0]),
                  self.s11.animate.move_to([4.0, HALF_TOP, 0]), run_time=1.2)
        self.q_rows = self.q_cells = self.q_header = self.q_stripes = None
        self.pie31.fan_all(self, 1.2)

    # s : the 1-1 pie
    @subscene
    def pie_11(self):
        self.pie11.fan_all(self, 1.2)

    # t : all off the top; the four '__ shapes up in a 2x2 grid
    def _setup_grid_2(self):
        self.grid_shapes = [_tiles(s, Q_TILE).move_to(at).shift(DOWN * OFF)
                            for s, at in zip(GRID_SHAPES, GRID_AT)]
        self.grid_pies = [self._shape_pie(s, at + UP * GRID_PIE_DY, GRID_PIE_R, GRID_LABEL)
                          for s, at in zip(GRID_SHAPES, GRID_AT)]

    @subscene
    def grid_2(self):
        self._setup_grid_2()
        leaving = VGroup(self.s31, self.s11, self.pie31, self.pie11)
        self.sfx(WHOOSH_SFX, at=max(0, 1.5 / 2 - WHOOSH_PEAK), gain=WHOOSH_GAIN)
        self.play(leaving.animate.shift(UP * OFF),
                  *[s.animate.shift(UP * OFF) for s in self.grid_shapes], run_time=1.5)
        self.remove(leaving)
        self.s31 = self.s11 = self.pie31 = self.pie11 = None

    # u-x : each shape's pie
    @subscene
    def pie_12(self):
        self.grid_pies[0].fan_all(self, 1.2)

    @subscene
    def pie_22(self):
        self.grid_pies[1].fan_all(self, 1.2)

    @subscene
    def pie_32(self):
        self.grid_pies[2].fan_all(self, 1.2)

    @subscene
    def pie_42(self):
        self.grid_pies[3].fan_all(self, 1.2)
