"""Scene 03: the first guess of the first round. Every puzzle in the sample as a board;
the letters most likely in a word of each length; a puzzle's likeliest letters, word by
word, assuming independence; the model's top consonant over every puzzle, with an
example puzzle for each; then what an apostrophe tells you.

Follows talking head THB, so it opens with 03a's board already on screen; THC follows,
so it ends with the 2x2 pies up.

BEAT MAP
  a boards      — the first puzzle's board is one board of a large grid; the whole grid
                  shrinks to fit the frame (a pure zoom about one fixed point). 4x5
                  blocks of 25x40 boards, each board its own puzzle's blank tiles, in
                  air-date order: the top-left block holds "18,586 Puzzles / 6,291
                  Episodes", which fades in after; the other 19 hold the boards, the last
                  only 586
  b zoom_in     — the text fades; the zoom back in, on a board in the middle of the
                  grid, with a whoosh; while it is still small it becomes a board with a
                  single 6-letter word
  c to_left     — the 6 tiles lift off (the board's tiles under them turn green) and
                  move to the middle left as the rest of the board fades
  d bars        — the top 5 letters for 6-letter words: bars going up, each letter on a
                  puzzle tile level with the word's tiles
  e table       — the bars go down; a row per word length 1-10 rises in: the blanks
                  (right-aligned) and the top 5 letters at 1% or more, each a tile and
                  its %; the 6 blanks, d's letters and their %s move into row 6
  f given       — everything off the top as a half-size board (A GIVEN / PUZZLE, blank)
                  comes up from the bottom on the left
  g bars_words  — the top 10 letters by the puzzle's chance in a column on the right;
                  word 1's tiles turn colour 1 and each letter's bar grows by P(in word
                  1); word 2 in colour 2, the bars extended by P(not in 1) * P(in 2);
                  word 3 the same
  h consonants  — the vowels fade; the consonants move up and four more come up from
                  the bottom to make the top 10 consonants
  i title       — everything off the top; "Top Starting Letters" comes up on the left
  j t_slice     — the pie (the model's top consonant over every puzzle) fills its T
                  slice as a blank puzzle where T is the top pick comes up on the right
  k n_slice     — the N slice, the puzzle off the top, the N puzzle up from the bottom
  l r_slice     — the R slice, likewise for R
  m rest        — the S and Other slices, from one origin (fan_group), the puzzle off
                  the top
  n its         — a blank puzzle with IT'S in it comes up on the right
  o zoom_its    — IT'S's tiles lift off and grow, moving to the left, as everything else
                  fades
  p its_pie     — a pie of the __'_ words on the right
  q table_s     — the pie off the right; the tiles shrink into a table of the shapes
                  ending in '_ (1-1 to 7-1), right-aligned; "Most Common Letter" and
                  S's tile with 100% come in, then the other rows
  r pie_31      — every row but 3-1 and 1-1 goes; 3-1 moves to the top of the left
                  half, 1-1 to the top of the right; the pie of the 3-1 words
  s pie_11      — the pie of the 1-1 words
  t grid_2      — the pies and shapes off the top; _'__, __'__, ___'__ and ____'__
                  come up in a 2x2 grid, room left under each for its pie
  u pie_12 / v pie_22 / w pie_32 / x pie_42 — each shape's pie, one a beat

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

EVERY GROUP IS CHECKED TO FIT THE FRAME when it is built (`_fits`): an overflow raises
rather than rendering off the edge.

REUSE MAP
  boards                  — assets/board.py `Board.show_puzzle` (blank), scaled with
                            scale_stroke as scoreboard.place_wheel does
  the grid's boards       — `_sheet`: board.py's own frame, outline and tile shapes,
                            drawn as a few big VMobjects (one per colour) so 18,586
                            boards render; boards near the two zoom points show every
                            tile, the rest a green field with a white bar per word
  loose tiles             — `_tiles`: board.py's tile and glyph (`Board._glyph`), with
                            the light green (BOARD_SLIVER) between and around them at
                            the board's own width. A candidate to promote into board.py
  text                    — crisp_text, white; titles bold
  bar chart (d)           — bpkfigures.bar_graph `get_bar_chart` (labels via
                            label_factory), `grow_bars`, `shrink_bars`; bars LIGHT_BLUE
  stacked bars (g, h)     — bar_graph `get_stacked_bar`, each word's segments grown
                            with Restore from a collapsed state, as `grow_bars(edge=LEFT)`
  colours                 — WORD_COLORS / PIE_COLORS: bpkfigures style's LIGHT_PALETTE,
                            hues far apart (the user asked for colours easier to tell
                            apart); Other MUTED_GREY
  tables (e, q)           — wordle 10word_lengths.py:503's entrance: rows
                            LaggedStart(FadeIn(shift=UP * 0.3), lag 0.12), with
                            bpkfigures.table `row_stripes`
  pies (j-x)              — bpkfigures.pie_chart `get_pie_chart(label_mode="legend")`,
                            `hide_all` + `fan_sectors` / `fan_group` (j-m, with `extra=`),
                            `fan_all` for the rest
  sounds                  — config.py WHOOSH_* under the zoom in (b), the sends off the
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
from bpkfigures.pie_chart import get_pie_chart
from bpkfigures.table import row_stripes
from assets.board import (Board, layout, TILE_W, TILE_H, TILE_GAP, TILE_STROKE,
                          MARK_FONT_SIZE, LETTER_FONT_SIZE, FRAME_WIDTH, FRAME_HEIGHT,
                          FRAME_STROKE, FRAME_FILL, OUTLINE_STROKE)

from assets.first_guess_data import load

DATA = load()

FIT_MARGIN = 0.12                      # how close to the frame's edge anything may come

# ── a, b: the grid of boards ──────────────────────────────────────────────────
BLOCK_ROWS, BLOCK_COLS = 4, 5          # the script's 4x5 grid of blocks (rows x cols)
BOARD_ROWS, BOARD_COLS = 25, 40        # each block 25x40 boards (rows x cols)
PITCH_X, PITCH_Y = 1.12, 1.25          # board pitch, in board widths / board heights
BLOCK_GAP = 2                          # pitches of space between blocks
GRID_W, GRID_H = 15.4, 8.4             # the grid fits inside this
TEXT_BLOCK = (0, 0)                    # the block holding the counts
TEXT_FILL = 0.8                        # the counts fill this much of their block
TARGET = (2, 2, 12, 20)                # b zooms in on this board (block row, block col,
                                       # row, col): the middle of the grid
DETAIL = (20, 14)                      # boards within this many rows / cols of a zoom
                                       # point show every tile
DETAIL_FROM, DETAIL_TO = 0.3, 0.9      # on-screen board widths over which the near
                                       # boards' tiles fade into the plain look
SWAP_FROM, SWAP_TO = 0.15, 0.6         # b: on-screen board widths over which the middle
                                       # board becomes the one-word board
SINGLE_WORD = "XXXXXX"                 # b: one 6-letter word, never shown

# ── c-e: one word length, then the table ──────────────────────────────────────
WORD_AT = np.array([-4.5, 0, 0])       # c: the 6 tiles at the middle left
BARS_X = 3.6
BARS_W, BARS_H = 6.0, 3.0
TABLE_TOP, TABLE_PITCH = 3.6, 0.8      # e: row 1's y, and the row pitch
TABLE_TILE = 0.55                      # a table tile's scale
BLANKS_RIGHT = -2.2                    # the blanks' right edge
CELL_X0, CELL_DX = -1.3, 1.65          # the five letter tiles' centres
CELL_SIZE = 30
PCT_BUFF = 0.15                        # a % this far right of its tile
STRIPE_PAD = 0.3
MIN_PCT = 1.0                          # e: letters under this % are left out

# ── f-h: A GIVEN PUZZLE ───────────────────────────────────────────────────────
GIVEN_PHRASE = "A GIVEN\nPUZZLE"       # two lines (the user's call)
HALF = 0.5                             # a half-size board
LEFT_BOARD = np.array([-4.0, 0, 0])
RIGHT_BOARD = np.array([4.2, 0, 0])
OFF = 9.5                              # a shift that takes a thing off the top/bottom
LETTER_X = 0.9                         # g: the letter column
BAR_X0, BAR_FULL = 1.4, 6.2            # a bar's left edge, and a 100% bar's length
ROW_TOP, ROW_PITCH = 3.4, 0.75
BAR_H = 0.42
LETTER_SIZE = 32
WORD_COLORS = [LIGHT_ORANGE, LIGHT_GREEN, LIGHT_PURPLE]
PIE_COLORS = [LIGHT_ORANGE, LIGHT_GREEN, LIGHT_PURPLE, LIGHT_RED, LIGHT_YELLOW]
OTHER_COLOR = MUTED_GREY

# ── i-m: the top-consonant pie ────────────────────────────────────────────────
TITLE_Y = 3.5
TITLE_SIZE = 44
PIE_Y, PIE_R = -0.5, 1.9
PIE_REGION_X = -3.6                    # the pie and its legend centred here
LEGEND_TILE = 0.4                      # a legend word's tile scale
LEGEND_SIZE = 26
LEGEND_GAP = 0.62

# ── o-x: apostrophes ──────────────────────────────────────────────────────────
SIDE_TILE = 1.2                        # o: IT'S's tiles at the left
SHAPE_LEFT = np.array([-4.5, 0, 0])
SHAPE_PIE_X, SHAPE_PIE_R = 3.0, 1.7    # p: the pie and its legend centred at this x
SHAPE_ROWS = ["_'_", "__'_", "___'_", "____'_", "_____'_", "______'_", "_______'_"]
Q_TOP, Q_PITCH, Q_TILE = 2.4, 0.85, 0.6
Q_RIGHT = -0.5                         # q: every shape's right edge (right-aligned)
Q_CELL_X = 2.2                         # q: the letter tile's centre
Q_HEADER_Y = 3.5
HALF_TOP = 3.3                         # r: a shape at the top of its half
R_PIE_Y, R_PIE_R = -0.8, 1.4
GRID_SHAPES = ["_'__", "__'__", "___'__", "____'__"]
GRID_AT = [np.array([-4.0, 3.6, 0]), np.array([4.0, 3.6, 0]),
           np.array([-4.0, -0.3, 0]), np.array([4.0, -0.3, 0])]
GRID_PIE_DY, GRID_PIE_R = -1.95, 1.0
GRID_TILE = 0.3                        # a 2x2 legend's tile scale
GRID_LABEL, GRID_GAP = 20, 0.42


def _pct(v):
    return f"{v:.0f}%"


def _fits(mob, what):
    """Raise if `mob` reaches past the frame's edge, less FIT_MARGIN."""
    x, y = config.frame_x_radius - FIT_MARGIN, config.frame_y_radius - FIT_MARGIN
    l, r = mob.get_left()[0], mob.get_right()[0]
    b, t = mob.get_bottom()[1], mob.get_top()[1]
    if l < -x or r > x or b < -y or t > y:
        raise ValueError(f"{what} does not fit the frame: x {l:.2f}..{r:.2f}, "
                         f"y {b:.2f}..{t:.2f}")
    return mob


# ── loose tiles ───────────────────────────────────────────────────────────────
SLIVER_MARGIN = TILE_GAP - TILE_STROKE / 200   # the light green shown round the tiles
                                               # is as wide as between them


def _tiles(text, scale):
    """A word's tiles on their own, as on a puzzle: white with a black border, `_` a
    blank, a letter or mark shown on its tile, with the board's light green between and
    around them. `.cells` are the tiles (each a VGroup of tile and glyph)."""
    cells = VGroup()
    for i, ch in enumerate(text):
        t = Rectangle(width=TILE_W, height=TILE_H, stroke_color=BLACK,
                      stroke_width=TILE_STROKE, fill_color=WHITE, fill_opacity=1)
        t.move_to(RIGHT * i * (TILE_W + TILE_GAP))
        cell = VGroup(t)
        if ch != "_":
            cell.add(Board._glyph(ch, t, LETTER_FONT_SIZE if ch.isalnum() else MARK_FONT_SIZE))
        cells.add(cell)
    back = Rectangle(width=cells.width - TILE_STROKE / 100 + 2 * SLIVER_MARGIN,
                     height=TILE_H + 2 * SLIVER_MARGIN, fill_color=BOARD_SLIVER,
                     fill_opacity=1, stroke_width=0).move_to(cells)
    g = VGroup(back, cells)
    g.cells, g.back = cells, back
    return g.scale(scale, scale_stroke=True)


def _lift(board, cells, scale):
    """Loose tiles over the board's tiles at `cells` (the word's shape, blanks and
    marks), and the board's own tiles there turned green and its marks hidden, so
    nothing is left behind when they move."""
    chars = {(r, c): ch for r, c, ch in board.puzzle}
    shape = "".join("_" if chars[rc].isalnum() else chars[rc] for rc in cells)
    word = _tiles(shape, scale)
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


def _cell(letter, pct, scale, size):
    """A letter's tile and its %, the % to the tile's right."""
    tile = _tiles(letter, scale)
    p = crisp_text(pct, font_size=size, color=WHITE).next_to(tile, RIGHT, buff=PCT_BUFF)
    g = VGroup(tile, p)
    g.tile, g.pct = tile, p
    return g


class _legend_label:
    """pie_chart's label_factory: a word as puzzle tiles and its % ("Other" as text)."""

    def __init__(self, scale, size):
        self.scale, self.size = scale, size

    def __call__(self, name, pct):
        if name == "Other":
            word = crisp_text("Other", font_size=self.size, color=WHITE)
        else:
            word = _tiles(name, self.scale)
        return VGroup(word, crisp_text(pct, font_size=self.size, color=WHITE)
                      .next_to(word, RIGHT, buff=PCT_BUFF))


def _pie(names, values, colors, region_x, y, radius, *, side="right", scale=LEGEND_TILE,
         size=LEGEND_SIZE, gap=LEGEND_GAP, what="pie"):
    """A pie with its legend on `side`, the two together centred on `region_x`, checked to
    fit the frame. (A PieChart redraws round its own centre, so it is built where it goes:
    once to measure, then at the place.)"""
    kw = dict(colors=colors, labels=names, radius=radius, label_mode="legend",
              legend_side=side, legend_gap=gap, label_factory=_legend_label(scale, size))
    probe = get_pie_chart(values, center=[0, y, 0], **kw)
    dx = region_x - probe.get_center()[0]
    pie = _fits(get_pie_chart(values, center=[dx, y, 0], **kw), what)
    # the pie keeps its label maker only for resize_sectors, which no pie here uses; a
    # class from a scene file cannot be pickled, so it would stop every snapshot
    pie._label_args.pop("label_factory")
    return pie


def _shape_pie(shape, region_x, y, radius, **kw):
    s = DATA["shapes"][shape]
    names = [w for w, _ in s["pie"]]
    values = [v for _, v in s["pie"]]
    colors = PIE_COLORS[:len(names)]
    if s["pie_other"] >= 0.05:
        names.append("Other")
        values.append(s["pie_other"])
        colors.append(OTHER_COLOR)
    return _pie(names, values, colors, region_x, y, radius, what=f"{shape}'s pie", **kw)


# ── the grid of boards ────────────────────────────────────────────────────────
def _board_w():
    """A board's width in the fitted grid."""
    bh = FRAME_HEIGHT / FRAME_WIDTH
    cols = BLOCK_COLS * BOARD_COLS + (BLOCK_COLS - 1) * BLOCK_GAP
    rows = BLOCK_ROWS * BOARD_ROWS + (BLOCK_ROWS - 1) * BLOCK_GAP
    w = (cols - 1) * PITCH_X + 1
    h = ((rows - 1) * PITCH_Y + 1) * bh
    return min(GRID_W / w, GRID_H / h)


BW = _board_w()
BH = BW * FRAME_HEIGHT / FRAME_WIDTH


def _slot(br, bc, r, c):
    """A board's centre in the fitted grid."""
    cols = BLOCK_COLS * BOARD_COLS + (BLOCK_COLS - 1) * BLOCK_GAP
    rows = BLOCK_ROWS * BOARD_ROWS + (BLOCK_ROWS - 1) * BLOCK_GAP
    gx = bc * (BOARD_COLS + BLOCK_GAP) + c
    gy = br * (BOARD_ROWS + BLOCK_GAP) + r
    return np.array([(gx - (cols - 1) / 2) * PITCH_X * BW,
                     ((rows - 1) / 2 - gy) * PITCH_Y * BH, 0.0])


def _slots():
    """Every board's (block row, block col, row, col), in air-date order: block by block
    in reading order, skipping the counts' block, row by row inside a block."""
    blocks = [(br, bc) for br in range(BLOCK_ROWS) for bc in range(BLOCK_COLS)
              if (br, bc) != TEXT_BLOCK]
    out = [(br, bc, k // BOARD_COLS, k % BOARD_COLS)
           for br, bc in blocks for k in range(BOARD_ROWS * BOARD_COLS)]
    return out[:DATA["n_puzzles"]]


def _near(a, b):
    ga = (a[0] * (BOARD_ROWS + BLOCK_GAP) + a[2], a[1] * (BOARD_COLS + BLOCK_GAP) + a[3])
    gb = (b[0] * (BOARD_ROWS + BLOCK_GAP) + b[2], b[1] * (BOARD_COLS + BLOCK_GAP) + b[3])
    return abs(ga[0] - gb[0]) <= DETAIL[0] and abs(ga[1] - gb[1]) <= DETAIL[1]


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


def _counts():
    a, b = _slot(*TEXT_BLOCK, 0, 0), _slot(*TEXT_BLOCK, BOARD_ROWS - 1, BOARD_COLS - 1)
    w, h = abs(b[0] - a[0]) + BW, abs(a[1] - b[1]) + BH
    text = VGroup(crisp_text(f"{DATA['n_puzzles']:,} Puzzles", font_size=40,
                             color=WHITE, weight=BOLD),
                  crisp_text(f"{DATA['n_episodes']:,} Episodes", font_size=40,
                             color=WHITE, weight=BOLD))
    text.arrange(DOWN, buff=0.25)
    text.scale(min(TEXT_FILL * w / text.width, TEXT_FILL * h / text.height))
    return text.move_to((a + b) / 2)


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


def _swap(w):
    """b: how much of the one-word board shows, by the on-screen board width."""
    return float(np.clip((w - SWAP_FROM) / (SWAP_TO - SWAP_FROM), 0, 1))


class FirstGuess(WheelOfFortuneScene):
    """BEAT MAP
    boards      — the board is one of a grid of boards; the grid shrinks to fit; counts
    zoom_in     — the counts go; in on a middle board, which becomes a one-word board
    to_left     — the 6 tiles lift off to the middle left as the board fades
    bars        — the top 5 letters for 6-letter words, bars up, letters on tiles
    table       — the bars down; the lengths 1-10 rise in, d's letters into row 6
    given       — all off the top; A GIVEN / PUZZLE up from the bottom on the left
    bars_words  — the top 10 letters; word by word, its colour and its part of each bar
    consonants  — the vowels go; the consonants up, four more up from the bottom
    title       — all off the top; Top Starting Letters up on the left
    t_slice     — the T slice; the T puzzle up on the right
    n_slice     — the N slice; T puzzle off the top, N puzzle up
    r_slice     — the R slice; N puzzle off, R puzzle up
    rest        — the S and Other slices; the R puzzle off the top
    its         — the IT'S puzzle up on the right
    zoom_its    — all else fades; IT'S's tiles lift off and grow to the left
    its_pie     — the __'_ words' pie on the right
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

    # a : the grid shrinks to fit, the board one of its boards; the counts
    def _setup_boards(self):
        target = _slots().index(TARGET)
        self.sheet, self.detail = _sheet(skip={0, target})
        self.counts = _counts()
        self.middle = _board(DATA["answers"][target])   # b's board, its own puzzle
        self.zoom = _zoom([self.sheet, (self.detail, _detail)], [(self.board, None)],
                          _slot(*_slots()[0]), 0, 1)
        self.zoom.interpolate(0)

    @subscene
    def boards(self):
        self._setup_boards()
        self.add(self.sheet, self.detail)
        self.bring_to_front(self.board)
        self.play(self.zoom, run_time=5.0)
        self.zoom = None
        self.play(FadeIn(self.counts), run_time=0.8)

    # b : the zoom in on a middle board, which becomes a board with one 6-letter word
    def _setup_zoom_in(self):
        self.word_board = _board(SINGLE_WORD)
        p = _slot(*TARGET)
        self.zoom = _zoom([self.sheet, (self.detail, _detail), self.board],
                          [(self.middle, lambda w: 1 - _swap(w)), (self.word_board, _swap)],
                          p, 1, 0)
        self.zoom.interpolate(0)

    @subscene
    def zoom_in(self):
        self._setup_zoom_in()
        self.play(FadeOut(self.counts), run_time=0.6)
        self.add(self.middle, self.word_board)
        self.sfx(WHOOSH_SFX, at=max(0, 4.0 / 2 - WHOOSH_PEAK), gain=WHOOSH_GAIN)
        self.play(self.zoom, run_time=4.0)
        self.remove(self.sheet, self.detail, self.board, self.middle)
        self.sheet = self.detail = self.board = self.middle = self.counts = self.zoom = None

    # c : the 6 tiles lift off to the middle left as the rest of the board fades
    def _setup_to_left(self):
        self.word6 = _lift(self.word_board, _words(self.word_board)[0], 1.0)

    @subscene
    def to_left(self):
        self._setup_to_left()
        self.add(self.word6)
        self.play(FadeOut(self.word_board), self.word6.animate.move_to(WORD_AT),
                  run_time=1.2)
        self.word_board = None

    # d : the top 5 letters for 6-letter words, bars going up, letters on tiles
    def _setup_bars(self):
        items = [(l, v) for l, v in DATA["by_length"]["6"]]
        self.chart = get_bar_chart(items, center=[BARS_X, 0, 0], width=BARS_W,
                                   height=BARS_H, bar_color=LIGHT_BLUE, ink_color=WHITE,
                                   value_labels=True, value_fmt=_pct,
                                   label_factory=lambda s: _tiles(s, 1.0),
                                   value_factory=lambda v: crisp_text(
                                       _pct(v), font_size=CELL_SIZE, color=WHITE))
        # the letters level with the word's tiles
        self.chart.shift(UP * (WORD_AT[1] - self.chart.labels[0].get_y()))
        _fits(self.chart, "d's chart")

    @subscene
    def bars(self):
        self._setup_bars()
        grow_bars(self, self.chart.bars, 1.2, lag=0.08,
                  extra=[FadeIn(self.chart.labels), FadeIn(self.chart.values)])

    # e : the bars down; the table rises in, d's letters and %s into row 6
    def _row_y(self, n):
        return TABLE_TOP - (n - 1) * TABLE_PITCH

    def _setup_table(self):
        self.table_rows, self.table_cells = {}, {}
        for n in range(1, 11):
            y = self._row_y(n)
            blanks = _tiles("_" * n, TABLE_TILE)
            blanks.move_to([0, y, 0]).align_to(np.array([BLANKS_RIGHT, 0, 0]), RIGHT)
            cells = VGroup()
            for l, v in DATA["by_length"][str(n)]:
                if v < MIN_PCT:
                    continue
                c = _cell(l, _pct(v), TABLE_TILE, CELL_SIZE)
                c.shift([CELL_X0 + len(cells) * CELL_DX - c.tile.get_x(),
                         y - c.tile.get_y(), 0])
                cells.add(c)
            self.table_rows[n], self.table_cells[n] = blanks, cells
        right = max(c.get_right()[0] for cs in self.table_cells.values() for c in cs)
        stripes = row_stripes([self._row_y(n) for n in range(1, 11)],
                              self.table_rows[10].get_left()[0] - STRIPE_PAD,
                              right + STRIPE_PAD, TABLE_PITCH)
        stripes.set_z_index(-1)
        stripe_of = dict(zip(range(2, 11, 2), stripes))
        self.table_parts = [VGroup(*([self.table_rows[n], self.table_cells[n]] if n != 6 else []),
                                   *([stripe_of[n]] if n in stripe_of else []))
                            for n in range(1, 11)]
        _fits(VGroup(*self.table_rows.values(), *self.table_cells.values(), stripes), "e's table")

    @subscene
    def table(self):
        self._setup_table()
        shrink_bars(self, self.chart.bars, 0.6)
        self.remove(*self.chart.bars)
        row6 = self.table_cells[6]
        movers = [self.word6.animate.scale(TABLE_TILE, scale_stroke=True)
                  .move_to(self.table_rows[6])]
        for lab, val, cell in zip(self.chart.labels, self.chart.values, row6):
            movers.append(lab.animate.scale(TABLE_TILE, scale_stroke=True).move_to(cell.tile))
            movers.append(val.animate.move_to(cell.pct))
        self.play(*movers,
                  LaggedStart(*[FadeIn(p, shift=UP * 0.3) for p in self.table_parts],
                              lag_ratio=0.12),
                  run_time=1.6)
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
        names = [l for l, _ in DATA["top_consonant"]]
        values = [v for _, v in DATA["top_consonant"]]
        colors = PIE_COLORS[:len(names) - 1] + [OTHER_COLOR]
        labels = [n if n != "other" else "Other" for n in names]
        self.pie = _pie(labels, values, colors, PIE_REGION_X, PIE_Y, PIE_R, side="left",
                        what="the top-consonant pie")
        self.pie.hide_all()
        self.title = crisp_text("Top Starting Letters", font_size=TITLE_SIZE, color=WHITE,
                                weight=BOLD).move_to([PIE_REGION_X, TITLE_Y, 0])
        _fits(self.title, "the title")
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

    # j-m : the top-consonant pie, slice by slice, an example puzzle for each
    def _example(self, letter):
        b = _board(DATA["examples"][letter]["answer"], HALF, RIGHT_BOARD)
        _fits(b, f"the {letter} puzzle")
        return b.shift(DOWN * OFF)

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

    # n : a blank puzzle with IT'S in it comes up on the right
    @subscene
    def its(self):
        self.puzzle = self._example("S")
        self._rise_sfx(1.2)
        self.play(self.puzzle.animate.shift(UP * OFF), run_time=1.2)

    # o : IT'S's tiles lift off and grow to the left as everything else fades
    def _setup_zoom_its(self):
        chars = {(r, c): ch for r, c, ch in self.puzzle.puzzle}
        cells = next(w for w in _words(self.puzzle)
                     if "".join(chars[rc] for rc in w) == "IT'S")
        self.shape = _lift(self.puzzle, cells, HALF)

    @subscene
    def zoom_its(self):
        self._setup_zoom_its()
        self.add(self.shape)
        self.play(FadeOut(self.puzzle), FadeOut(self.pie), FadeOut(self.title),
                  self.shape.animate.scale(SIDE_TILE / HALF, scale_stroke=True)
                  .move_to(SHAPE_LEFT), run_time=1.6)
        self.puzzle = self.pie = self.title = None

    # p : the __'_ words' pie on the right
    @subscene
    def its_pie(self):
        self.pie = _shape_pie("__'_", SHAPE_PIE_X, 0, SHAPE_PIE_R)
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
            cell = _cell(s["top_letter"], _pct(s["top_pct"]), Q_TILE, CELL_SIZE)
            cell.shift([Q_CELL_X - cell.tile.get_x(), y - cell.tile.get_y(), 0])
            self.q_rows.append(tiles)
            self.q_cells.append(cell)
        self.q_header = crisp_text("Most Common Letter", font_size=CELL_SIZE, color=WHITE,
                                   weight=BOLD)
        self.q_header.move_to([VGroup(*self.q_cells).get_x(), Q_HEADER_Y, 0])
        left = self.q_rows[-1].get_left()[0] - STRIPE_PAD
        right = max(self.q_header.get_right()[0],
                    max(c.get_right()[0] for c in self.q_cells)) + STRIPE_PAD
        self.q_stripes = row_stripes([self._q_y(i) for i in range(len(SHAPE_ROWS))],
                                     left, right, Q_PITCH).set_z_index(-1)
        _fits(VGroup(*self.q_rows, *self.q_cells, self.q_header, self.q_stripes),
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
        self.play(FadeIn(self.q_header), FadeIn(self.q_cells[mine]), run_time=0.8)
        stripe_of = dict(zip(range(1, len(SHAPE_ROWS), 2), self.q_stripes))
        parts = [VGroup(*([self.q_rows[i], self.q_cells[i]] if i != mine else []),
                        *([stripe_of[i]] if i in stripe_of else []))
                 for i in range(len(SHAPE_ROWS))]
        self.play(LaggedStart(*[FadeIn(p, shift=UP * 0.3) for p in parts], lag_ratio=0.12),
                  run_time=1.6)

    # r : all but 3-1 and 1-1 go; they move to the tops of their halves; the 3-1 pie
    def _setup_pie_31(self):
        self.pie31 = _shape_pie("___'_", -4.0, R_PIE_Y, R_PIE_R)
        self.pie11 = _shape_pie("_'_", 4.0, R_PIE_Y, R_PIE_R)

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
