"""Scene 07: what a vowel cost in 1983, and how that changed.

  a wheel     — 06's last frame off the top as the 1983 Round 1 wheel, already at the
                pie's size and place, comes up from the bottom with "Season 1 (1983-84)"
                (the user moved the title here from b, 2026-11-06, and has it come up
                with the wheel, so nothing changes size in b)
  b pie       — in one move, the wheel's words fly out, turning white, to become a pie
                chart's labels, as the spaces become its wedges
  c histogram — each money wedge becomes a rectangle as it turns and moves into its bar;
                the other rounds' parts grow, the non-money wedges go off, the axes come
                in; then, in place, the blocks take the bars' colour
  d vowel     — a gold line at $250, labelled Vowel
  e to_1996   — continuously to 1996 (Season 14): the Vowel line splits into the gold
                line (real inflation) and an orange one (wheel inflation), its word gone
                as the move starts and both lines' labels (four lines each) in at once,
                riding their lines from then on
  f to_1999   — on to 1999 (Season 17)
  g to_2014   — on to 2014 (Season 32)
  h to_present— on to the present (Season 44)
  i vowel_2026— a white line at $250, Vowel (2026)
  j average   — everything off the top as the title Average Winnings and one bar, the
                mean value of winning Round 1 less vowels ($5,562), labelled "$5,562
                (Average Consonant Earnings)" above it, come up from the bottom
  k vowel_cost— the bar lowered by strategy 1's vowel cost (the user's), the part taken
                off left faded, labelled Vowel Cost
  l didnt_win — lowered again by strategy 1's chance of losing: Didn't Win; what is left
                Average Round Winnings
  m puzzle    — off the top; from the bottom, THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG
                (PHRASE, the user's, over the script's LIKE AND SUBSCRIBE) and its letter
                bars, 05's view, the letters crimson / blue and the vowels' bars red (the
                user, in every beat of the view); strategy 1's calls to five letters: T E
                H A O
  n undo      — back to T: the bars back to T's step in one motion, the called rows fading
                back in, as the letters go one after another, each with the letter thud
                (the user); then the vowels fade (the only fade from here: the user)
  o-s consonant_2..6 — one beat a consonant (the user): H, R, N, L, Y; from m on, every
                call is ONE animation (the user): the letter, already at the top of the
                list (the user), appears as its row fades and the rest move to the next
                step (in m every row but the next pick fading, its emphasis); m's last
                call (O) has no step after it
  t all_consonants — the other 15 (S D G B W C Z P K Q M J F V X; from Q on the chances
                come from hangman's list, see vowel_strategy_data), one animation a letter
                (the user), as in o-s; X's call moves the rows to the chances once every
                consonant is up, the vowels re-ranking (the user)
  u strategies— off the bottom; Performance by Strategy in from the top; bar 1 the whole
                value, then lowered twice (the user) to show its parts, Didn't Win
                pink and Vowel Cost teal over gold (WORD_COLORS: the user, the video's
                triple-bar colours), their names left
                of it, its three values (the user): Average Winnings and Didn't Win
                inside their parts' tops, Vowel Cost above the bar; labelled 1 on an x-axis
                titled Consonants to Start
  v strategy_2— bar 2 the same way (the script: "start with the full bar, and then
                remove the other things")
  w the_rest  — 3, 4, 5, 6 and All in one animation, all up from the bottom in their
                parts (the user)
  x median    — every bar's parts and value to the median value of winning ($4,000),
                the title's second line (Median Consonant Earnings) in (the user)

THE SCRIPT'S BEATS n-s ARE THESE n-x: the user split n's five calls into beats o-s.

Follows 06 directly and ends into talking head THE, so it ends with the chart up.

06'S LAST FRAME IS A STILL, assets/vowel_cost_06_end.png: 06 is a 3D scene whose end is
seen through its camera (overhead, zoomed), which this 2D scene cannot rebuild, so it opens
on a picture of that frame, full-frame, and sends it off the top. render keeps the picture
current (OPENS_ON_STILL, bpkfigures/render.py): after any render of 06, and before any
render of 07, it takes the last frame of 06's newest 1080p render of its LAST subscene
(whatever its letter now) and rewrites the picture if it differs, which re-renders 07's
clips (setup reads the picture). Until 06's last subscene has a 1080p render it does
nothing, and says so.

The pie is the wheel itself: one wedge per space, where it sits on the wheel, each with
its own label (the user, 2026-11-06); no regrouping by value.

NUMBERS: all from assets/vowel_cost_cache.json (assets/vowel_cost_data.py): the wheel
from math/data/shared/wheel_layouts/spaces.csv (S1 Round 1); each season's bars from
wheel_values_cache.json (Rounds 1-4, $50 buckets below $1,000, one $1,000+ bar), and
Round 1's part of Season 1's bars by the same bucketing; the vowel's $250; the gold line
($250 x October CPI / October 1983's, math/data/shared/cpi/) and the orange line ($250 x
the season's average wheel value / Season 1's), as that module defines them.

REUSE MAP
  wheel        — assets/wheel.py `Wheel` with `spaces_layout` (95j / scene 01's route),
                 no pointers
  06 off, wheel in (a) — 06's still off the top as the wheel comes up from DOWN * OFF,
                 with WHOOSH, as 05's sends (05tier_list.py:362)
  title (a)    — 03j's look (crisp_text TITLE_SIZE bold white at TITLE_Y), as a
                 bpkfigures.style `CrispCounter` (counted in e-h, as 93's season counter);
                 up with the wheel (the user, over the script's "coming in from the top")
  pie (b)      — bpkfigures.pie_chart `get_pie_chart`, callout labels (two columns with
                 leader lines, evenly spaced, `callout_even`: 24 labels round the rim
                 collided), white, no wedge borders
                 (the user); each space a true annular sector growing in over the hub
                 (`_space_to_wedge`); each CHARACTER of each word moving, turning upright
                 and going white on its own (`_glyph_move`); the rim and pegs shrinking
                 from the outside in (`_rim_shrinks`); MOVE sound (sounds.py), mid-move
  histogram (c)— bpkfigures.bar_graph `get_bar_chart` with 93's layout and colour
                 (93wheel_values_test.py: centre, size, y_max 24, ticks, LIGHT_BLUE); each
                 wedge morphs into its block by matched outline points while it turns and
                 moves (`_wedge_to_block`), the block as tall as the rounds whose wheel
                 has it too (vowel_cost_data `round1_weights`); what no Round 1 space
                 accounts for grows up from them (grow_bars, starting late), axes and ticks fade in;
                 MOVE sound (the user, over the bar sound)
  evolve (e-h) — one continuous play a beat: the title's `count_anim` drives the season,
                 and updaters set each bar's height and each line's x from it, between
                 the two seasons either side (the user: continuous, not a stop a year)
  lines (d-i)  — Lines from the axis, all one height; a value's x is its bar's middle for
                 a value at the bar's lower end ($250 the middle of the $250 bar: the
                 user), $50 a slot; labels crisp_paragraph beside their line's top, real
                 on its right and wheel on its left, in from the start of e and riding the
                 lines (the user); checked clear of the bars at every season

FLAGGED (choices the script and the user did not settle):
  - the 2026 line is white
  - CPI: Season 43 has no October (BLS never published October 2025) and Season 44's is
    not out yet, so both take September (vowel_cost_data `_cpi`); the module prints it
  - no sounds for the colour switch or the evolution; both lines drawn in (d, i) take
    06's straight-line sound, LINE50_DRAW, over its length (the user's call)
  - the non-money wedges leave off the bottom
  - once it splits, the Vowel line goes on as the gold line (07i's "Add line for Vowel
    (2026)" reads as a new line at $250)
  - j-s: faded remains at FADED (0.3), parted by TIER_GAP; the money labels white at 28;
    j's label above its bar, k-l's to its right, p's tier names left of bar 1 (riding
    its parts in s); no dollar figures beyond j's (column 2 names none)
  - m-t's bars are one part, not 05's per-word colours: the puzzle has nine words and
    WORD_COLORS three, so the board is not tinted either
  - m-t's calls are quick fills (the user): every tile lit at once with one glock, every
    letter shown QUICK_STEP later with one thud. A faded row keeps its letter at full and fades its tile to TILE_FADE (the
    user: the letters must read), its bar to P05.DIM
  - u-x: each bar's Average Winnings and Didn't Win in navy bold inside their tops, its
    Vowel Cost white above it (too thin a part to hold it), all in dollars; j-l keep the script's faded
    remains
  - n's undo hides the letters with no lit tile, 0.15 s each with the thud; the bars
    fade out first and the new top 10 come in after
  - t is 15 calls at 05d's pace, about 40 s (the user: all of them for now)
  - the sounds: BAR_UP as bars grow, BAR_DOWN as they are lowered (BAR_DOWN2,
    2 semitones down, the second time) and in x; 05's MOVE, glock and thud for the calls

NUMBERS (j-x): all from assets/vowel_strategy_cache.json (assets/vowel_strategy_data.py,
from math/vowel_strategy.py): the value of winning (mean, median), each strategy's three
parts (`parts`), and the puzzle's steps.

REUSE MAP (j-x)
  sends (j, m, p) — the frame off as the next comes on, WHOOSH (05tier_list.py:363)
  titles (j, p)   — 03j's look, as a above
  money bars      — bpkfigures.bar_graph `get_stacked_column` (added for this scene)
                    under a `column_cover`, lowered with `lower_cover` and BAR_DOWN, resized
                    with `stacked_column_to` (x); u's chart a `get_bar_chart` for the
                    x-axis, the x labels and the bars' places; bars up with `grow_bars`
                    and BAR_UP (`bars_up_sfx`)
  board, pill (m) — 05's: Board.show_puzzle at P05.HALF, CategoryPill under it,
                    P05.LEFT_BOARD
  rows (m-o)      — 05's `_row`/`_row_to`/`_next_step`/`_emphasize_top`/`_call` (copied:
                    they are 05's methods) at 05's constants, read from its module (P05)
  rows in (m, n)  — play_items, as 05b

Render:  render 07a --fast
"""
from pathlib import Path
import importlib.util
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from bpkfigures.bar_graph import (get_bar_chart, grow_bars, get_stacked_column, column_cover,
                                  lower_cover, stacked_column_to, stacked_column_spans)
from bpkfigures.pie_chart import get_pie_chart
from bpkfigures.bar_graph import get_stacked_bar
from bpkfigures.style import CrispCounter
from bpkfigures import tier_list as tl
from assets.board import Board
from assets.scoreboard import CategoryPill
from assets.tiles import tiles, fits
from assets.wheel import Wheel, spaces_layout, RING_WIDTH
from assets.vowel_cost_data import load, season_title
from assets import vowel_strategy_data

# scene 05's module, for its letter-bar view's layout (loaded by path, as 05 loads 04)
_spec = importlib.util.spec_from_file_location(
    "tier_list_05", Path(__file__).resolve().parent / "05tier_list.py")
P05 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P05)

# 06's last frame as a picture (see the docstring); render keeps it current
OPENS_ON_STILL = ("06", "../assets/vowel_cost_06_end.png")
# o-s: staged for the edit ending with their 1.2 s call, the glock faded rather than
# rung out (the user, 2026-11-13; render.py NO_RING_OUT)
NO_RING_OUT = {"consonant_2", "consonant_3", "consonant_4", "consonant_5", "consonant_6"}
END_06 = (Path(__file__).resolve().parent / OPENS_ON_STILL[1]).resolve()

DATA = load()
SPACES = DATA["spaces"]
LABELS = DATA["labels"]
COUNTS = DATA["counts"]
R1_COUNTS = DATA["round1_counts"]
R1_WEIGHTS = DATA["round1_weights"]   # how many rounds each Round 1 space counts for
REST_COUNTS = DATA["rest_counts"]     # what no Round 1 space accounts for, per bar
VOWEL_COST = DATA["vowel_cost"]
SEASONS = {s["season"]: s for s in DATA["seasons"]}
BUCKET = 50                            # wheel_values_data's: every bar below $1,000 is $50
# where each evolve ends: the season starting in each year the script names
TO_1996, TO_1999, TO_2014 = (next(s for s in SEASONS.values() if s["first_year"] == y)
                             ["season"] for y in (1996, 1999, 2014))
PRESENT = max(SEASONS)

OFF = 9.5                              # 05's: a shift that takes a thing off the frame
TITLE_Y, TITLE_SIZE = 3.5, 44          # 03j's title

# The wheel is built at the pie's size and place, under the title from a on, so nothing
# changes size when it becomes the pie (the user, 2026-11-06)
PIE_CENTER = np.array([0, -0.45, 0])
PIE_RADIUS = 2.8                       # the spaces' outer radius, wheel and pie alike
PIE_LABEL_SIZE = 22
PIE_LABEL_BUFF = 0.2

# 93's histogram layout
# 93's layout, but 0.6 shorter with the same base (-3.4): room above the tallest bar (24)
# for the line labels, which ride the lines over any bar
CHART_CENTER = np.array([0.3, -0.9, 0])
CHART_WIDTH = 14.4
CHART_HEIGHT = 5.0
Y_MAX = 24
Y_TICKS = [0, 6, 12, 18, 24]
LABEL_SIZE = 16
TICK_SIZE = 22
BAR_COLOR = LIGHT_BLUE                 # 93's (the user: charts stay light blue)
BASE_Y = CHART_CENTER[1] - CHART_HEIGHT / 2

# the vowel lines, all one height (the user)
LINE_WIDTH = 4
LINE_TOP = BASE_Y + CHART_HEIGHT + 1.35  # a four-line label hangs from it, above every bar
VOWEL_COLOR = ACCENT_GOLD              # the first line (the user), and the real one after
REAL_COLOR = ACCENT_GOLD
WHEEL_COLOR = ACCENT_ORANGE
NOW_COLOR = WHITE                      # 07i's Vowel (2026)
LINE_LABEL_SIZE = 22
LINE_LABEL_GAP = 0.12
# each across 4 lines (the user)
REAL_LABEL = ("Vowel", "(Real", "Inflation", "Adjusted)")
WHEEL_LABEL = ("Vowel", "(Wheel", "Inflation", "Adjusted)")
NOW_LABEL = ("Vowel", "(2026)")

# ── j-s: when to start buying vowels (assets/vowel_strategy_cache.json) ─────────
STRAT = vowel_strategy_data.load()
VALUE = {s: v["value"] for s, v in STRAT["value"].items()}   # mean (j-r), median (s)
SBARS = STRAT["bars"]                  # 1-6, then All
PUZ = STRAT["puzzle"]
ANY_STEPS, CONS_STEPS = PUZ["any"], PUZ["consonants"]
assert all(s["hit"] is not False for s in ANY_STEPS + CONS_STEPS), "07m-t show no misses"
VOWELS = "AEIOU"                       # Y a consonant (the video's rule)

# the money bars (j-l and p-s): one dollar scale, the mean value FULL_H tall
BAR_BASE = -2.9
FULL_H = 5.0
UNIT = FULL_H / VALUE["mean"]
FADED = 0.3                            # the faded remains of a lowered bar
TIER_GAP = 0.05                        # between a bar's parts once it is lowered
MONEY_LABEL_SIZE = 28
MONEY_LABEL_GAP = 0.3
J_X, J_W = 0.0, 3.0                    # j-l's lone bar, centred, wide (the user)
PARTS = ("winnings", "losing", "vowels")   # a money bar's parts, bottom to top
J_TITLE = "Average Winnings"           # the script's
J_TOP = f"${VALUE['mean']:,.0f} (Average Consonant Earnings)"
P_TITLE = "Performance by Strategy"    # the script's
P_CENTER_X, P_WIDTH = 1.4, 9.4         # p-s's chart, left of it room for the tier names
X_TITLE = "Consonants to Start"        # the script's
TIER_NAMES = ("Average Winnings", "Didn't Win", "Vowel Cost")   # bottom to top (the
                                       # user: Didn't Win, as j-l)
# u-x's parts: the video's three-part colours, 03's and 05's WORD_COLORS (the user:
# the same scheme as the other triple bars), gold / pink / teal bottom to top
P_COLORS = tuple(WORD_COLORS)
VALUE_SIZE = 18                        # each part's value
VALUE_INSET = 0.22
MEDIAN_LINE = "(Median Consonant Earnings)"   # the title's second line in x (the user)
VOWEL_BAR = LIGHT_RED                  # m-t: a vowel's bar (the user)
QUICK_STEP = 0.35                      # m-t's calls: a quick fill's reveal (01b's, the user)
TILE_FADE = 0.35                       # a faded row's tile; its letter stays at full,
                                       # so it reads (the user), and its bar at P05.DIM

def _pie_label(value):
    """A space's pie label: "$1000" for a value, as the wheel prints it, no comma (the
    user); the words as they are otherwise."""
    return f"${int(value)}" if value.isdigit() else value


def _bucket(value):
    """The histogram bar a cash value falls in (wheel_values_data's bucketing)."""
    v = int(value)
    return len(LABELS) - 1 if v >= 1000 else LABELS.index(f"${v // BUCKET * BUCKET:,}")


def _space_to_wedge(wheel, i, fill, pie):
    """Wheel space i's fill into pie wedge i (the same angles, centre and radius: the pie
    is the wheel), as a true annular sector all the way: its inner edge closes in to the
    centre. (A point-by-point Transform squeezed the spaces into thin strips.)"""
    c0, k, _ = wheel.pose()
    r0, h0 = wheel.radius * k, wheel.hub_radius * k
    color = fill.get_fill_color()
    start_angle = wheel._edge_angle(i) - wheel.step

    def grow(m, a):
        m.become(AnnularSector(
            inner_radius=h0 * (1 - a), outer_radius=interpolate(r0, pie.radius, a),
            start_angle=start_angle, angle=wheel.step,
            arc_center=interpolate(c0, pie.pie_center, a), fill_color=color,
            fill_opacity=1, stroke_width=0))

    return UpdateFromAlphaFunc(fill, grow, rate_func=smooth)


ARC_POINTS = 24                        # outline samples along a wedge's arc / block's top
SIDE_POINTS = 8                        # ... along each other side


def _wedge_to_block(sector, mid, radius, block):
    """A pie wedge (pointing out along angle `mid`) into its bar's block: it turns to
    lie flat and moves to the block while its outline morphs into the block's, point for
    point: the arc into one SHORT side, the tip widening into the other, the two straight
    sides into the long top and bottom (the user, 2026-11-06). So it is a rectangle when
    it lands. It turns whichever way is shorter, to point right or left; its colour
    stays (the switch is after)."""
    return _WedgeToBlock(sector, mid, radius, block)


class _WedgeToBlock(Animation):
    """_wedge_to_block's animation. The outlines are built in the wedge's own frame,
    pointing right (tip at the left), centred on the middle of its axis; both run
    clockwise from the same corner."""

    def __init__(self, sector, mid, radius, block, **kwargs):
        self.mid, self.radius, self.block = mid, radius, block
        super().__init__(sector, rate_func=smooth, **kwargs)

    def begin(self):
        m, r = self.mobject, self.radius
        half = PI / len(SPACES)                         # half a wedge's angle
        tip = np.array([-r / 2, 0, 0])
        ray = lambda t: tip + r * np.array([np.cos(t), np.sin(t), 0])
        th = np.linspace(half, -half, ARC_POINTS)       # the arc, top to bottom
        arc_top, arc_bottom = ray(th[0]), ray(th[-1])
        s = np.linspace(0, 1, SIDE_POINTS + 1)[1:]
        wedge = ([ray(t) for t in th]
                 + [arc_bottom + (tip - arc_bottom) * u for u in s]
                 + [tip for _ in s]
                 + [tip + (arc_top - tip) * u for u in s])
        w, h = self.block.width / 2, self.block.height / 2
        ul, ur, dr, dl = (np.array(p) for p in ([-w, h, 0], [w, h, 0], [w, -h, 0],
                                                 [-w, -h, 0]))
        rect = ([ur + (dr - ur) * u for u in np.linspace(0, 1, ARC_POINTS)]
                + [dr + (dl - dr) * u for u in s]
                + [dl + (ul - dl) * u for u in s]
                + [ul + (ur - ul) * u for u in s])
        self.wedge, self.rect = np.array(wedge), np.array(rect)
        # lying flat: pointing right (0) or left (PI), whichever is nearer
        self.flat = 0.0 if np.cos(self.mid) >= 0 else PI
        self.turn = (self.mid - self.flat + PI) % TAU - PI
        out = np.array([np.cos(self.mid), np.sin(self.mid), 0])
        self.start = m.get_arc_center() + out * r / 2
        self.end = self.block.get_center()
        super().begin()

    def interpolate_mobject(self, alpha):
        pts = interpolate(self.wedge, self.rect, alpha)
        a = self.flat + self.turn * (1 - alpha)
        rot = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
        pts = pts @ rot.T + interpolate(self.start, self.end, alpha)
        self.mobject.set_points_as_corners([*pts, pts[0]])


def _value_x(chart, value):
    """A dollar value's x on the chart: a bar's middle is the value at its lower end
    ($250 the middle of the $250 bar), $BUCKET a slot."""
    bars = chart.bars
    slot = bars[1].get_x() - bars[0].get_x()
    low = int(LABELS[0].lstrip("$").replace(",", ""))
    return bars[0].get_x() + (value - low) / BUCKET * slot


def _line(x, color):
    return Line([x, BASE_Y, 0], [x, LINE_TOP, 0], color=color, stroke_width=LINE_WIDTH)


def _line_label(lines, color, align):
    return crisp_paragraph(*lines, font_size=LINE_LABEL_SIZE, color=color,
                           alignment=align)


def _glyphs(mob):
    """A label's characters, in reading order: its leaf shapes, less the invisible
    spacers a stacked label puts between words."""
    return [m for m in mob.family_members_with_points()
            if not (isinstance(m, Rectangle) and m.get_fill_opacity() == 0)]


def _glyph_move(src, tgt, turn):
    """One character of a wheel label to its place in the pie label, on its own: it
    moves, turns upright (by `turn`, the short way) and takes the target's size and
    shape (a widened letter narrows, and loses the outline the wheel gives a narrowed
    one to keep its strokes thick), going white on the way. Both shapes are taken about
    their own centres, so the first frame is exactly where the character sat."""
    c0, c1 = src.get_center(), tgt.get_center()
    upright = src.copy().rotate(-turn, about_point=c0).shift(-c0)
    target = tgt.copy().shift(-c1)
    upright.align_points(target)
    a_pts, b_pts = upright.points.copy(), target.points.copy()
    col0 = src.get_fill_color()
    w0, w1 = src.get_stroke_width(), tgt.get_stroke_width()

    def move(m, a):
        m.set_points(interpolate(a_pts, b_pts, a))
        m.rotate(turn * (1 - a), about_point=ORIGIN)
        m.shift(interpolate(c0, c1, a))
        color = interpolate_color(col0, WHITE, a)
        m.set_fill(color, opacity=1)
        m.set_stroke(color, width=interpolate(w0, w1, a))

    return UpdateFromAlphaFunc(src, move, rate_func=smooth)


def _money_column(x, parts, width, colors, opacities=None):
    """A money bar's parts (bar_graph `get_stacked_column`, PARTS bottom to top, a
    TIER_GAP under each above the first) standing on BAR_BASE at `x`."""
    return get_stacked_column([parts[k] for k in PARTS], colors, width=width, unit=UNIT,
                              gap=TIER_GAP, opacities=opacities).shift([x, BAR_BASE, 0])


def _tile_fade(tile, f):
    """A row's letter tile `f` of the way faded (0 full, 1 faded): the tile and the green
    round it to TILE_FADE, the letter left at full (the user: the letters must read)."""
    op = interpolate(1, TILE_FADE, f)
    tile.back.set_fill(opacity=op)
    tile.cells[0][0].set_fill(opacity=op).set_stroke(opacity=op)
    tile.fade_level = f
    return tile


def _money_label(text):
    return crisp_text(text, font_size=MONEY_LABEL_SIZE, color=WHITE)


# a counter's format: a str method, as a function defined in this file (loaded by path)
# cannot be pickled into a snapshot
_dollars = "${:,.0f}".format


class VowelCost(WheelOfFortuneScene):
    """BEAT MAP
    wheel      — the 1983 wheel up from the bottom at the pie's size, the title with it
    pie        — the wedges fill the centre, the rim shrinks away, each character of each
                 word moves on its own to be the pie's labels, white
    histogram  — each wedge becomes its bar's block for every round it is on; the rest
                 grows, axes in; the blocks take the bars' colour
    vowel      — the gold Vowel line at $250
    to_1996    — to Season 14, the line splitting gold and orange, each labelled at once
    to_1999    — to Season 17
    to_2014    — to Season 32
    to_present — to Season 44
    vowel_2026 — the Vowel (2026) line at $250
    average    — everything off the top; Average Winnings and the $5,562 bar up
    vowel_cost — the bar lowered, faded remains, Vowel Cost
    didnt_win  — lowered again, Didn't Win; Average Round Winnings
    puzzle     — off the top; the board and its letter bars up; T E H A O called
    undo       — back to T in one motion (a thud a letter); the vowels fade
    consonant_2 .. consonant_6 — H, R, N, L, Y, a beat each
    all_consonants — the other 15 consonants, one animation each; X's row leaves
    strategies — off the bottom; Performance by Strategy from the top; bar 1 lowered twice
    strategy_2 — bar 2 the same way
    the_rest   — bars 3 to 6 and All up at once
    median     — every bar to the median value of winning; the title's second line
    """

    def setup_scene(self):
        # 06's last frame, on screen from the first frame (06 is a 3D scene, so its end
        # is carried over as a still: see the docstring)
        self.end_06 = ImageMobject(str(END_06))
        self.end_06.set_resampling_algorithm(RESAMPLING_ALGORITHMS["linear"])
        self.end_06.scale_to_fit_width(2 * config.frame_x_radius).move_to(ORIGIN)
        self.add(self.end_06)

    def _only(self, *mobs):
        """Clear the frame to exactly `mobs` (seamless: they are already where they end).
        A hard clear, since removing a transformed piece from its group leaves it on
        screen or restructures the group."""
        for m in list(self.mobjects):
            self.remove(m)
        self.add(*mobs)

    # a : the 1983 Round 1 wheel and the title, up from the bottom together
    def _setup_wheel(self):
        layout, colors, td = spaces_layout(SPACES)
        self.wheel = Wheel(layout=layout, colors=colors, top_dollar_pos=td)
        self.wheel.scale(PIE_RADIUS / self.wheel.radius, about_point=ORIGIN)
        self.wheel.shift(PIE_CENTER + DOWN * OFF)
        self.season = ValueTracker(DATA["season"])
        self.title = CrispCounter("Season ", self.season, left=0, y=TITLE_Y,
                                  font_size=TITLE_SIZE, color=WHITE, weight=BOLD,
                                  fmt=season_title, align=ORIGIN)
        self.title.mob.shift(DOWN * OFF)

    @subscene
    def wheel(self):
        self._setup_wheel()
        self.whoosh_sfx(1.5)
        self.play(self.end_06.animate.shift(UP * OFF),
                  self.wheel.animate.shift(UP * OFF),
                  self.title.mob.animate.shift(UP * OFF), run_time=1.5)
        self.remove(self.end_06)
        self.end_06 = None

    # b : the wheel becomes a pie chart, its words the labels
    def _setup_pie(self):
        w = self.wheel
        colors = [w._space_fills[i][0].get_fill_color() for i in range(len(SPACES))]
        self.pie = get_pie_chart(
            [1] * len(SPACES), colors=colors, labels=[_pie_label(s[0]) for s in SPACES],
            radius=PIE_RADIUS, center=PIE_CENTER, rotation=-w.step / 2,
            stroke_width=0, show_percent=False, label_color=WHITE,
            label_font_size=PIE_LABEL_SIZE, label_buff=PIE_LABEL_BUFF,
            label_mode="callout", leader_color=WHITE, callout_even=True)

    def _word_moves(self, i):
        """Space i's label, character by character, into its pie label; a comma the
        wheel never printed would fade in (none now: the labels print no commas)."""
        w, text = self.wheel, self.pie.labels[i][1]
        src = _glyphs(w.labels[i])
        tgt = _glyphs(text)
        chars = _pie_label(SPACES[i][0]).replace(" ", "")
        assert len(chars) == len(tgt), f"space {i}: {len(tgt)} glyphs for {chars!r}"
        keep = [g for g, ch in zip(tgt, chars) if ch != ","]
        assert len(src) == len(keep), \
            f"space {i}: {len(src)} wheel characters for {len(keep)} in {chars!r}"
        turn = (w.space_angle(i) - PI / 2 + PI) % TAU - PI   # the short way upright
        return ([_glyph_move(s, t, turn) for s, t in zip(src, keep)]
                + [FadeIn(g.copy()) for g, ch in zip(tgt, chars) if ch == ","])

    def _rim_shrinks(self):
        """The silver rim and its pegs, shrinking from the outside in onto the wedges."""
        w = self.wheel
        c, k, _ = w.pose()
        r, width = w.radius * k, RING_WIDTH * k
        pegs = [(p, p.get_center(), p.width) for p in w.pegs]

        def shrink(m, a):
            m.become(Annulus(inner_radius=r, outer_radius=r + width * (1 - a) + 1e-4,
                             fill_color=RING_SILVER, fill_opacity=1, stroke_width=0)
                     .move_to(c))

        def pegs_in(m, a):
            for p, p0, d in pegs:
                out = p0 - c
                p.set_width(max(d * (1 - a), 1e-4))
                p.move_to(c + out / np.linalg.norm(out) * (r + width * (1 - a) / 2))

        return [UpdateFromAlphaFunc(w.ring, shrink, rate_func=smooth),
                UpdateFromAlphaFunc(w.pegs, pegs_in, rate_func=smooth)]

    def _wheel_to_pie(self, *, run_time):
        """One move over `run_time`, with the move sound: the wedges fill the centre over
        the hub, the rim shrinks onto them, each word's characters fly out on their own
        to be its label, the leaders fade in."""
        w, pie = self.wheel, self.pie
        fills = [w._space_fills[i][0] for i in range(len(SPACES))]
        backing = [m for m in w.fills if all(m is not f for f in fills)]
        # the hub stays, under the wedges, which grow in over it
        w.remove(w.hub)
        w.add_to_back(w.hub)
        for label in w.labels:                  # outlines off, so they turn white whole
            label.set_stroke(width=0, background=True)
        self.move_sfx(run_time)
        self.play(*[_space_to_wedge(w, i, f, pie) for i, f in enumerate(fills)],
                  *[a for i in range(len(SPACES)) for a in self._word_moves(i)],
                  *[FadeIn(p[0]) for p in pie.labels],
                  *[FadeOut(b) for b in backing],
                  *self._rim_shrinks(), run_time=run_time)

    @subscene
    def pie(self):
        self._setup_pie()
        # one move: the wedges fill the centre, the rim shrinks onto them, each word's
        # characters fly out on their own to be its label, the leaders fade in
        self._wheel_to_pie(run_time=1.8)
        self._only(self.title.mob, self.pie)
        self.wheel = None

    # c : each wedge becomes its bar's block for every round it is on; the rest grows
    def _setup_histogram(self):
        self.chart = self._chart(DATA["season"])
        unit = CHART_HEIGHT / Y_MAX
        # each Round 1 cash space's block, as tall as the rounds it counts for, stacked in
        # its bar in wheel order
        self.blocks, filled = {}, [0] * len(LABELS)
        for i, (value, kind, _) in enumerate(SPACES):
            if kind != "cash":
                continue
            k, n = _bucket(value), R1_WEIGHTS[i]
            bar = self.chart.bars[k]
            self.blocks[i] = Rectangle(width=bar.width, height=n * unit, stroke_width=0) \
                .move_to([bar.get_x(), BASE_Y + (filled[k] + n / 2) * unit, 0])
            filled[k] += n
        assert [f + r for f, r in zip(filled, REST_COUNTS)] == COUNTS
        # what no Round 1 space accounts for, on top
        self.rest = VGroup(*[
            Rectangle(width=self.chart.bars[k].width, height=r * unit,
                      stroke_width=0, fill_color=BAR_COLOR, fill_opacity=1)
            .move_to([self.chart.bars[k].get_x(), BASE_Y + (f + r / 2) * unit, 0])
            for k, (f, r) in enumerate(zip(filled, REST_COUNTS)) if r > 0])

    def _chart(self, season):
        text = lambda s: crisp_text(str(s), font_size=LABEL_SIZE, color=WHITE)
        tick = lambda s: crisp_text(str(s), font_size=TICK_SIZE, color=WHITE)
        return get_bar_chart(
            list(zip(LABELS, SEASONS[season]["counts"])), center=CHART_CENTER,
            width=CHART_WIDTH, height=CHART_HEIGHT, y_max=Y_MAX, bar_color=BAR_COLOR,
            ink_color=WHITE, label_factory=text, x_axis=True, y_axis=True,
            y_ticks=Y_TICKS, y_tick_factory=tick)

    def _wedge_moves(self):
        """7c's moving parts, built: (each Round 1 wedge into its block, its value label
        to the axis, its "$" out; the other wedges and labels off the bottom), the chart
        labels no wedge brings, and the wedges that become blocks."""
        pie, chart = self.pie, self.chart
        anims, used, moved = [], set(), []
        for i, (value, kind, _) in enumerate(SPACES):
            sector, label = pie.sectors[i], pie.labels[i]
            if kind != "cash":
                anims += [sector.animate.shift(DOWN * OFF), label.animate.shift(DOWN * OFF)]
                continue
            k = _bucket(value)
            anims += [_wedge_to_block(sector, pie.start[i] - pie.arc[i] / 2, pie.radius,
                                      self.blocks[i]),
                      Transform(label[1], chart.labels[k].copy()), FadeOut(label[0])]
            used.add(k)
            moved.append(sector)
        new_labels = [chart.labels[k] for k in range(len(LABELS)) if k not in used]
        return anims, new_labels, moved

    def _wedges_to_bars(self, *, run_time, rest_starts_at):
        """The wedges into their blocks (the others off the bottom), the labels to the
        axis, over `run_time`; the rest of each bar grows from `rest_starts_at` seconds in
        to the end, with the axes and the missing labels fading in over the whole move.
        Returns the wedges that became blocks."""
        anims, new_labels, moved = self._wedge_moves()
        chart = self.chart
        grow = squish_rate_func(smooth, rest_starts_at / run_time, 1)
        self.move_sfx(run_time)
        grow_bars(self, self.rest, run_time, rate_func=grow, extra=[
            *anims, *[FadeIn(m) for m in new_labels],
            FadeIn(chart.x_axis), FadeIn(chart.y_axis), FadeIn(chart.yticks)])
        return moved

    @subscene
    def histogram(self):
        self._setup_histogram()
        # the wedges into their blocks (the others drop off), the labels to the axis;
        # the rest of each bar grows in over the end, with the axes
        moved = self._wedges_to_bars(run_time=1.0, rest_starts_at=0.5)
        # in place, the blocks take the bars' colour
        self.play(*[m.animate.set_fill(BAR_COLOR) for m in moved], run_time=0.6)
        # the same picture as one chart, for the evolution
        self._only(self.title.mob, self.chart)
        self.pie = self.blocks = self.rest = None

    # d : the gold Vowel line at $250
    def _setup_vowel(self):
        self.vowel_line = _line(_value_x(self.chart, VOWEL_COST), VOWEL_COLOR)
        self.vowel_label = crisp_text("Vowel", font_size=LINE_LABEL_SIZE,
                                      color=VOWEL_COLOR)
        # beside the line's top, on its right, where the gold label will sit
        self.vowel_label.next_to(self.vowel_line.get_end(), RIGHT, buff=LINE_LABEL_GAP)
        self.vowel_label.align_to(self.vowel_line.get_end(), UP)

    @subscene
    def vowel(self):
        self._setup_vowel()
        self.sfx(LINE50_DRAW[0], gain=LINE50_DRAW[1])    # 06's straight-line sound (06v)
        self.play(Create(self.vowel_line), run_time=0.24)    # LINE50_DRAW's length
        self.play(FadeIn(self.vowel_label), run_time=0.5)

    # ── the evolution (e-h) ─────────────────────────────────────────────────────────

    def _at(self, v, key):
        """Season v (fractional) of a per-season quantity, between the seasons either
        side of it."""
        lo = int(np.floor(v))
        hi = min(lo + 1, PRESENT)
        f = v - lo
        a, b = SEASONS[lo][key], SEASONS[hi][key]
        if isinstance(a, list):
            return [interpolate(p, q, f) for p, q in zip(a, b)]
        return interpolate(a, b, f)

    def _place_labels(self, xr, xw):
        """The two lines' labels beside their tops: real (gold) on its line's right,
        wheel (orange) on its line's left (the user)."""
        r, w = self.real_label, self.wheel_label
        r.move_to([xr + LINE_LABEL_GAP + r.width / 2, LINE_TOP - r.height / 2, 0])
        w.move_to([xw - LINE_LABEL_GAP - w.width / 2, LINE_TOP - w.height / 2, 0])

    def _set_frame(self):
        """Every bar's height, both lines' x and their labels for the season the title
        shows now."""
        v = self.season.get_value()
        unit = CHART_HEIGHT / Y_MAX
        for bar, c in zip(self.chart.bars, self._at(v, "counts")):
            h = max(c * unit, 1e-3)
            bar.stretch_to_fit_height(h).move_to([bar.get_x(), BASE_Y + h / 2, 0])
        xr = _value_x(self.chart, self._at(v, "real"))
        xw = _value_x(self.chart, self._at(v, "wheel"))
        self.real_line.put_start_and_end_on([xr, BASE_Y, 0], [xr, LINE_TOP, 0])
        self.wheel_line.put_start_and_end_on([xw, BASE_Y, 0], [xw, LINE_TOP, 0])
        self._place_labels(xr, xw)

    def _evolve(self, to, run_time, also=()):
        """One continuous move, chart, title, lines and their labels, to Season `to`: the
        title's count drives the season, and each frame sets the rest from it. `also`:
        animations alongside (e's split)."""
        updater = lambda m: self._set_frame()
        self.chart.add_updater(updater)
        self.play(self.title.count_anim(to, flash="none"), *also, run_time=run_time)
        self.title.end_count()
        self.chart.remove_updater(updater)
        self._set_frame()                                # exactly on the season

    def _check_labels(self, labels):
        """Every line label inside the frame, under the title, and clear of every bar
        and of each other, at every season from 1 to the present (they ride the lines
        between): a placement that fails stops the render. Leaves the frame at the
        season it found it."""
        edge = config.frame_x_radius - 0.15
        meet = lambda p, q: p[0] < q[1] and q[0] < p[1] and p[2] < q[3] and q[2] < p[3]
        box = lambda m: (m.get_left()[0], m.get_right()[0], m.get_bottom()[1],
                         m.get_top()[1])
        now = self.season.get_value()
        for s in range(DATA["season"], PRESENT + 1):
            self.season.set_value(s)
            self._set_frame()
            boxes = [box(m) for m in labels]
            bars = [box(b) for b in self.chart.bars]
            for k, b in enumerate(boxes):
                assert -edge <= b[0] and b[1] <= edge, f"a label off the frame, S{s}"
                assert b[3] < self.title.mob.get_bottom()[1], f"a label meets the title, S{s}"
                assert not any(meet(b, q) for q in bars), f"a label meets a bar, S{s}"
        self.season.set_value(now)
        self._set_frame()

    # e : to 1996, the Vowel line splitting into gold and orange, each labelled at once
    def _setup_to_1996(self):
        # the gold line goes on from the Vowel line; the orange one starts on top of it,
        # gold, and takes its colour as the move starts
        self.real_line = self.vowel_line
        self.wheel_line = self.vowel_line.copy()
        self.real_label = _line_label(REAL_LABEL, REAL_COLOR, "left")
        self.wheel_label = _line_label(WHEEL_LABEL, WHEEL_COLOR, "right")
        self._check_labels([self.real_label, self.wheel_label])

    @subscene
    def to_1996(self):
        self._setup_to_1996()
        self.add(self.wheel_line)
        # the move to 1996; over its first half second the line splits, labelled
        self._split_to(TO_1996, run_time=5.0, split_over=0.5)
        self.vowel_line = self.vowel_label = None

    def _split_to(self, to, *, run_time, split_over):
        """_evolve to Season `to` over `run_time`, the Vowel line splitting as the move
        starts, over its first `split_over` seconds: the Vowel label out, the two new
        labels in, the wheel's line turning orange."""
        quick = squish_rate_func(smooth, 0, split_over / run_time)
        c0 = self.wheel_line.get_stroke_color()
        self._evolve(to, run_time, also=[
            FadeOut(self.vowel_label, rate_func=quick),
            FadeIn(self.real_label, rate_func=quick),
            FadeIn(self.wheel_label, rate_func=quick),
            # colour only (an .animate would also tween the points the updater sets)
            UpdateFromAlphaFunc(self.wheel_line, lambda m, a: m.set_stroke(
                interpolate_color(c0, WHEEL_COLOR, quick(a))))])

    # f : to 1999
    @subscene
    def to_1999(self):
        self._evolve(TO_1999, 2.0)

    # g : to 2014
    @subscene
    def to_2014(self):
        self._evolve(TO_2014, 2.0)

    # h : to the present
    @subscene
    def to_present(self):
        self._evolve(PRESENT, 2.0)

    # i : the Vowel (2026) line at $250, its label to its left
    def _setup_vowel_2026(self):
        x = _value_x(self.chart, VOWEL_COST)
        self.now_line = _line(x, NOW_COLOR)
        self.now_label = _line_label(NOW_LABEL, NOW_COLOR, "right")
        self.now_label.move_to([x - LINE_LABEL_GAP - self.now_label.width / 2,
                                LINE_TOP - self.now_label.height / 2, 0])
        boxes = [(m.get_left()[0], m.get_right()[0]) for m in
                 (self.now_label, self.wheel_label)]
        assert boxes[0][1] < boxes[1][0], "Vowel (2026) meets the wheel line's label"

    @subscene
    def vowel_2026(self):
        self._setup_vowel_2026()
        self.sfx(LINE50_DRAW[0], gain=LINE50_DRAW[1])    # 06's straight-line sound (06v)
        self.play(Create(self.now_line), run_time=0.24)    # LINE50_DRAW's length
        self.play(FadeIn(self.now_label), run_time=0.5)

    # ── the money bars (j-l, u-x): bar_graph's stacked column under a cover ─────────

    def _lower(self, column, cover, k, *, run_time, labels=(), labels_start_at=0.0):
        """`cover` lowered to the top of `column`'s part k over `run_time`, the parts
        above showing, with BAR_DOWN (03e's bars going down) starting with it; the second
        drop (to part 0) BAR_DOWN2, 2 semitones down (the user, 07l). `labels` fade in
        from `labels_start_at` seconds in to the end."""
        late = squish_rate_func(smooth, labels_start_at / run_time, 1)
        name, gain, _ = BAR_DOWN if k else BAR_DOWN2
        self.sfx(name, gain=gain)
        self.play(lower_cover(column, cover, k),
                  *[FadeIn(m, rate_func=late) for m in labels], run_time=run_time)

    def _side_label(self, column, k, text):
        """Part k's label, right of `column`, at the part's middle."""
        seg = column.segments[k]
        return _money_label(text).next_to([seg.get_right()[0], seg.get_y(), 0], RIGHT,
                                          buff=MONEY_LABEL_GAP)

    # j : everything off the top; the title Average Winnings and the $5,562 bar up
    def _setup_average(self):
        # strategy 1's parts (the user), the remains faded
        self.j_col = _money_column(J_X, SBARS[0]["parts"]["mean"], J_W, [BAR_COLOR] * 3,
                                   [1, FADED, FADED])
        self.j_cover = column_cover(self.j_col)
        self.j_title = crisp_text(J_TITLE, font_size=TITLE_SIZE, color=WHITE,
                                  weight=BOLD).move_to([0, TITLE_Y, 0])
        self.j_top = _money_label(J_TOP).next_to(self.j_cover, UP, buff=0.2)
        self.j_labels = [self._side_label(self.j_col, k, text) for k, text in
                         enumerate(("Average Round Winnings", "Didn't Win", "Vowel Cost"))]
        fits(VGroup(self.j_title, self.j_top, self.j_cover, *self.j_labels),
             "07j-l's bar and labels")
        assert self.j_top.get_top()[1] < self.j_title.get_bottom()[1], "j's label meets the title"
        self.j_new = VGroup(self.j_title, self.j_cover, self.j_top).shift(DOWN * OFF)

    @subscene
    def average(self):
        self._setup_average()
        leaving = Group(*self.mobjects)
        self.whoosh_sfx(1.5)
        self.play(leaving.animate.shift(UP * OFF), self.j_new.animate.shift(UP * OFF),
                  run_time=1.5)
        self.remove(leaving, *leaving.submobjects)
        self.title = self.chart = self.real_line = self.wheel_line = None
        self.real_label = self.wheel_label = self.now_line = self.now_label = None
        self.j_new = None
        self.add(self.j_col)                    # under the cover until it is lowered

    # k : the bar lowered, leaving faded remains, Vowel Cost
    @subscene
    def vowel_cost(self):
        self._lower(self.j_col, self.j_cover, 1, run_time=0.85,
                    labels=[self.j_labels[2]], labels_start_at=0.34)

    # l : lowered again, Didn't Win; what is left Average Round Winnings
    @subscene
    def didnt_win(self):
        self._lower(self.j_col, self.j_cover, 0, run_time=0.85,
                    labels=[self.j_labels[1], self.j_labels[0]], labels_start_at=0.34)

    # ── the puzzle and its letter bars (m-t): 05's view ─────────────────────────────

    def _top(self, step, steps):
        """05's `_top`: the top letters by chance after `step` calls, above 0 only."""
        ch = steps[step]["chances"]
        ranked = sorted(((l, p) for l, p in ch.items() if p > 0), key=lambda lp: (-lp[1], lp[0]))
        return ranked[:P05.BARS]

    def _rest_fade(self, letter):
        """A row's fade when nothing is emphasised: a vowel's in n-t (the script)."""
        return 1 if self.fade_vowels and letter in VOWELS else 0

    def _row(self, letter, slot):
        """05's row (a letter on its tile, its bar from BAR_X0), the bar one part, the
        letter's chance: a vowel's LIGHT_RED, a consonant's the charts' LIGHT_BLUE, the
        letter crimson or blue as 05's tier tiles (the user); nine words are more than
        WORD_COLORS has, so no per-word parts."""
        y = P05._slot_y(slot)
        lab = tiles(letter, P05.LETTER_TILE).move_to([P05.LETTER_X, y, 0])
        lab.cells[0][1].set_color(tl.ink_color(letter, tl.WITHOUT_Y))
        color = VOWEL_BAR if letter in VOWELS else BAR_COLOR
        bar = get_stacked_bar([self._steps[self._step]["chances"][letter]], [color],
                              length=P05.BAR_FULL, height=P05.BAR_H)
        bar.shift([P05.BAR_X0, y, 0])
        row = fits(VGroup(lab, bar), f"{letter}'s row")
        row.letter, row.tile, row.bar = letter, lab, bar
        f = self._rest_fade(letter)
        _tile_fade(lab, f)
        bar.set_opacity(interpolate(1, P05.DIM, f))
        return row

    def _row_to(self, row, y, fade=None):
        """05's `_row_to`: `row` to height `y` and this step's chance, faded `fade`
        (default: its resting fade). The tile in one updater (its place and its fade
        together: two animations of one piece in a play do not add)."""
        share = self._steps[self._step]["chances"][row.letter]
        f1 = self._rest_fade(row.letter) if fade is None else fade
        w = max(share * P05.BAR_FULL, 1e-3)
        tile, y0, f0 = row.tile, row.tile.get_y(), row.tile.fade_level

        def move(m, a):
            m.set_y(interpolate(y0, y, a))
            _tile_fade(m, interpolate(f0, f1, a))
        return [UpdateFromAlphaFunc(tile, move),
                row.bar.segments[0].animate.stretch_to_fit_width(w)
                .move_to([P05.BAR_X0 + w / 2, y, 0]).set_opacity(interpolate(1, P05.DIM, f1))]

    def _reveal(self, run_time=None, tail=0.0, letter=None, delay=QUICK_STEP, ding=True):
        """The step's letter as a quick fill (the user): every tile lit at once with ONE
        glock, then every letter shown at once QUICK_STEP later with ONE thud; `tail`
        seconds of stillness after (to share a play with a longer move); `run_time`
        scales the whole (default: as set out). `letter`: default the step's pick.
        `delay`: seconds from the tiles lighting to the letters showing. `ding=False`:
        no glock (7t, the user), the thud alone."""
        letter = letter or self._steps[self._step]["pick"]
        reveal = self.board.reveal(letter, run_time, step=0, delay=delay, tail=tail)
        if ding:
            self.sfx(GLOCK[0], gain=GLOCK[1])
        self.sfx(LETTER_THUD[0], at=reveal.show_times[0], gain=LETTER_THUD[1])
        return reveal

    def _call(self, run_time=None):
        """05's `_call` for a hit, as `_reveal`."""
        reveal = self._reveal(run_time)
        self.play(reveal, run_time=reveal.run_time)

    def _rerank(self, *, called_out, called_in=(), fade_frac=0.35, emphasize=False):
        """The rows to this step's chances and ranks: `called_out`'s row fades over the
        first `fade_frac` (a call made), or those of `called_in` (letters) fade back over
        the last (calls undone); a row leaving goes down off the bottom, one joining
        comes up from it. `emphasize`: every row but the step's pick fades on the way
        (m's emphasis). Returns (animations, rows leaving)."""
        slot_of = {l: k for k, (l, _) in enumerate(self._top(self._step, self._steps))}
        pick = self._steps[self._step]["pick"]
        fade = (lambda l: 0 if l == pick else 1) if emphasize else (lambda l: None)
        anims, leaving = [], []
        if called_out:
            anims.append(FadeOut(self.rows.pop(called_out),
                                 rate_func=squish_rate_func(smooth, 0, fade_frac)))
        for l, row in list(self.rows.items()):
            if l in slot_of:
                anims += self._row_to(row, P05._slot_y(slot_of[l]), fade(l))
            else:
                anims += self._row_to(row, row.get_y() - OFF, fade(l))
                leaving.append(self.rows.pop(l))
        for l, k in slot_of.items():
            if l not in self.rows:
                row = self._row(l, k)
                if fade(l) is not None:
                    _tile_fade(row.tile, fade(l))
                    row.bar.set_opacity(interpolate(1, P05.DIM, fade(l)))
                self.rows[l] = row
                if l in called_in:
                    anims.append(FadeIn(row, rate_func=squish_rate_func(smooth, 1 - fade_frac, 1)))
                else:
                    row.shift(DOWN * OFF)
                    anims.append(row.animate.shift(UP * OFF))
        return anims, leaving

    def _move_and_call(self, run_time, ding=True):
        """One animation per letter (the user, m-t): the step's pick, already at the top
        of the list (the user), appears on the board as its row fades and the rest move
        to the next step's chances (in m every row but the next pick fading too, its
        emphasis). A call shorter than QUICK_STEP shows its letters halfway through
        (the user, 2026-11-13: 7t at 0.25 s showed none)."""
        assert run_time > 0, f"a call needs a positive run_time, not {run_time}"
        gone = self._steps[self._step]["pick"]
        delay = QUICK_STEP if run_time >= QUICK_STEP else run_time / 2
        reveal = self._reveal(tail=run_time - delay, letter=gone, delay=delay, ding=ding)
        self._step += 1
        anims, leaving = self._rerank(called_out=gone, emphasize=not self.fade_vowels)
        self.move_sfx(run_time)
        self.play(reveal, *anims, run_time=run_time)
        self.remove(*leaving)

    def _rows_in(self, run_time):
        rows = [self.rows[l] for l, _ in self._top(self._step, self._steps)]
        self.play_items(rows, run_time=run_time, lag_ratio=0.22)

    def _set_rows(self):
        self.rows = {l: self._row(l, k)
                     for k, (l, _) in enumerate(self._top(self._step, self._steps))}

    # m : off the top; the board up from the bottom, its bars; the strategy's five letters
    def _setup_puzzle(self):
        self.board = Board()
        self.board.show_puzzle(PUZ["lines"])
        self.board.scale(P05.HALF, scale_stroke=True)
        pill = CategoryPill(PUZ["category"]).scale(P05.HALF, scale_stroke=True)
        pill.next_to(self.board, DOWN, buff=P05.PILL_BUFF * P05.HALF)
        self.left = VGroup(self.board, pill).move_to(P05.LEFT_BOARD)
        fits(self.left, "the board")
        self.left.shift(DOWN * OFF)
        self._steps, self._step, self.fade_vowels = ANY_STEPS, 0, False
        self._set_rows()

    @subscene
    def puzzle(self):
        self._setup_puzzle()
        leaving = Group(*self.mobjects)
        self.whoosh_sfx(1.5)
        self.play(leaving.animate.shift(UP * OFF), self.left.animate.shift(UP * OFF),
                  run_time=1.5)
        self.remove(leaving, *leaving.submobjects)
        self.j_col = self.j_cover = self.j_title = self.j_top = self.j_labels = None
        self._rows_in(0.75)
        # T, then the likeliest letter of all, to five letters: each called from the top
        # of the list as the rest move on; the fifth (O) has no step after it
        self._move_and_call(1.2)
        self._move_and_call(1.2)
        self._move_and_call(1.2)
        self._move_and_call(1.2)
        self._call()

    # n : back to one letter: the bars in one motion, the letters going one after another
    def _back_to_t(self, *, run_time, letter_fade):
        """7n's one motion, over `run_time`: the rows straight back to T's step, the rows
        of the letters called since fading back in, m's dimming lifting; the letters
        hidden one after another across it, last called first, each over `letter_fade`
        seconds and with the letter thud."""
        undone = [s["pick"] for s in ANY_STEPS[1:self._step + 1]][::-1]   # O, A, H, E
        self._step = 1
        anims, leaving = self._rerank(called_out=None, called_in=set(undone))
        each = letter_fade
        starts = [k * (run_time - each) / (len(undone) - 1) for k in range(len(undone))]
        glyphs = [[self.board.letters[r, c] for r, c, ch in self.board.puzzle if ch == l]
                  for l in undone]
        for r, c, ch in self.board.puzzle:
            if ch in undone:
                self.board._shown.discard((r, c))

        def hide(_, a):
            t = a * run_time
            for gs, t0 in zip(glyphs, starts):
                for g in gs:
                    g.set_opacity(1 - np.clip((t - t0) / each, 0, 1))
        for t0 in starts:
            self.sfx(LETTER_THUD[0], at=t0, gain=LETTER_THUD[1])
        self.play(UpdateFromAlphaFunc(self.board, hide, rate_func=linear), *anims,
                  run_time=run_time)
        self.remove(*leaving)

    def _to_consonant_walk(self):
        """T's step again, the same chances as the consonants' walk has there; from here
        the walk calls consonants, and the vowels fade. State only; returns the rows'
        moves in place, which fade the vowels' rows."""
        assert CONS_STEPS[1]["chances"] == ANY_STEPS[1]["chances"]
        self.board._reveals = 1                     # as though T were the only call
        self._steps, self.fade_vowels = CONS_STEPS, True
        return [a for row in self.rows.values() for a in self._row_to(row, row.get_y())]

    @subscene
    def undo(self):
        # in ONE motion (the user): the rows straight back to T's step, the letters
        # called since hidden one after another, last called first, each with a thud
        self._back_to_t(run_time=1.6, letter_fade=0.15)
        # the walk calls consonants from here: the vowels fade (the only fade, the user)
        self.play(*self._to_consonant_walk(), run_time=0.5)

    # o : the 2nd consonant (H)
    @subscene
    def consonant_2(self):
        self._move_and_call(1.2)

    # p : the 3rd (R)
    @subscene
    def consonant_3(self):
        self._move_and_call(1.2)

    # q : the 4th (N)
    @subscene
    def consonant_4(self):
        self._move_and_call(1.2)

    # r : the 5th (L)
    @subscene
    def consonant_5(self):
        self._move_and_call(1.2)

    # s : the 6th (Y)
    @subscene
    def consonant_6(self):
        self._move_and_call(1.2)

    # t : consonants until every consonant is up (one beat, every step the same); the
    #     last one's row (X) then leaves as every called row does (the user)
    @subscene
    def all_consonants(self):
        # the last call (X) moves the rows to the data's last step, the chances once
        # every consonant is up (no call), so X's row leaves like every called row
        while self._step + 1 < len(self._steps):
            self._move_and_call(0.25, ding=False)    # no glock (the user)

    # ── Performance by Strategy (u-x) ───────────────────────────────────────────────

    def _value_ys(self, k, stat, vowel_h):
        """Where bar k's three values sit for `stat` (their centres): Average Winnings and
        Didn't Win inside the top of their parts, Vowel Cost (a part too thin to hold
        it) just above the bar."""
        spans = stacked_column_spans(self.p_cols[k], [SBARS[k]["parts"][stat][p] for p in PARTS])
        return [spans[0][1] - VALUE_INSET, spans[1][1] - VALUE_INSET,
                spans[2][1] + 0.12 + vowel_h / 2]

    def _value(self, k, stat):
        """Bar k's three values (the user: numbers) as counters (the user, x), bottom to
        top: Average Winnings and Didn't Win in navy, Vowel Cost white ($0 for All)."""
        parts = SBARS[k]["parts"][stat]
        counters = [CrispCounter("", ValueTracker(parts[key]), left=self.p_cols[k].get_x(),
                                 y=0, font_size=VALUE_SIZE, color=c, weight=BOLD,
                                 fmt=_dollars, align=ORIGIN)
                    for key, c in zip(PARTS, (BG_COLOR, BG_COLOR, WHITE))]
        for c, y in zip(counters, self._value_ys(k, stat, counters[2].mob.height)):
            c.place(y=y)
            c.mob.set_z_index(2)                    # over a lowered cover (z 1)
        return counters

    def _tier_names_at(self, stat):
        """The tier names' places, left of bar 1, at its parts' middles for `stat`."""
        col = self.p_cols[0]
        spans = stacked_column_spans(col, [SBARS[0]["parts"][stat][p] for p in PARTS])
        return [[col.get_left()[0] - MONEY_LABEL_GAP, (lo + hi) / 2, 0] for lo, hi in spans]

    # u : off the bottom; Performance by Strategy from the top; bar 1 the whole value,
    #     lowered twice (the user)
    def _setup_strategies(self):
        tick = lambda s: crisp_text(str(s), font_size=MONEY_LABEL_SIZE, color=WHITE)
        # the chart gives the x-axis, the x labels and each bar's place and width; its
        # own bars are not shown (each bar is a stacked column)
        self.p_chart = get_bar_chart(
            [(b["label"], VALUE["mean"]) for b in SBARS],
            center=[P_CENTER_X, BAR_BASE + FULL_H / 2, 0], width=P_WIDTH, height=FULL_H,
            y_max=VALUE["mean"], bar_color=BAR_COLOR, ink_color=WHITE,
            label_factory=tick, x_axis=True)
        assert abs(self.p_chart.bars[0].get_bottom()[1] - BAR_BASE) < 1e-6
        width = self.p_chart.bars[0].width
        self.p_cols = [_money_column(bar.get_x(), b["parts"]["mean"], width, P_COLORS)
                       for bar, b in zip(self.p_chart.bars, SBARS)]
        assert abs(self.p_cols[0].height - FULL_H) < 1e-6, "a bar's parts do not sum to the value"
        self.p_covers = [None] * len(SBARS)          # u and v's bars come in whole
        self.counters = [self._value(k, "mean") for k in range(len(SBARS))]
        self.values = [VGroup(*[c.mob for c in cs]) for cs in self.counters]
        assert all(m.width < width - 0.05 for v in self.values for m in v), \
            "a value is wider than its bar"
        self.x_title = crisp_text(X_TITLE, font_size=MONEY_LABEL_SIZE, color=WHITE)
        self.x_title.next_to(self.p_chart.labels, DOWN, buff=0.3)
        self.p_title = crisp_text(P_TITLE, font_size=TITLE_SIZE, color=WHITE,
                                  weight=BOLD).move_to([0, TITLE_Y, 0])
        self.tier_labels = [_money_label(t).next_to(p, LEFT, buff=0)
                            for t, p in zip(TIER_NAMES, self._tier_names_at("mean"))]
        fits(VGroup(self.p_title, self.p_chart, self.x_title, *self.tier_labels),
             "07u's chart")
        assert max(v[2].get_top()[1] for v in self.values) < self.p_title.get_bottom()[1], \
            "a vowel cost meets the title"
        self.p_title.shift(UP * OFF)

    def _bar_up(self, k, *, run_time):
        """Bar k (0-based): the whole value up over `run_time` (a cover, in its bottom
        part's gold), its x label with it (07q's: "start with the full bar, and then
        remove the other things"); on bar 1 the x axis and its title too."""
        col = self.p_cols[k]
        cover = self.p_covers[k] = column_cover(col)
        vow = self.values[k][2]
        self.bars_up_sfx(0)
        grow_bars(self, [cover], run_time, extra=[
            FadeIn(self.p_chart.labels[k]),
            *([FadeIn(self.p_chart.x_axis), FadeIn(self.x_title)] if k == 0 else []),
            *([FadeIn(vow)] if SBARS[k]["parts"]["mean"]["vowels"] == 0 else [])])  # All's $0
        self.add(col)                               # under the cover until it is lowered

    def _show_vowels(self, k, *, run_time, labels_start_at):
        """Bar k's cover lowered to show the vowels' part, its value (and on bar 1 the
        part's name) in from `labels_start_at` seconds."""
        assert SBARS[k]["parts"]["mean"]["vowels"] > 0, f"bar {k + 1} has no vowels' part"
        vow = self.values[k][2]
        names = [self.tier_labels[2]] if k == 0 else []
        self._lower(self.p_cols[k], self.p_covers[k], 1, run_time=run_time,
                    labels=[vow, *names], labels_start_at=labels_start_at)

    def _show_losing(self, k, *, run_time, labels_start_at):
        """Bar k's cover lowered to show the losing's part, the winnings' and losing's
        values (and on bar 1 their names) in from `labels_start_at` seconds."""
        win, lose, _ = self.values[k]
        names = [self.tier_labels[1], self.tier_labels[0]] if k == 0 else []
        self._lower(self.p_cols[k], self.p_covers[k], 0, run_time=run_time,
                    labels=[win, lose, *names], labels_start_at=labels_start_at)

    @subscene
    def strategies(self):
        self._setup_strategies()
        leaving = Group(*self.mobjects)
        self.whoosh_sfx(1.5)
        self.play(leaving.animate.shift(DOWN * OFF), self.p_title.animate.shift(DOWN * OFF),
                  run_time=1.5)
        self.remove(leaving, *leaving.submobjects)
        self.left = self.board = None
        self.rows = {}
        # bar 1: the whole value, then the vowels' part, then the losing's shown
        self._bar_up(0, run_time=0.85)
        self.wait(0.3)
        self._show_vowels(0, run_time=0.85, labels_start_at=0.34)
        self.wait(0.3)
        self._show_losing(0, run_time=0.85, labels_start_at=0.34)

    # v : bar 2: the whole value, then the vowels and the losing taken off
    @subscene
    def strategy_2(self):
        # bar 2: the whole value, then the vowels' part, then the losing's shown
        self._bar_up(1, run_time=0.85)
        self.wait(0.3)
        self._show_vowels(1, run_time=0.85, labels_start_at=0.34)
        self.wait(0.3)
        self._show_losing(1, run_time=0.85, labels_start_at=0.34)

    # w : the rest at once, each up from the bottom in its parts (the user: one animation)
    @subscene
    def the_rest(self):
        # bars 3 on up with their labels; their values fade in over the second half
        self._rest_up(run_time=0.85, values_start_at=0.425)

    def _rest_up(self, *, run_time, values_start_at):
        """Bars 3 to the end grow over `run_time` with their labels and the bars-up
        sound; their values fade in from `values_start_at` seconds in to the end."""
        rest = range(2, len(SBARS))
        late = squish_rate_func(smooth, values_start_at / run_time, 1)
        self.bars_up_sfx(0)
        grow_bars(self, [self.p_cols[k] for k in rest], run_time, extra=[
            *[FadeIn(self.p_chart.labels[k]) for k in rest],
            *[FadeIn(v, rate_func=late) for k in rest for v in self.values[k]]])

    # x : every bar to the median value of winning; the title's second line
    def _setup_median(self):
        self.median_line = crisp_text(MEDIAN_LINE, font_size=TITLE_SIZE, color=WHITE,
                                      weight=BOLD)
        self.median_line.next_to(self.p_title, DOWN, buff=0.15)
        # each value's place at the median, its counter carried there as it counts
        self.median_ys = [self._value_ys(k, "median", cs[2].mob.height)
                          for k, cs in enumerate(self.counters)]
        fits(self.median_line, "the title's second line")
        assert self.median_line.get_bottom()[1] > max(
            ys[2] + cs[2].mob.height / 2 for ys, cs in zip(self.median_ys, self.counters)), \
            "the second line meets a vowel cost"

    @subscene
    def median(self):
        self._setup_median()
        # every bar, its labels and its values to the median; the title's second line in
        self._to_median(run_time=0.85)

    def _to_median(self, *, run_time):
        """Every bar to the median value of winning over `run_time`, with BAR_DOWN: the
        covers following, the tier names moving, the values counting there carried with
        their parts' tops; the title's second line fading in."""
        anims = []
        for k, (col, cover) in enumerate(zip(self.p_cols, self.p_covers)):
            vals = [SBARS[k]["parts"]["median"][p] for p in PARTS]
            if cover is not None:                   # it covers the bottom part: it follows
                (lo, hi), = stacked_column_spans(col, vals)[:1]
                anims.append(cover.animate.stretch_to_fit_height(hi - lo)
                             .move_to([col.get_x(), (lo + hi) / 2, 0]))
            anims += stacked_column_to(col, vals)
        anims += [m.animate.next_to(p, LEFT, buff=0)
                  for m, p in zip(self.tier_labels, self._tier_names_at("median"))]
        # the values count to the median, each carried with its part's top (one tracker,
        # `t`, moves them, on the play's rate func as the parts are)
        t = ValueTracker(0)
        for k, (cs, ys) in enumerate(zip(self.counters, self.median_ys)):
            for c, y1, key in zip(cs, ys, PARTS):
                c.mob.add_updater(lambda m, c=c, y0=c.y, y1=y1:
                                  setattr(c, "y", interpolate(y0, y1, t.get_value())))
                anims.append(c.count_anim(SBARS[k]["parts"]["median"][key], flash="none"))
        anims.append(t.animate.set_value(1))
        name, gain, _ = BAR_DOWN
        self.sfx(name, gain=gain)
        self.play(*anims, FadeIn(self.median_line), run_time=run_time)
        for cs in self.counters:
            for c in cs:
                c.end_count()
