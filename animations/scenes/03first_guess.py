"""Scene 03: the first guess of the first round. Every puzzle in the sample as a board;
the letters most likely in a word of each length; a puzzle's likeliest letters, word by
word, assuming independence; the model's top consonant over every puzzle, with an
example puzzle for each; then what an apostrophe tells you.

Follows talking head THB, so it opens with 03a's board already on screen; THC follows,
so it ends with the 2x2 pies up.

BEAT MAP
  a boards      — the first puzzle's board is one board of a large grid; the whole grid
                  shrinks to fit the frame (a pure zoom about one fixed point), with a
                  whoosh. One near-rectangular grid of every puzzle, row by row in
                  air-date order, the last row short (the user's call: no blocks, no
                  counts), each board its own puzzle's blank tiles. The pitches keep
                  every other board off screen while one fills the frame
  b zoom_in     — the zoom in, with a whoosh, on the one puzzle that is a single 6-letter
                  word (LASSIE), where it sits in the grid
  c to_left     — the rest of the board fades (the board's tiles under the word turn
                  green); then the 6 tiles move to the middle left
  d bars        — the top 5 letters for 6-letter words: bars going up, each letter on a
                  puzzle tile level with the word's tiles
  e table       — the bars go down as their %s fade; the 6 blanks and d's letters move
                  into row 6, the letters turning vowel crimson / consonant blue on the
                  way; then a row per word length 1-10 rises in: the blanks
                  (right-aligned) and the top 5 letters at 1% or more, as tiles in the
                  same colours (no %s: the user's call), the table centred
  f given       — everything off the top as a half-size board (A GIVEN / PUZZLE, blank)
                  comes up from the bottom on the left
  g word_colors — the puzzle's words take their colours, one word at a time: word 1's
                  tiles colour 1, then word 2's, then word 3's (the user, 2026-11-12,
                  not in the script yet: the Doc needs a beat here, or every letter from
                  here on is one off)
  h bars_words  — the top 10 letters by the puzzle's chance in a column on the right;
                  each letter's bar grows by P(in word 1), in word 1's colour; then by
                  P(not in 1) * P(in 2) in word 2's; word 3 the same; then each bar's
                  total % at its end
  i vowel_colors — the vowels turn red and the consonants blue: the letters, not the
                  tiles, in hangman's colours for a light ground (the user's, not in the
                  script yet: the Doc needs a beat here, or every letter from here on
                  is one off)
  j consonants  — the vowels fade; the consonants move up and four more come up from
                  the bottom to make the top 10 consonants
  k title       — everything off the top; "Top Starting Letters" comes up on the left
  l t_slice     — the pie (the model's top consonant over every puzzle) fills its T
                  slice as a blank puzzle where T is the top pick comes up on the right
  m n_slice     — the N slice, the puzzle off the top, the N puzzle up from the bottom
  n r_slice     — the R slice, likewise for R
  o rest        — the S and Other slices, from one origin (fan_group), the puzzle off
                  the top
  p its         — a blank puzzle with IT'S in it comes up on the right
  q zoom_its    — everything else fades quickly (IT'S's tiles lifted off, as c); then
                  the tiles grow and move to the centre
  r its_left    — the tiles move from the centre to the left (the user, 2026-11-12,
                  not in the script yet: the Doc needs a beat here)
  s its_pie     — a pie of the __'_ words on the right
  t table_s     — the pie off the right; the tiles shrink into a table of the shapes
                  ending in '_ (1-1 to 7-1), right-aligned; "Most Common Letter" and
                  S's tile with 100% come in, then the other rows
  u shapes_up   — every row but 3-1 and 1-1 goes; 3-1 moves to the top of the left
                  half, 1-1 to the top of the right
  v pie_31      — the pie of the 3-1 words (split from u, the user, 2026-11-12, not in
                  the script yet: the Doc needs a beat here)
  w pie_11      — the pie of the 1-1 words
  x grid_2      — the pies and shapes off the top; _'__, __'__, ___'__ and ____'__
                  come up in a 2x2 grid, room left under each for its pie
  y pie_12 / z pie_22 / za pie_32 / zb pie_42 — each shape's pie, one a beat

NUMBERS: every one from assets/first_guess_cache.json, written by
assets/first_guess_data.py from math/first_guess.py (regular.ipynb's word-structure
model and its puzzles): the counts, every puzzle's answer (the grid), the by-length
tops, A GIVEN PUZZLE's per-word parts, the top-consonant split, the example puzzles,
and the apostrophe shapes' top letters and words. Every % is shown whole, and a
letter under 1% is left out of e's table (the user's calls).

PIES (the user's notes, 2026-11-05): labels go in a LEGEND column on one side of each
pie (bpkfigures pie_chart `label_mode="legend"`, added for this scene), so a pie's words
stay on its own side; words and letters in a legend are puzzle tiles. Slices that come
in together grow from one origin (fan_group).

EVERY GROUP IS CHECKED TO FIT THE FRAME when it is built (`fits`): an overflow raises
rather than rendering off the edge.

REUSE MAP
  boards                  — assets/board.py `Board.show_puzzle` (blank), scaled with
                            scale_stroke as scoreboard.place_wheel does
  the grid's boards       — `_sheet`: board.py's own frame, outline and tile shapes,
                            drawn as a few big VMobjects (one per colour) so 18,586
                            boards render; boards near the two zoom points show every
                            tile, the rest a green field with a white bar per word
  loose tiles, cells, legend pies — assets/tiles.py (`tiles`, `cell`, `legend_pie`,
                            `fits`, `pct`: promoted from this scene for scene 04), the
                            light green as wide round the tiles as between them
  text                    — crisp_text, white; titles bold
  bar chart (d)           — bpkfigures.bar_graph `get_bar_chart` (labels via
                            label_factory), `grow_bars`, `shrink_bars`; bars LIGHT_BLUE
  stacked bars (g, h)     — bar_graph `get_stacked_bar`, each word's segments grown
                            with Restore from a collapsed state, as `grow_bars(edge=LEFT)`
  colours                 — WORD_COLORS (config.py, shared with 05) / PIE_COLORS: hues far
                            apart (the user asked for colours easier to tell apart), teal
                            (config.py LIGHT_TEAL) where light blue would read as the
                            board's own blue (the user, 2026-11-06); Other MUTED_GREY
  tables (e, q)           — wordle 10word_lengths.py:503's entrance: rows
                            LaggedStart(FadeIn(shift=UP * 0.3), lag 0.12), with
                            bpkfigures.table `row_stripes`
  pies (j-x)              — bpkfigures.pie_chart `get_pie_chart(label_mode="legend")`,
                            `hide_all` + `fan_sectors` / `fan_group` (j-m, with `extra=`),
                            `fan_all` for the rest
  sounds                  — sounds.py BAR_UP (the retro ascend) as bars go up (d; g a step
                            higher per word) and BAR_DOWN (the ascend reversed) as they go
                            down (e), each starting with the bars, which last as long as it; sounds.py MOVE (the
                            tonal whoosh) under each move with no sound of its own
                            (c, e, i, p, s), loudest mid-move; wordle's poof (config.py QUICK_WHOOSH_*, `_poof`) under each
                            quick fade-out on its own (c, i, p); config.py WHOOSH_* under the zoom in (b), the sends off the
                            top (f, i, t) and the pie off (q); QUICK_WHOOSH_* under each
                            puzzle's rise (j-n)

Render:  render 03a --fast
"""
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from bpkfigures.bar_graph import get_bar_chart, grow_bars, shrink_bars, get_stacked_bar
from bpkfigures.table import row_stripes
from bpkfigures.tier_list import VOWEL_INK_COLOR, CONS_INK_COLOR
from assets.board import (Board, layout, TILE_H, TILE_STROKE, FRAME_WIDTH, FRAME_HEIGHT,
                          FRAME_STROKE, FRAME_FILL, OUTLINE_STROKE)
from assets.tiles import tiles, cell, legend_pie, fits, pct

from assets.first_guess_data import load

DATA = load()

# ── a, b: the grid of boards ──────────────────────────────────────────────────
MIN_PITCH_X, MIN_PITCH_Y = 1.15, 1.4   # the least board pitch, in board widths / heights:
                                       # enough that a full-size board has no other on
                                       # screen, with ALONE_CLEAR to spare (checked:
                                       # _alone); the looser direction spreads out to fill
                                       # GRID_W x GRID_H
ALONE_CLEAR = 0.6                      # how far past the frame's edge those neighbours
                                       # sit, so none crawls off in the zoom's last frames
GRID_W, GRID_H = 16.0, 9.0             # the whole frame (the user: no margin)
DETAIL = (20, 14)                      # boards within this many rows / cols of a zoom
                                       # point show every tile
DETAIL_FROM, DETAIL_TO = 0.3, 0.9      # on-screen board widths over which the near
                                       # boards' tiles fade into the plain look

# ── c-e: one word length, then the table ──────────────────────────────────────
WORD_AT = np.array([-4.5, 0, 0])       # c: the 6 tiles at the middle left
BARS_X = 3.6
BARS_W, BARS_H = 6.0, 3.0
TABLE_TOP, TABLE_PITCH = 3.6, 0.8      # e: row 1's y, and the row pitch
TABLE_TILE = 0.55                      # a table tile's scale
BLANKS_RIGHT = -2.2                    # the blanks' right edge
CELL_X0, CELL_DX = -1.3, 0.8           # the five letter tiles' centres (no %s: the user)
CELL_SIZE = 30
STRIPE_PAD = 0.3
MIN_PCT = 1.0                          # e: letters under this % are left out

# ── f-h: A GIVEN PUZZLE ───────────────────────────────────────────────────────
GIVEN_PHRASE = "A GIVEN\nPUZZLE"       # two lines (the user's call)
HALF = 0.5                             # a half-size board
LEFT_BOARD = np.array([-4.0, 0, 0])
RIGHT_BOARD = np.array([4.2, 0, 0])
OFF = 9.5                              # a shift that takes a thing off the top/bottom
LETTER_X = 0.9                         # g: the letter column
BAR_X0, BAR_FULL = 1.4, 5.4            # a bar's left edge, and a 100% bar's length
TOTAL_SIZE, TOTAL_BUFF = 26, 0.15       # each bar's total %, this far past its end
ROW_TOP, ROW_PITCH = 3.4, 0.75
BAR_H = 0.42
LETTER_TILE = 0.55                     # g's letters on tiles (the user's call)
# WORD_COLORS (gold / pink / teal) is config.py's, shared with 05
VOWEL_COLOR, CONS_COLOR = VOWEL_INK_COLOR, CONS_INK_COLOR   # hangman's letters on a light
                                                            # ground: crimson / blue
PIE_COLORS = [ACCENT_GOLD, ManimColor(WHEEL_PINK), ManimColor(LIGHT_TEAL), LIGHT_PURPLE,
              LIGHT_ORANGE]                # teal, not LIGHT_BLUE (config.py LIGHT_TEAL)
OTHER_COLOR = MUTED_GREY

# ── i-m: the top-consonant pie ────────────────────────────────────────────────
TITLE_Y = 3.5
TITLE_SIZE = 44
PIE_Y, PIE_R = -0.5, 1.9
PIE_REGION_X = -3.6                    # the pie and its legend centred here

# ── o-x: apostrophes ──────────────────────────────────────────────────────────
EXAMPLE_LINES = {"T": (2, 2, 2),        # l-p: each example puzzle's lines, as words per
                 "N": (1, 2),           # line (the user's call, 2026-11-22: T on 3
                 "R": (2, 2),           # lines, N, R and S on 2)
                 "S": (2, 2)}
SIDE_TILE = 1.2                       # o: IT'S's tiles at the left
SHAPE_LEFT = np.array([-4.5, 0, 0])
SHAPE_PIE_X, SHAPE_PIE_R = 3.0, 1.7    # p: the pie and its legend centred at this x
SHAPE_ROWS = ["_'_", "__'_", "___'_", "____'_", "_____'_", "______'_", "_______'_"]
Q_TOP, Q_PITCH, Q_TILE = 2.4, 0.85, 0.6
Q_RIGHT = -0.5                         # q: every shape's right edge (right-aligned)
Q_CELL_X = 2.2                         # q: the letter tile's centre (the table is then
                                       # centred as a whole)
HALF_TOP = 3.3                         # r: a shape at the top of its half
R_PIE_Y, R_PIE_R = -0.8, 1.4
GRID_SHAPES = ["_'__", "__'__", "___'__", "____'__"]
GRID_AT = [np.array([-4.0, 3.6, 0]), np.array([4.0, 3.6, 0]),
           np.array([-4.0, -0.3, 0]), np.array([4.0, -0.3, 0])]
GRID_PIE_DY, GRID_PIE_R = -1.95, 1.0
GRID_TILE = 0.38                       # a 2x2 legend's tile scale (bigger keys: the user)
GRID_LABEL, GRID_GAP = 24, 0.5


def _lift(board, cells, scale):
    """Loose tiles over the board's tiles at `cells` (the word's shape, blanks and
    marks), and the board's own tiles there turned green and its marks hidden, so
    nothing is left behind when they move."""
    chars = {(r, c): ch for r, c, ch in board.puzzle}
    shape = "".join("_" if chars[rc].isalnum() else chars[rc] for rc in cells)
    word = tiles(shape, scale)
    word.shift(board.tile(*cells[0]).get_center() - word.cells[0].get_center())
    spots = [board.tile(*rc) for rc in cells]
    for t in spots:
        t.set_fill(BOARD_GREEN)
    for m in board.marks:
        if any(abs(m.get_x() - t.get_x()) < t.width / 2 and abs(m.get_y() - t.get_y()) < t.height / 2
               for t in spots):
            m.set_opacity(0)
    return word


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


def _shape_pie(shape, region_x, y, radius, **kw):
    s = DATA["shapes"][shape]
    names = [w for w, _ in s["pie"]]
    values = [v for _, v in s["pie"]]
    colors = PIE_COLORS[:len(names)]
    if s["pie_other"] >= 0.05:
        names.append("Other")
        values.append(s["pie_other"])
        colors.append(OTHER_COLOR)
    return legend_pie(names, values, colors, region_x, y, radius, what=f"{shape}'s pie", **kw)


# ── the grid of boards ────────────────────────────────────────────────────────
def _shape():
    """(rows, cols): one grid of every puzzle, row by row, the last row short (the
    user's call: no blocks), its shape as close to GRID_W x GRID_H as the least
    pitches make it."""
    n = DATA["n_puzzles"]
    ratio = (GRID_W / GRID_H) * (MIN_PITCH_Y * FRAME_HEIGHT / FRAME_WIDTH) / MIN_PITCH_X
    cols = round(np.sqrt(n * ratio))
    return -(-n // cols), cols


ROWS, COLS = _shape()


def _fill():
    """(board width, pitch x, pitch y) in the fitted grid: the boards as large as the
    least pitches allow, then each pitch opened up so the grid fills GRID_W x GRID_H."""
    bh = FRAME_HEIGHT / FRAME_WIDTH
    cols, rows = COLS, ROWS
    bw = min(GRID_W / ((cols - 1) * MIN_PITCH_X + 1),
             GRID_H / (((rows - 1) * MIN_PITCH_Y + 1) * bh))
    return bw, (GRID_W / bw - 1) / (cols - 1), (GRID_H / (bw * bh) - 1) / (rows - 1)


BW, PITCH_X, PITCH_Y = _fill()
BH = BW * FRAME_HEIGHT / FRAME_WIDTH


def _slot(r, c):
    """A board's centre in the fitted grid."""
    return np.array([(c - (COLS - 1) / 2) * PITCH_X * BW,
                     ((ROWS - 1) / 2 - r) * PITCH_Y * BH, 0.0])


def _slots():
    """Every board's (row, col), in air-date order, row by row."""
    return [(k // COLS, k % COLS) for k in range(DATA["n_puzzles"])]


def _alone():
    """Raise unless a board filling the frame (at the start of a, the end of b) has
    no neighbour within ALONE_CLEAR of the screen: the pitches keep the others off."""
    x = (PITCH_X - 0.5) * FRAME_WIDTH - FRAME_STROKE / 200
    y = (PITCH_Y - 0.5) * FRAME_HEIGHT - FRAME_STROKE / 200
    if x < config.frame_x_radius + ALONE_CLEAR or y < config.frame_y_radius + ALONE_CLEAR:
        raise ValueError(f"a full-size board's neighbours reach the frame: their near "
                         f"edges at x {x:.2f}, y {y:.2f}")


_alone()


SIX = DATA["six_word"]["index"]        # b zooms in on the one puzzle that is a single
TARGET = _slots()[SIX]                 # 6-letter word, where it sits (the user's call)


def _near(a, b):
    return abs(a[0] - b[0]) <= DETAIL[0] and abs(a[1] - b[1]) <= DETAIL[1]


def _layer(points, fill, stroke=None, width=0.0):
    m = VMobject(fill_color=fill, fill_opacity=1 if fill is not None else 0,
                 stroke_color=stroke or BLACK, stroke_width=width * BW / FRAME_WIDTH)
    if points:
        m.set_points(np.concatenate(points))
    return m


def _sheet(skip):
    """(plain, detail): every board but those at the indices in `skip`, as a few big
    VMobjects. `plain`, every board: its frame, a green field and a white bar per word.
    `detail`, drawn over the boards near a zoom point only: a light green field and
    every tile, black-bordered. The zoom fades `detail` out as the boards shrink, so
    near and far boards look the same once small."""
    t = Board()
    k = BW / FRAME_WIDTH
    frame, field = t.frame.points * k, t.outline.points * k
    tile = {}
    for r, row in enumerate(t.tiles):
        for j, m in enumerate(row):
            tile[r, j + t._cols[r]] = m.points * k
    zoom_points = [_slots()[0], TARGET]
    frames, fields, bars, fields_d, greens, whites = [], [], [], [], [], []
    for i, (slot, answer) in enumerate(zip(_slots(), DATA["answers"])):
        if i in skip:
            continue
        p = _slot(*slot)
        try:
            spots = layout(answer)
        except ValueError:
            spots = []
        frames.append(frame + p)
        fields.append(field + p)
        runs = []
        for r, c, _ in spots:
            if runs and runs[-1][0] == r and runs[-1][2] == c - 1:
                runs[-1][2] = c
            else:
                runs.append([r, c, c])
        for r, c0, c1 in runs:
            a, b = tile[r, c0], tile[r, c1]
            left, right = a[:, 0].min(), b[:, 0].max()
            bar = Rectangle(width=right - left, height=TILE_H * k).points
            bars.append(bar + [(left + right) / 2, a[:, 1].mean(), 0] + p)
        if any(_near(slot, z) for z in zoom_points):
            fields_d.append(field + p)
            white = {(r, c) for r, c, _ in spots}
            for rc, pts in tile.items():
                (whites if rc in white else greens).append(pts + p)
    plain = VGroup(_layer(frames, FRAME_FILL, BOARD_GOLD, FRAME_STROKE),
                   _layer(fields, BOARD_GREEN, BLACK, OUTLINE_STROKE),
                   _layer(bars, WHITE))
    detail = VGroup(_layer(fields_d, BOARD_SLIVER, BLACK, OUTLINE_STROKE),
                    _layer(greens, BOARD_GREEN, BLACK, TILE_STROKE),
                    _layer(whites, WHITE, BLACK, TILE_STROKE))
    return plain, detail


def _full_opacity(m):
    """(fill, stroke) opacity of `m` as built, remembered the first time it is asked, so a
    zoom that starts with it faded out (b, after a) still fades it back to full."""
    if not hasattr(m, "full_opacity"):
        m.full_opacity = (m.get_fill_opacity(), m.get_stroke_opacity())
    return m.full_opacity


def _zoom(fixed, boards, p, s0, s1):
    """A zoom from s0 to s1 (0: a board at p fills the frame; 1: the grid fits), about
    the one point that takes p from the frame's centre to its place. `fixed`: mobjects,
    or (mobject, alpha), at their fitted places (their strokes, as they are now, scale
    with the zoom); `boards`: (Board, alpha) at full size at the origin, put at p.
    Anything with an alpha is faded by alpha(the on-screen board width)."""
    k = BW / FRAME_WIDTH
    z0 = 1 / k
    q = p * z0 / (z0 - 1)
    fixed = [f if isinstance(f, tuple) else (f, None) for f in fixed]
    homes = []
    for mob, alpha in fixed:
        for m in mob.get_family():
            if len(m.points):
                homes.append((m, m.points.copy(), m.get_stroke_width(), alpha,
                              *_full_opacity(m)))
    for b, alpha in boards:
        for m in b.get_family():
            if len(m.points):
                homes.append((m, p + m.points * k, m.get_stroke_width() * k, alpha,
                              *_full_opacity(m)))

    def step(_, a):
        z = z0 ** (1 - (s0 + (s1 - s0) * a))
        for m, home, w, alpha, fo, so in homes:
            m.points = q + (home - q) * z
            m.set_stroke(width=w * z, family=False)
            if alpha is not None:
                f = alpha(BW * z)
                m.set_fill(opacity=fo * f, family=False)
                m.set_stroke(opacity=so * f, family=False)

    return UpdateFromAlphaFunc(VGroup(*[f for f, _ in fixed], *[b for b, _ in boards]),
                               step)


def _detail(w):
    """How much of the near boards' tiles show, by the on-screen board width."""
    return float(np.clip((w - DETAIL_FROM) / (DETAIL_TO - DETAIL_FROM), 0, 1))


def _letter_color(letter):
    """Vowel red, consonant blue (Y a consonant, as in the model)."""
    return VOWEL_COLOR if letter in "AEIOU" else CONS_COLOR


def _placed(phrase, slot):
    """A board (blank) at its slot in the fitted grid."""
    return _board(phrase).scale(BW / FRAME_WIDTH, scale_stroke=True).move_to(_slot(*slot))


class FirstGuess(WheelOfFortuneScene):
    """BEAT MAP
    boards      — the board is one of a grid of boards; the grid shrinks to fit
    zoom_in     — in on LASSIE, the one-word board, where it sits
    to_left     — the 6 tiles lift off to the middle left as the board fades
    bars        — the top 5 letters for 6-letter words, bars up, letters on tiles
    table       — the bars down; the lengths 1-10 rise in, d's letters into row 6
    given       — all off the top; A GIVEN / PUZZLE up from the bottom on the left
    word_colors — the puzzle's words take their colours, one at a time
    bars_words  — the top 10 letters; word by word, its part of each bar
    vowel_colors — the vowels red, the consonants blue
    consonants  — the vowels go; the consonants up, four more up from the bottom
    title       — all off the top; Top Starting Letters up on the left
    t_slice     — the T slice; the T puzzle up on the right
    n_slice     — the N slice; T puzzle off the top, N puzzle up
    r_slice     — the R slice; N puzzle off, R puzzle up
    rest        — the S and Other slices; the R puzzle off the top
    its         — the IT'S puzzle up on the right
    zoom_its    — all else fades; IT'S's tiles lift off and grow to the centre
    its_left    — IT'S's tiles move to the left
    its_pie     — the __'_ words' pie on the right
    table_s     — the pie off; the table of shapes ending in '_
    shapes_up   — all but 3-1 and 1-1 go; they move to the tops
    pie_31      — the 3-1 pie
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

    # a : the grid shrinks to fit, the board one of its boards
    def _setup_boards(self):
        self.sheet, self.detail = _sheet(skip={0, SIX})
        self.word_board = _placed(DATA["six_word"]["answer"], TARGET)   # b's board
        self.zoom = _zoom([self.sheet, (self.detail, _detail), self.word_board],
                          [(self.board, None)], _slot(*_slots()[0]), 0, 1)
        self.zoom.interpolate(0)

    @subscene
    def boards(self):
        self._setup_boards()
        self.add(self.sheet, self.detail, self.word_board)
        self.bring_to_front(self.board)
        self.sfx(WHOOSH_SFX, at=max(0, 5.0 / 2 - WHOOSH_PEAK), gain=WHOOSH_GAIN)
        self.play(self.zoom, run_time=5.0)
        self.zoom = None

    # b : the zoom in on the one-word board, where it sits in the grid
    def _setup_zoom_in(self):
        self.zoom = _zoom([self.sheet, (self.detail, _detail), self.board, self.word_board],
                          [], _slot(*TARGET), 1, 0)
        self.zoom.interpolate(0)

    @subscene
    def zoom_in(self):
        self._setup_zoom_in()
        self.sfx(WHOOSH_SFX, at=max(0, 4.0 / 2 - WHOOSH_PEAK), gain=WHOOSH_GAIN)
        self.play(self.zoom, run_time=4.0)
        self.remove(self.sheet, self.detail, self.board)
        self.sheet = self.detail = self.board = self.zoom = None

    # c : the rest of the board fades quickly; then the 6 tiles move to the middle left
    def _setup_to_left(self):
        self.word6 = _lift(self.word_board, _words(self.word_board)[0], 1.0)

    @subscene
    def to_left(self):
        self._setup_to_left()
        self.add(self.word6)
        self._poof(0.8)
        self.play(FadeOut(self.word_board), run_time=0.8)
        self.word_board = None
        move = 1.0                       # the move, and its sound centred on it
        self._move_sfx(move)
        self.play(self.word6.animate.move_to(WORD_AT), run_time=move)

    # d : the top 5 letters for 6-letter words, bars going up, letters on tiles
    def _setup_bars(self):
        items = [(l, v) for l, v in DATA["by_length"]["6"]]
        self.chart = get_bar_chart(items, center=[BARS_X, 0, 0], width=BARS_W,
                                   height=BARS_H, bar_color=LIGHT_BLUE, ink_color=WHITE,
                                   value_labels=True, value_fmt=pct,
                                   label_factory=lambda s: tiles(s, 1.0),
                                   value_factory=lambda v: crisp_text(
                                       pct(v), font_size=CELL_SIZE, color=WHITE))
        # the letters level with the word's tiles
        self.chart.shift(UP * (WORD_AT[1] - self.chart.labels[0].get_y()))
        fits(self.chart, "d's chart")

    @subscene
    def bars(self):
        self._setup_bars()
        rise = 0.85                      # the bars' rise: as long as their sound (ascend)
        self._bars_up(0, rise)
        grow_bars(self, self.chart.bars, rise, lag=0.08,
                  extra=[FadeIn(self.chart.labels), FadeIn(self.chart.values)])

    # e : the bars down; the table rises in, d's letters and %s into row 6
    def _row_y(self, n):
        return TABLE_TOP - (n - 1) * TABLE_PITCH

    def _setup_table(self):
        self.table_rows, self.table_cells = {}, {}
        for n in range(1, 11):
            y = self._row_y(n)
            blanks = tiles("_" * n, TABLE_TILE)
            blanks.move_to([0, y, 0]).align_to(np.array([BLANKS_RIGHT, 0, 0]), RIGHT)
            cells = VGroup()
            for l, v in DATA["by_length"][str(n)]:
                if v < MIN_PCT:
                    continue
                c = tiles(l, TABLE_TILE).move_to([CELL_X0 + len(cells) * CELL_DX, y, 0])
                c.cells[0][1].set_color(_letter_color(l))
                cells.add(c)
            self.table_rows[n], self.table_cells[n] = blanks, cells
        # centred, now there are no %s (the user's call)
        body = VGroup(*self.table_rows.values(), *self.table_cells.values())
        body.shift(LEFT * body.get_x())
        right = max(c.get_right()[0] for cs in self.table_cells.values() for c in cs)
        stripes = row_stripes([self._row_y(n) for n in range(1, 11)],
                              self.table_rows[10].get_left()[0] - STRIPE_PAD,
                              right + STRIPE_PAD, TABLE_PITCH)
        stripes.set_z_index(-1)
        stripe_of = dict(zip(range(2, 11, 2), stripes))
        self.table_parts = [VGroup(*([self.table_rows[n], self.table_cells[n]] if n != 6 else []),
                                   *([stripe_of[n]] if n in stripe_of else []))
                            for n in range(1, 11)]
        fits(VGroup(*self.table_rows.values(), *self.table_cells.values(), stripes), "e's table")

    @subscene
    def table(self):
        self._setup_table()
        fall = 0.85                      # the bars' fall: as long as their sound (ascend-rev)
        self._bars_down(fall)
        shrink_bars(self, self.chart.bars, fall,
                    extra=[FadeOut(v) for v in self.chart.values])
        self.remove(*self.chart.bars)
        row6 = self.table_cells[6]
        movers = [self.word6.animate.scale(TABLE_TILE, scale_stroke=True)
                  .move_to(self.table_rows[6])]
        for lab, target in zip(self.chart.labels, row6):
            # each letter takes its vowel / consonant colour on the way into place
            to = lab.copy().scale(TABLE_TILE, scale_stroke=True).move_to(target)
            to.cells[0][1].set_color(target.cells[0][1].get_color())
            movers.append(Transform(lab, to))
        move = 1.2                       # the move, and its sound centred on it
        self._move_sfx(move)
        self.play(*movers, run_time=move)
        self.play_items(self.table_parts, run_time=1.06, lag_ratio=0.36)   # 0.25s fades
        # the movers were played as parts, so the scene holds them on their own too
        self.remove(self.word6, self.chart, *self.chart.labels, *self.chart.values)
        self.add(self.table_rows[6], row6)
        self.word6 = self.chart = None
        self.table_all = VGroup(*self.table_parts, self.table_rows[6], row6)
        self.table_parts = self.table_rows = self.table_cells = None

    # f : everything off the top; A GIVEN / PUZZLE up from the bottom on the left
    def _setup_given(self):
        self.given = _board(GIVEN_PHRASE, HALF, LEFT_BOARD).shift(DOWN * OFF)

    @subscene
    def given(self):
        self._setup_given()
        self.sfx(WHOOSH_SFX, at=max(0, 1.5 / 2 - WHOOSH_PEAK), gain=WHOOSH_GAIN)
        self.play(self.table_all.animate.shift(UP * OFF),
                  self.given.animate.shift(UP * OFF), run_time=1.5)
        self.remove(self.table_all)
        self.table_all = None

    def _letter_row(self, letter, parts, slot, color=None):
        """A letter on its tile (the letter `color` if given), its stacked bar, and the
        bar's total % at its end."""
        y = ROW_TOP - slot * ROW_PITCH
        lab = tiles(letter, LETTER_TILE).move_to([LETTER_X, y, 0])
        if color is not None:
            lab.cells[0][1].set_color(color)
        bar = get_stacked_bar(parts, WORD_COLORS, length=BAR_FULL, height=BAR_H)
        bar.shift([BAR_X0, y, 0])
        total = crisp_text(pct(100 * sum(parts)), font_size=TOTAL_SIZE, color=WHITE)
        total.next_to([BAR_X0 + sum(parts) * BAR_FULL, y, 0], RIGHT, buff=TOTAL_BUFF)
        row = fits(VGroup(lab, bar, total), f"{letter}'s row")
        row.letter, row.tile, row.bar, row.total = letter, lab, bar, total
        return row

    def _setup_bars_words(self):
        ex = DATA["example"]
        self.letter_rows = [self._letter_row(l, parts, i)
                            for i, (l, parts) in enumerate(ex["top"])]
        for row in self.letter_rows:
            for seg in row.bar.segments:
                seg.save_state()
                seg.stretch(1e-3, dim=0, about_edge=LEFT)
                seg.set_fill(opacity=0)     # the sliver hidden until its part grows

    def _tint(self, cells, color, run_time):
        """The board's tiles at `cells` turning `color` (played on the board itself, so
        its tiles stay its own)."""
        tiles = [self.given.tile(r, c) for r, c in cells]
        start = [t.get_fill_color() for t in tiles]

        def step(_, a):
            for t, c0 in zip(tiles, start):
                t.set_fill(interpolate_color(c0, color, a))
        return UpdateFromAlphaFunc(self.given, step, run_time=run_time)

    def _word_bars(self, k, run_time):
        """Word k's part of each bar grows, in its colour, with the retro ascend, 2
        semitones higher for each word."""
        self._bars_up(k, run_time)
        for row in self.letter_rows:
            row.bar.segments[k].set_fill(opacity=1)
        self.play(*[Restore(row.bar.segments[k]) for row in self.letter_rows],
                  run_time=run_time)

    # g : the puzzle's words take their colours, one at a time
    @subscene
    def word_colors(self):
        self.word_cells = _words(self.given)
        self.play(self._tint(self.word_cells[0], WORD_COLORS[0], run_time=0.6), run_time=0.6)
        self.play(self._tint(self.word_cells[1], WORD_COLORS[1], run_time=0.6), run_time=0.6)
        self.play(self._tint(self.word_cells[2], WORD_COLORS[2], run_time=0.6), run_time=0.6)

    # h : the top 10 letters, then word by word its part of each bar
    @subscene
    def bars_words(self):
        self._setup_bars_words()
        labels = [row[0] for row in self.letter_rows]
        bars = [row.bar for row in self.letter_rows]
        self.add(*bars)
        self.play_items(labels, run_time=0.75, lag_ratio=0.22)   # 0.25s fades
        self._word_bars(0, run_time=0.85)
        self._word_bars(1, run_time=0.76)
        self._word_bars(2, run_time=0.67)
        self.play(*[FadeIn(row.total) for row in self.letter_rows], run_time=0.6)

    # i : the vowels turn red and the consonants blue (the letters, as hangman's)
    @subscene
    def vowel_colors(self):
        self.play(*[row.tile.cells[0][1].animate.set_color(_letter_color(row.letter))
                    for row in self.letter_rows], run_time=0.8)

    # j : the vowels go; the consonants move up, four more come up from the bottom
    def _setup_consonants(self):
        ex = DATA["example"]
        have = {row.letter: row for row in self.letter_rows}
        self.vowel_rows = [row for row in self.letter_rows if row.letter in "AEIOU"]
        self.kept, self.new_rows = [], []
        for slot, (l, parts) in enumerate(ex["top_consonants"]):
            if l in have:
                self.kept.append((have[l], ROW_TOP - slot * ROW_PITCH))
            else:
                row = self._letter_row(l, parts, slot, _letter_color(l)).shift(DOWN * OFF)
                self.new_rows.append(row)

    @subscene
    def consonants(self):
        self._setup_consonants()
        self._poof(0.8)
        self.play(*[FadeOut(r) for r in self.vowel_rows], run_time=0.8)
        move = 1.4                       # the move, and its sound centred on it
        self._move_sfx(move)
        self.play(*[row.animate.set_y(y) for row, y in self.kept],
                  *[row.animate.shift(UP * OFF) for row in self.new_rows], run_time=move)
        self.letter_rows = [row for row, _ in self.kept] + self.new_rows
        self.vowel_rows = self.kept = self.new_rows = self.word_cells = None

    # k : everything off the top; Top Starting Letters up on the left
    def _setup_title(self):
        names = [l for l, _ in DATA["top_consonant"]]
        values = [v for _, v in DATA["top_consonant"]]
        colors = PIE_COLORS[:len(names) - 1] + [OTHER_COLOR]
        labels = [n if n != "other" else "Other" for n in names]
        self.pie = legend_pie(labels, values, colors, PIE_REGION_X, PIE_Y, PIE_R, side="left",
                        what="the top-consonant pie")
        self.pie.hide_all()
        self.title = crisp_text("Top Starting Letters", font_size=TITLE_SIZE, color=WHITE,
                                weight=BOLD).move_to([PIE_REGION_X, TITLE_Y, 0])
        fits(self.title, "the title")
        self.title.shift(DOWN * OFF)

    @subscene
    def title(self):
        self._setup_title()
        leaving = VGroup(self.given, *self.letter_rows)
        self.sfx(WHOOSH_SFX, at=max(0, 1.5 / 2 - WHOOSH_PEAK), gain=WHOOSH_GAIN)
        self.play(leaving.animate.shift(UP * OFF), self.title.animate.shift(UP * OFF),
                  run_time=1.5)
        self.remove(leaving)
        self.given = self.letter_rows = None

    # l-o : the top-consonant pie, slice by slice, an example puzzle for each
    def _example(self, letter):
        words = DATA["examples"][letter]["answer"].split()
        per_line = EXAMPLE_LINES[letter]
        if sum(per_line) != len(words):
            raise ValueError(f"EXAMPLE_LINES[{letter!r}] does not cover {words}")
        lines, at = [], 0
        for n in per_line:
            lines.append(" ".join(words[at:at + n]))
            at += n
        b = _board("\n".join(lines), HALF, RIGHT_BOARD)
        fits(b, f"the {letter} puzzle")
        return b.shift(DOWN * OFF)

    def _bars_up(self, step, run_time):
        """Bars going up: sounds.py's BAR_UP, `step` 2-semitone steps up, starting as the
        bars start; each bar run_time is its sound's length, so the two end together
        (the user's call, 2026-11-06). `run_time` is unused, kept so a call names it."""
        name, gain, _ = BAR_UP[step]
        self.sfx(name, gain=gain)

    def _bars_down(self, run_time):
        """Bars going down: the ascend reversed, starting as they start; the fall is as
        long as the sound, so it swells to its end as they land."""
        name, gain, _ = BAR_DOWN
        self.sfx(name, gain=gain)

    def _move_sfx(self, run_time):
        """A move with no sound of its own: sounds.py's MOVE (the tonal whoosh), loudest at
        the middle of its `run_time` (the user's call)."""
        name, gain, peak = MOVE
        self.sfx(name, at=max(0, run_time / 2 - peak), gain=gain)

    def _poof(self, run_time):
        """A quick fade-out's sound: wordle's poof (its VANISH_SFX, 11pop_quiz.py `poof`),
        which is config.py's QUICK_WHOOSH_*, loudest mid-fade (the user's call)."""
        self.sfx(QUICK_WHOOSH_SFX, at=max(0, run_time / 2 - QUICK_WHOOSH_PEAK),
                 gain=QUICK_WHOOSH_GAIN)

    def _rise_sfx(self, run_time):
        self.sfx(QUICK_WHOOSH_SFX, at=max(0, run_time / 2 - QUICK_WHOOSH_PEAK),
                 gain=QUICK_WHOOSH_GAIN)

    @subscene
    def t_slice(self):
        self.puzzle = self._example("T")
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
        self.pie.fan_group(self, [3, 4], 1.0, extra=[self.puzzle.animate.shift(UP * OFF)])
        self.remove(self.puzzle)
        self.puzzle = None

    # p : a blank puzzle with IT'S in it comes up on the right
    @subscene
    def its(self):
        self.puzzle = self._example("S")
        self._rise_sfx(1.2)
        self.play(self.puzzle.animate.shift(UP * OFF), run_time=1.2)

    # q : IT'S's tiles lift off and grow to the centre as everything else fades
    def _setup_zoom_its(self):
        chars = {(r, c): ch for r, c, ch in self.puzzle.puzzle}
        cells = next(w for w in _words(self.puzzle)
                     if "".join(chars[rc] for rc in w) == "IT'S")
        self.shape = _lift(self.puzzle, cells, HALF)

    @subscene
    def zoom_its(self):
        self._setup_zoom_its()
        self.add(self.shape)
        self._poof(0.8)
        self.play(FadeOut(self.puzzle), FadeOut(self.pie), FadeOut(self.title),
                  run_time=0.8)
        move = 1.2                       # the move, and its sound centred on it
        self._move_sfx(move)
        self.play(self.shape.animate.scale(SIDE_TILE / HALF, scale_stroke=True)
                  .move_to(ORIGIN), run_time=move)
        self.puzzle = self.pie = self.title = None

    # r : IT'S's tiles move from the centre to the left
    @subscene
    def its_left(self):
        move = 1.0                       # the move, and its sound centred on it
        self._move_sfx(move)
        self.play(self.shape.animate.move_to(SHAPE_LEFT), run_time=move)

    # s : the __'_ words' pie on the right
    @subscene
    def its_pie(self):
        self.pie = _shape_pie("__'_", SHAPE_PIE_X, 0, SHAPE_PIE_R)
        self.pie.fan_all(self, 1.2)

    # t : the pie off the right; the table of shapes ending in '_
    def _q_y(self, i):
        return Q_TOP - i * Q_PITCH

    def _setup_table_s(self):
        self.q_rows, self.q_cells = [], []
        for i, shape in enumerate(SHAPE_ROWS):
            y = self._q_y(i)
            row = tiles(shape, Q_TILE)
            row.move_to([0, y, 0]).align_to(np.array([Q_RIGHT, 0, 0]), RIGHT)
            s = DATA["shapes"][shape]
            c = cell(s["top_letter"], pct(s["top_pct"]), Q_TILE, CELL_SIZE)
            c.shift([Q_CELL_X - c.tile.get_x(), y - c.tile.get_y(), 0])
            self.q_rows.append(row)
            self.q_cells.append(c)
        body = VGroup(*self.q_rows, *self.q_cells)
        body.shift(LEFT * body.get_x())                 # the table centred under its title
        # the title as every title here: 03j's and 04's look, centred
        self.q_header = crisp_text("Most Common Letter", font_size=TITLE_SIZE, color=WHITE,
                                   weight=BOLD).move_to([0, TITLE_Y, 0])
        left = body.get_left()[0] - STRIPE_PAD
        right = body.get_right()[0] + STRIPE_PAD
        self.q_stripes = row_stripes([self._q_y(i) for i in range(len(SHAPE_ROWS))],
                                     left, right, Q_PITCH).set_z_index(-1)
        fits(VGroup(*self.q_rows, *self.q_cells, self.q_header, self.q_stripes),
              "q's table")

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
        self.play_items([VGroup(self.q_header, self.q_cells[mine])], run_time=0.8,
                        shift=ORIGIN)
        stripe_of = dict(zip(range(1, len(SHAPE_ROWS), 2), self.q_stripes))
        parts = [VGroup(*([self.q_rows[i], self.q_cells[i]] if i != mine else []),
                        *([stripe_of[i]] if i in stripe_of else []))
                 for i in range(len(SHAPE_ROWS))]
        self.play_items(parts, run_time=0.92, lag_ratio=0.45)   # 0.25s fades

    # u : all but 3-1 and 1-1 go; they move to the tops of their halves
    @subscene
    def shapes_up(self):
        i31, i11 = SHAPE_ROWS.index("___'_"), SHAPE_ROWS.index("_'_")
        self.s31, self.s11 = self.q_rows[i31], self.q_rows[i11]
        going = [m for i, m in enumerate(self.q_rows) if i not in (i31, i11)]
        move = 1.2                       # the move, and its sound centred on it
        self._move_sfx(move)
        self.play(*[FadeOut(m) for m in going + self.q_cells],
                  FadeOut(self.q_header), FadeOut(self.q_stripes),
                  self.s31.animate.move_to([-4.0, HALF_TOP, 0]),
                  self.s11.animate.move_to([4.0, HALF_TOP, 0]), run_time=move)
        self.q_rows = self.q_cells = self.q_header = self.q_stripes = None

    # v : the 3-1 pie
    def _setup_pie_31(self):
        self.pie31 = _shape_pie("___'_", -4.0, R_PIE_Y, R_PIE_R)
        self.pie11 = _shape_pie("_'_", 4.0, R_PIE_Y, R_PIE_R)

    @subscene
    def pie_31(self):
        self._setup_pie_31()
        self.pie31.fan_all(self, 1.2)

    # w : the 1-1 pie
    @subscene
    def pie_11(self):
        self.pie11.fan_all(self, 1.2)

    # x : all off the top; the four '__ shapes up in a 2x2 grid
    def _setup_grid_2(self):
        self.grid_shapes = [tiles(s, Q_TILE).move_to(at).shift(DOWN * OFF)
                            for s, at in zip(GRID_SHAPES, GRID_AT)]
        self.grid_pies = [_shape_pie(s, at[0], at[1] + GRID_PIE_DY, GRID_PIE_R,
                                     scale=GRID_TILE, size=GRID_LABEL, gap=GRID_GAP)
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

    # y-zb : each shape's pie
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
