"""Scene 06: the advantages of vowels and of consonants. Two columns of bullets, with the
tier list and a board as examples on the left; then how likely a contestant is to know the
answer by how much of the puzzle is filled in, as a bar chart with its logistic line; then
by vowels and consonants separately, as a 3D grid of bars with the fitted surface, whose
50% line is laid flat to read its slope.

Follows talking head THD, so it starts on an empty frame. 07 follows directly and opens by
moving "scene 6 stuff off the top", so 06 ends with its last frame up: the title, the 50%
line, the triangle and its numbers, and the x and y axes.

BEAT MAP
  a vowels_title     — "Vowels" down from the top, left column
  b consonants_title — "Consonants" down from the top, right column
  c common           — bullet "Really common" up-fades on the left
  d tiers_in         — the tier list in from the left, under the bullet
  e emph_aeio        — every letter but A, E, I, O dims
  f emph_u           — the spotlight to U
  g emph_y           — the spotlight to Y
  h deemph_y         — the Y back to full with every other letter (the user, 2026-11-12,
                       not in the script yet: the Doc needs a beat here)
  i tiers_out        — the tier list off the left
  j less_risk        — bullet "Less risk of losing turn"
  k no_more_vowels   — bullet 'Told "No More Vowels"'
  l board_in         — BALLPARK FIGURES OF SPEECH (BEFORE & AFTER) up from the bottom on
                       the left, B A L R I E S O H showing
  m fill_u           — U is called: its tile lights and shows, at 05's quick timing
  n board_out        — the board back off the bottom
  o give_money       — bullet "Give money" on the right
  p more_helpful     — bullet "More helpful to solve puzzle" on the right (the user's
                       wording, over the script's "in solving")
  q chart            — everything off the top as the chart's frame and title come up; then
                       the 5% bands' bars grow
  r quartiles        — every bar becomes four, one per puzzle-length quartile, with a
                       legend: the notebook's chart (regular.ipynb, by_length_quantile)
  s back             — each band's four become its one again
  t logistic         — the logistic line drawn over the bars
  u grid             — the title stays; the chart goes off the left as the 3D chart,
                       already at its angle, comes in from the right (no camera move: the
                       user; and no perspective, which made the slide look like a turn);
                       then its bars grow
  v surface          — the fitted surface, over the whole floor, fills in continuously from
                       low probability to high, its edge a line of equal probability
                       cutting a fixed mesh; each bar dims as the edge passes (the user)
  w line50           — the 50% line drawn on the surface, edge to edge, then its label
                       "50% Chance" (the user's)
  x flatten          — the bars, surface, z axis and its labels fade (the title stays); the
                       camera returns overhead; the line drops to the floor; the axis names
                       turn to lie along their axes
  y triangle         — the right triangle along the line (over -1, up 1.55), a leg per
                       marker tick (sounds.py TRI_DRAW; the user: in y, not x)
  z numbers          — the triangle's 1 and 1.55 rise in as list items, with the tut (the
                       user: a beat of their own, after the triangle; not in the script)

NUMBERS: every one from assets/vowels_consonants_cache.json, written by
assets/vowels_consonants_data.py (regular-play attempts, 44,414). q-s: success by 5% band
of the puzzle filled in, overall and by length quartile; s: the logistic fit on the share
filled in; u: the vowel x consonant cells with at least 50 attempts; v-y: the fit on both
shares without the interaction, its 50% line and slope (-1.55). The tier list (d-i) is
05's (assets/tier_list_cache.json).

ON-SCREEN TEXT: the two titles, the five bullets (column 2's words), the tier list, the
board and category, the chart's title (column 2's "Chances of Getting Answer by % Filled")
and its % ticks, the quartile legend's letter ranges, the 3D chart's axis names ("% Filled
(Consonants)", "% Filled (Vowels)": the user's; "Success") and % numbers (the user), and
the triangle's 1 and 1.55 (the user; 1.55 is the cache's slope).

REUSE MAP
  titles (a, b, q)       — 03j's look: crisp_text TITLE_SIZE bold white at TITLE_Y
                           (03first_guess.py:692); a and b down from UP * OFF with the
                           quick whoosh (the user's call), the reverse of 03j's up from
                           the bottom
  bullets (c, j, k, o, p)— list items: WheelOfFortuneScene.play_items (the rising fade, tut)
                           (config.py); no bullet precedent in any video, the "•" is new
  tier list (d-i)        — 05f's: 05tier_list.py `_tier_tile` and TIERS into
                           bpkfigures.tier_list `filled_list` (05tier_list.py:435), scaled
                           to the left column; emphasis tier_list `emphasize_letters` (05h)
  in/out from the side   — shift by OFF_X under the quick whoosh
  board (l-n)            — 05a's: assets/board.py `Board.show_puzzle` at HALF with its
                           CategoryPill under it (05tier_list.py:342); the letters already
                           up by `Board.show_letters` (added for this scene)
  fill (m)               — 05's `_call`: Board.reveal with the glock as the tile lights and
                           the thud as it shows (05tier_list.py:278)
  sends off the top      — 03/05's: shift UP * OFF, the new thing up from DOWN * OFF, under
                           the whoosh (config.WheelOfFortuneScene.whoosh_sfx: a big move);
                           one element on or off (a, b, d, i, l, n) the quick whoosh
                           (`quick_whoosh_sfx`)
  bar chart (q-t)        — bpkfigures.bar_graph `get_bar_chart` (93's), with `x_ticks`
                           (added for this scene) for the bands' % edges; bars in by
                           `grow_bars` with BAR_UP (03g)
  quartile bars (r, s)   — the notebook's chart (notebook_charts.success_by_share_shown
                           with the quartile groups): four bars side by side in each band,
                           SERIES_COLORS' blue / orange / green / purple in the light
                           palette, legend upper left; each main bar splits into its four
                           (TransformFromCopy) and they merge back
  logistic line (t)      — Create, white, with sounds.py LINE_DRAW (the marker stroke; the
                           user's), run_time the sound's length
  3D chart (u-x)         — bpkfigures.three_d (`bar_grid`, `grow_bar_grid`, `picklable`)
                           on config.WheelOfFortune3DScene, as 92threed_test.py; in from
                           the right with the 2D chart pinned to the screen and the camera
                           set to the 3D angle at once, its focal distance far off (no
                           perspective); every axis label faces the camera, the names
                           turned along their axes, the z axis at the floor's back-left
                           corner (clear of the vowel labels); the fill by
                           three_d.RevealSurface (added for this scene); the flatten's
                           camera move with MOVE
  triangle's numbers (z) — WheelOfFortuneScene.play_items (the bullets' rising fade, tut)
  50% line (w)           — Create with LINE50_DRAW (the user's), as t; CRIMSON with its label
                           on the gold, both LIGHT_RED once flat on the navy; the triangle
                           ACCENT_GOLD
  colours                — bars LIGHT_BLUE (92's), surface ACCENT_GOLD (92's)

FLAGGED
  - The triangle: the script says "over 1 and up 1.55"; on a line of slope -1.55 that is
    over -1 (to the left) and up 1.55, drawn at 20x (over 20 points, up 31) to be big.
  - The surface covers the whole floor, its far corner past 100% filled (consonants +
    vowels): the user's call, since cutting it there read as the surface falling.
  - No sound on the quartile split or the surface's fill: neither has a precedent.

Render:  render 06a --fast
"""
from pathlib import Path
import importlib.util
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from bpkfigures.bar_graph import get_bar_chart, grow_bars
from bpkfigures import tier_list as tl
from bpkfigures.three_d import picklable, bar_grid, grow_bar_grid, RevealSurface
from assets.board import Board
from assets.scoreboard import CategoryPill
from assets.tiles import fits

from assets.vowels_consonants_data import load

# scene 05's module, for its tier list (a module name cannot start with a digit, so it is
# loaded by path)
_spec = importlib.util.spec_from_file_location(
    "tier_list_05", Path(__file__).resolve().parent / "05tier_list.py")
P05 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P05)

DATA = load()
TIERS = P05.TIERS
# m's reveal timing: 05's calls' until 2026-11-12, when 05 moved to quick scoring and
# dropped these (kept here, as 15 keeps its copy, so m looks as it did)
REVEAL_STEP, REVEAL_DELAY = 0.4, 0.6

OFF = 9.5                              # a shift that takes a thing off the top/bottom
OFF_X = 16.0                           # ...off the left/right

# ── a-o: the two columns ──────────────────────────────────────────────────────
TITLE_Y, TITLE_SIZE = 3.5, 44          # 03j's title
COL_X = 4.0                            # each column's centre, left at -COL_X
BULLET_SIZE = 34
BULLET_LEFT = 3.4                      # a bullet's left edge, this far left of its column's
                                       # centre
BULLET_Y0, BULLET_PITCH = 2.55, 0.7    # the first bullet's centre, and the step down
LEFT_TOP = 1.95                        # the left column's room under its first bullet...
LEFT_BOTTOM = -4.2                     # ...down to here, for the tier list
LEFT_W = 7.2                           # ...and this wide
TIER_SHRINK = 0.8                      # the tier list at this share of the most that fits
                                       # there (the user found it too big)
HALF = 0.5                             # a half-size board (05's)
PILL_BUFF = 0.3                        # the pill under the board, at full size (05's)
BOARD_TOP = 0.55                       # the board's top, under the third bullet
PHRASE = "BALLPARK FIGURES OF SPEECH"  # the script's
CATEGORY = "BEFORE & AFTER"            # as the show writes it (the user's call, over the
                                       # script's BEFORE AND AFTER)
SHOWING = "BALRIESOH"                  # the script's letters already filled in
FILL = "U"

# ── p-s: the bar chart ────────────────────────────────────────────────────────
CHART_TITLE = "Chances of Getting Answer by % Filled"
CHART_CENTER = np.array([0.4, -0.55, 0])
CHART_W, CHART_H = 13.6, 5.2
TICK_SIZE = 22
BAR_COLOR = LIGHT_BLUE                 # 92's (the user)
# the quartiles' bars: the notebook's series colours (blue, orange, green, purple;
# notebook_charts.SERIES_COLORS) in the light palette
Q_COLORS = [LIGHT_BLUE, LIGHT_ORANGE, LIGHT_GREEN, LIGHT_PURPLE]
LEGEND_SIZE = 24
LEGEND_SWATCH = 0.24
LEGEND_PITCH = 0.42
LEGEND_AT = np.array([-5.6, 1.7, 0])   # its top-left, in the chart's empty upper left
BAR_RATIO = 0.8
LINE_STROKE = 6

# ── t-x: the 3D chart ─────────────────────────────────────────────────────────
C_MAX, V_MAX = 75, 50                  # axis extents, percentage points: the cells' range
BAND = 5
UNIT = 0.11                            # scene units per percentage point, both axes, so
                                       # the line's slope on screen is its true slope
Z_LEN = 3.0                            # scene units for a success rate of 1
AX_ORIGIN = np.array([-C_MAX * UNIT / 2, -V_MAX * UNIT / 2, 0.0])
BAR_FILL = 0.84                        # share of a band a bar covers
LABEL_SIZE = 28
AXIS_TICK_SIZE = 22
TICK_OUT = 4                           # tick numbers this many points outside the floor
NAME_OUT_C = 12.5                      # the consonant name this many points in front of it
NAME_OUT_V = 15                        # the vowel name this many points left of it
SUCCESS_Z = 1.25                       # "Success" above the z axis (100% is at 1)
TILT_PHI, TILT_THETA = 65 * DEGREES, -60 * DEGREES      # 92's
TILT_CENTER = np.array([0.0, 0.0, 2.3])  # the view aimed this high, so the chart sits under
                                         # the title with the z axis at the back corner
TILT_ZOOM = 0.92
NO_PERSPECTIVE = 1e4                   # the camera's focal distance from u on: so far that
                                       # the view has no perspective, and the chart sliding
                                       # in from the right does not seem to turn
FLAT_ZOOM = 0.95                       # clear of the frame's bottom edge (the user)
BAR_DIM = 0.25                         # a bar once the surface has reached it (92's)
DIM_WINDOW = 0.4                       # a bar dims over this much of the linear predictor
                                       # as the fill's edge passes it
SURFACE_RES = (30, 20)
LINE50_COLOR = LIGHT_RED               # the line and its label once flat, on the navy
LINE50_3D_COLOR = CRIMSON              # ...and while on the gold surface (the user: darker,
                                       # to read; the line the same colour as its label);
                                       # both turn LINE50_COLOR as they drop in w
TRI_C = 50                             # where the triangle starts on the line (consonants)
TRI_OVER = 20                          # its run, in points: "over 1" at 20x
TRI_LABEL_SIZE = 30
TRI_LABEL_GAP = 0.35                   # a leg's number this far out from its middle
LINE50_Z, TRI_Z = -1, -2                # the 50% line under the axes, the triangle under it
LINE50_LABEL = "50% Chance"            # the user's
LINE50_LABEL_V = 30                    # the label sits right of the line at this vowel %
                                       # (the user: higher up the line than at 4)...
LINE50_LABEL_GAP = 4                   # ...this many consonant points clear of it; in 3D on
                                       # the surface there (the user: on the yellow), once
                                       # flat on the floor


# ── the fits (cache values, no new math: the fitted models evaluated) ──────────
def _logistic(x):
    return 1 / (1 + np.exp(-x))


def _p_total(t):
    f = DATA["total_fit"]
    return _logistic(f["a"] + f["b"] * t)


def _p_joint(c, v):
    f = DATA["joint_fit"]
    return _logistic(f["a"] + f["bc"] * c + f["bv"] * v)


def _line_v(c):
    """The joint fit's 50% line: the vowel share at consonant share c."""
    f = DATA["joint_fit"]
    return -(f["a"] + f["bc"] * c) / f["bv"]


def _line_c(v):
    f = DATA["joint_fit"]
    return -(f["a"] + f["bv"] * v) / f["bc"]


# ── 3D geometry ───────────────────────────────────────────────────────────────
def _pt(c, v, z):
    """A point of the 3D chart: c, v in percentage points, z a success rate."""
    return AX_ORIGIN + np.array([c * UNIT, v * UNIT, z * Z_LEN])


def _k(c, v):
    """The joint fit's linear predictor less its constant: the surface fills in by it, so
    its edge is always a line of equal probability (the user: low to high)."""
    f = DATA["joint_fit"]
    return f["bc"] * c + f["bv"] * v


def _surface_point(c, v):              # module level, so the Surface pickles
    """The fitted surface over the whole floor (the user: the possible-boards cut read as
    the surface falling)."""
    return _pt(c, v, _p_joint(c, v))


def _consonant_at(point):
    return (point[0] - AX_ORIGIN[0]) / UNIT


def _vowel_at(point):
    return (point[1] - AX_ORIGIN[1]) / UNIT


K_FULL = _k(C_MAX, V_MAX)              # the floor's far corner: the highest k


# ── 2D helpers ────────────────────────────────────────────────────────────────
def _title(text, x):
    return crisp_text(text, font_size=TITLE_SIZE, color=WHITE, weight=BOLD).move_to(
        [x, TITLE_Y, 0])


def _bullet(text, side, k):
    """Bullet k (from 0) of column `side` (-1 left, 1 right)."""
    b = crisp_text("•  " + text, font_size=BULLET_SIZE, color=WHITE)
    b.move_to([side * COL_X - BULLET_LEFT, BULLET_Y0 - k * BULLET_PITCH, 0], aligned_edge=LEFT)
    return fits(b, f"bullet {text!r}")


def _pct(v):
    return f"{round(100 * v)}%"


def _chart(bands, center, width, height, tick_size, y_ticks, x_tick_step):
    """Success by 5% band as get_bar_chart bars, ticked at % filled."""
    items = [(str(b["band"]), b["rate"]) for b in bands]
    n = 100 // BAND
    tick = lambda s: crisp_text(_pct(s) if not isinstance(s, str) else s,
                                font_size=tick_size, color=WHITE)
    return get_bar_chart(items, center=center, width=width, height=height, y_max=1.0,
                         n_slots=n, bar_color=BAR_COLOR, ink_color=WHITE,
                         bar_ratio=BAR_RATIO, show_labels=False, x_axis=True, y_axis=True,
                         y_ticks=y_ticks, y_tick_factory=tick,
                         x_ticks=[(s, f"{s * BAND}%") for s in range(0, n + 1, x_tick_step)],
                         x_tick_factory=tick)


class VowelsConsonants(WheelOfFortune3DScene):
    """BEAT MAP
    vowels_title      — Vowels down from the top
    consonants_title  — Consonants down from the top
    common            — bullet Really common
    tiers_in          — tier list in from the left
    emph_aeio         — spotlight A E I O
    emph_u            — spotlight U
    emph_y            — spotlight Y
    deemph_y          — Y back to full, nothing emphasised
    tiers_out         — tier list off the left
    less_risk         — bullet Less risk of losing turn
    no_more_vowels    — bullet Told "No More Vowels"
    board_in          — the board up from the bottom
    fill_u            — U called
    board_out         — the board off the bottom
    give_money        — bullet Give money
    more_helpful      — bullet More helpful to solve puzzle
    chart             — all off the top; the chart up, its bars grow
    quartiles         — to the four quartile charts
    back              — back to the one
    logistic          — the logistic line
    grid              — all off the top; the 3D floor up; tilt as the bars grow
    surface           — the surface fills in, low to high; the bars dim
    line50            — the 50% line
    flatten           — fade all but the line, x/y axes and title; overhead
    triangle          — the triangle, a leg per tick
    numbers           — the triangle's 1 and 1.55
    """

    def setup_scene(self):
        self.bullets = VGroup()            # every bullet up, both columns
        self.titles = VGroup()

    # ── a-b: the titles ───────────────────────────────────────────────────────
    def _down_from_top(self, title, run_time):
        title.shift(UP * OFF)
        self.quick_whoosh_sfx(run_time)
        self.play(title.animate.shift(DOWN * OFF), run_time=run_time)
        self.titles.add(title)

    # a : "Vowels" down from the top, left column
    @subscene
    def vowels_title(self):
        self._down_from_top(_title("Vowels", -COL_X), 0.5)

    # b : "Consonants" down from the top, right column
    @subscene
    def consonants_title(self):
        self._down_from_top(_title("Consonants", COL_X), 0.5)

    def _bullet_in(self, text, side, k, run_time):
        b = _bullet(text, side, k)
        self.play_items([b], run_time=run_time)
        self.bullets.add(b)

    # c : bullet "Really common" up-fades on the left
    @subscene
    def common(self):
        self._bullet_in("More common", -1, 0, 0.6)

    # d : the tier list in from the left, under the bullet
    def _setup_tiers_in(self):
        self.tiers = tl.filled_list(TIERS["letters"], names=TIERS["names"],
                                    panel_width=tl.panel_width_for(TIERS["letters"]),
                                    panels=False, token=P05._tier_tile)
        room_h = LEFT_TOP - LEFT_BOTTOM
        self.tiers.scale(TIER_SHRINK * min(LEFT_W / self.tiers.width, room_h / self.tiers.height))
        self.tiers.move_to([-COL_X, (LEFT_TOP + LEFT_BOTTOM) / 2, 0])
        fits(self.tiers, "the tier list")
        self.tiers.shift(LEFT * OFF_X)

    @subscene
    def tiers_in(self):
        self._setup_tiers_in()
        self.quick_whoosh_sfx(1.2)
        self.play(self.tiers.animate.shift(RIGHT * OFF_X), run_time=1.2)

    def _spotlight(self, letters, run_time):
        self.play(*tl.emphasize_letters([(self.tiers, TIERS["letters"])], letters),
                  run_time=run_time)

    # e : every letter but A, E, I, O dims
    @subscene
    def emph_aeio(self):
        self._spotlight("AEIO", 0.6)

    # f : the spotlight to U
    @subscene
    def emph_u(self):
        self._spotlight("U", 0.6)

    # g : the spotlight to Y
    @subscene
    def emph_y(self):
        self._spotlight("Y", 0.6)

    # h : the Y back to full with every other letter: no letter emphasised
    @subscene
    def deemph_y(self):
        self.play(*tl.reset_letters([(self.tiers, TIERS["letters"])]), run_time=0.6)

    # i : the tier list off the left
    @subscene
    def tiers_out(self):
        self.quick_whoosh_sfx(1.2)
        self.play(self.tiers.animate.shift(LEFT * OFF_X), run_time=1.2)
        self.remove(self.tiers)
        self.tiers = None

    # j : bullet "Less risk of losing turn"
    @subscene
    def less_risk(self):
        self._bullet_in("Less risk of losing turn", -1, 1, 0.6)

    # k : bullet 'Told "No More Vowels"'
    @subscene
    def no_more_vowels(self):
        self._bullet_in("Told “No More Vowels”", -1, 2, 0.6)

    # l : the board up from the bottom on the left, its letters partly showing
    def _setup_board_in(self):
        self.board = Board()
        self.board.show_puzzle(PHRASE)
        self.board.show_letters(SHOWING)
        self.board.scale(HALF, scale_stroke=True)
        pill = CategoryPill(CATEGORY).scale(HALF, scale_stroke=True)
        pill.next_to(self.board, DOWN, buff=PILL_BUFF * HALF)
        self.left = VGroup(self.board, pill)
        self.left.move_to([-COL_X, BOARD_TOP - self.left.height / 2, 0])
        fits(self.left, "the board")
        self.left.shift(DOWN * OFF)

    @subscene
    def board_in(self):
        self._setup_board_in()
        self.quick_whoosh_sfx(1.2)
        self.play(self.left.animate.shift(UP * OFF), run_time=1.2)

    # m : U is called: its tile lights and shows (05's `_call`)
    @subscene
    def fill_u(self):
        # 05's quick reveal timing (the user); the tail holds for the glock's ring
        reveal = self.board.reveal(FILL, step=REVEAL_STEP, delay=REVEAL_DELAY,
                                   tail=2.3)
        for t in reveal.light_times:
            self.sfx(GLOCK[0], at=t, gain=GLOCK[1])
        for t in reveal.show_times:
            self.sfx(LETTER_THUD[0], at=t, gain=LETTER_THUD[1])
        self.play(reveal, run_time=reveal.run_time)

    # n : the board back off the bottom
    @subscene
    def board_out(self):
        self.quick_whoosh_sfx(1.2)
        self.play(self.left.animate.shift(DOWN * OFF), run_time=1.2)
        self.remove(self.left)
        self.left = self.board = None

    # o : bullet "Give money" on the right
    @subscene
    def give_money(self):
        self._bullet_in("Give money", 1, 0, 0.6)

    # p : bullet "More helpful to solve puzzle" on the right
    @subscene
    def more_helpful(self):
        self._bullet_in("More helpful to solve puzzle", 1, 1, 0.6)

    # q : everything off the top as the chart's frame and title come up; the bars grow
    def _setup_chart(self):
        self.chart = _chart(DATA["bands"], CHART_CENTER, CHART_W, CHART_H, TICK_SIZE,
                            [0, 0.25, 0.5, 0.75, 1.0], 4)
        self.chart_title = _title(CHART_TITLE, 0)
        fits(VGroup(self.chart, self.chart_title), "the chart")
        self.chart.bars.set_opacity(0)        # up with the frame unseen, then grown
        self.chart.shift(DOWN * OFF)
        self.chart_title.shift(DOWN * OFF)

    @subscene
    def chart(self):
        self._setup_chart()
        leaving = VGroup(self.titles, self.bullets)
        self.whoosh_sfx(1.5)
        self.play(leaving.animate.shift(UP * OFF), self.chart.animate.shift(UP * OFF),
                  self.chart_title.animate.shift(UP * OFF), run_time=1.5)
        self.remove(leaving)
        self.titles = self.bullets = None
        self.chart.bars.set_opacity(1)        # grow_bars collapses them before a frame
        self.bars_up_sfx(0)
        grow_bars(self, self.chart.bars, 0.85, lag=0.05)     # the sound's length (sounds.py BAR_UP)

    # r : every bar becomes four, one per length quartile (the notebook's chart)
    def _setup_quartiles(self):
        """Four bars per band, each a quartile's, side by side across the band's bar; and
        the legend. Placed by band number (every quartile has all 20 bands)."""
        g = self.chart.chart_geom
        n = 100 // BAND
        w = g["width"] / n * BAR_RATIO / len(DATA["quartiles"])
        self.qbars = []                       # [quartile][band] -> its bar
        for k, (q, color) in enumerate(zip(DATA["quartiles"], Q_COLORS)):
            ch = get_bar_chart([(str(b["band"]), b["rate"]) for b in q["bands"]],
                               center=g["center"], width=g["width"], height=g["height"],
                               y_max=1.0, n_slots=n, bar_color=color,
                               bar_ratio=BAR_RATIO / len(Q_COLORS), show_labels=False)
            ch.bars.shift(RIGHT * (k - (len(Q_COLORS) - 1) / 2) * w)
            self.qbars.append(list(ch.bars))
        self.legend = VGroup()
        for k, (q, color) in enumerate(zip(DATA["quartiles"], Q_COLORS)):
            lo, hi = q["letters"]
            y = LEGEND_AT[1] - k * LEGEND_PITCH
            sw = Square(LEGEND_SWATCH, fill_color=color, fill_opacity=1, stroke_width=0)
            sw.move_to([LEGEND_AT[0] + LEGEND_SWATCH / 2, y, 0])
            lab = crisp_text(f"{lo}–{hi} letters", font_size=LEGEND_SIZE, color=WHITE)
            lab.next_to(sw, RIGHT, buff=0.15)
            self.legend.add(VGroup(sw, lab))
        fits(self.legend, "the quartile legend")

    @subscene
    def quartiles(self):
        self._setup_quartiles()
        split = [TransformFromCopy(main, row[i])
                 for row in self.qbars for i, main in enumerate(self.chart.bars)]
        self.play(*split, self.chart.bars.animate.set_opacity(0), FadeIn(self.legend),
                  run_time=0.8)

    # s : and back: each band's four bars become its one again
    @subscene
    def back(self):
        merge = [Transform(row[i], main.copy().set_opacity(1))
                 for row in self.qbars for i, main in enumerate(self.chart.bars)]
        self.play(*merge, self.chart.bars.animate.set_opacity(1), FadeOut(self.legend),
                  run_time=0.8)
        self.remove(*[b for row in self.qbars for b in row])
        self.qbars = self.legend = None

    # t : the logistic line drawn over the bars
    def _setup_logistic(self):
        g = self.chart.chart_geom
        left = g["center"][0] - g["width"] / 2
        ts = np.linspace(0, 100, 101)
        self.curve = VMobject(stroke_color=WHITE, stroke_width=LINE_STROKE)
        self.curve.set_points_smoothly([[left + t / 100 * g["width"],
                                         g["base"] + _p_total(t) * g["height"], 0]
                                        for t in ts])

    @subscene
    def logistic(self):
        self._setup_logistic()
        self.sfx(LINE_DRAW[0], gain=LINE_DRAW[1])
        self.play(Create(self.curve), run_time=0.7)     # LINE_DRAW's length

    # u : the title stays; the chart off the left as the 3D chart, already at its angle,
    #     comes in from the right; then its bars grow (the user: no camera move here)
    def _setup_grid(self):
        self.axes = ThreeDAxes(x_range=[0, C_MAX, 10], y_range=[0, V_MAX, 10],
                               z_range=[0, 1, 0.25], x_length=C_MAX * UNIT,
                               y_length=V_MAX * UNIT, z_length=Z_LEN,
                               axis_config={"color": WHITE, "include_tip": False})
        self.axes.shift(AX_ORIGIN - self.axes.c2p(0, 0, 0))
        picklable(self.axes)
        tick = lambda s: crisp_text(s, font_size=AXIS_TICK_SIZE, color=WHITE)
        name = lambda s: crisp_text(s, font_size=LABEL_SIZE, color=WHITE)
        # [0] consonant numbers and name, [1] vowel numbers and name, [2] success's; all
        # face the camera, each name turned to run along its axis on screen (`_axis_angles`)
        self.axis_labels = VGroup(
            VGroup(*[tick(f"{c}%").move_to(_pt(c, -TICK_OUT, 0)) for c in range(0, C_MAX, 10)],
                   name("% Filled (Consonants)").move_to(_pt(C_MAX / 2, -NAME_OUT_C, 0))),
            VGroup(*[tick(f"{v}%").move_to(_pt(-TICK_OUT, v, 0))
                     for v in range(10, V_MAX + 1, 10)],
                   name("% Filled (Vowels)").move_to(_pt(-NAME_OUT_V, V_MAX / 2, 0))),
            VGroup(*[tick(_pct(z)).move_to(_pt(-TICK_OUT, V_MAX, z)) for z in (0.5, 1.0)],
                   name("Success").move_to(_pt(0, V_MAX, SUCCESS_Z))),
        )
        # the z axis at the floor's back-left corner, clear of the vowel axis's labels
        self.axes.z_axis.shift(_pt(0, V_MAX, 0) - _pt(0, 0, 0))
        ax, ay = self._axis_angles()
        self.axis_labels[0][-1].rotate(ax)
        self.axis_labels[1][-1].rotate(ay)
        cells = [(BAND * (c["cband"] + 0.5), BAND * (c["vband"] + 0.5), c["rate"])
                 for c in DATA["cells"]]
        self.bars = bar_grid(cells, _pt, BAND * UNIT * BAR_FILL, Z_LEN, color=BAR_COLOR,
                             stroke_color=BG_COLOR)
        self.chart3d = VGroup(self.axes, self.axis_labels, self.bars)

    def _axis_angles(self):
        """The on-screen angles of the x (consonant) and y (vowel) axes, for the camera as
        it is now: its rotation matrix's first two rows are the screen's x and y. (The
        camera only rebuilds that matrix when it draws a frame, so it is rebuilt here: just
        after set_camera_orientation it still holds the old angle.)"""
        self.camera.reset_rotation_matrix()
        R = self.camera.get_rotation_matrix()
        return np.arctan2(R[1, 0], R[0, 0]), np.arctan2(R[1, 1], R[0, 1])

    @subscene
    def grid(self):
        # The 2D chart and title are pinned to the screen, so the camera can take the 3D
        # chart's angle at once with nothing on screen changing; the new chart then comes
        # in along the screen's right, i.e. the camera's x row. With no perspective, so
        # sliding across does not turn it.
        old = VGroup(self.chart, self.curve)
        self.camera.add_fixed_in_frame_mobjects(old, self.chart_title)
        self.set_camera_orientation(phi=TILT_PHI, theta=TILT_THETA, frame_center=TILT_CENTER, zoom=TILT_ZOOM,
                                    focal_distance=NO_PERSPECTIVE)
        self._setup_grid()
        self.camera.add_fixed_orientation_mobjects(*[m for g in self.axis_labels for m in g])
        # the x and y numbers and names are depth-sorted with the bars and surface, so what
        # stands in front of them hides them (text is otherwise always drawn on top)
        VGroup(self.axis_labels[0], self.axis_labels[1]).set_shade_in_3d(True)
        self.camera.reset_rotation_matrix()          # (see _axis_angles)
        across = self.camera.get_rotation_matrix()[0] * OFF_X
        self.chart3d.shift(across)
        self.add(self.axes, self.axis_labels, self.bars)
        self.whoosh_sfx(1.5)
        self.play(old.animate.shift(LEFT * OFF_X), self.chart3d.animate.shift(-across),
                  run_time=1.5)
        self.remove(old)
        self.chart = self.curve = None
        self.bars_up_sfx(0)
        self.play(grow_bar_grid(self.bars), run_time=0.85)     # the sound's length (BAR_UP)

    # v : the surface fills in continuously from low probability to high: its edge a line
    #     of equal probability cutting the fixed mesh (three_d.RevealSurface); each bar
    #     dims as the edge passes it
    def _setup_surface(self):
        self.surface = RevealSurface(_surface_point, [0, C_MAX], [0, V_MAX], SURFACE_RES,
                                     fill_color=ACCENT_GOLD, stroke_color=BG_COLOR)
        self.bar_k = [_k(_consonant_at(b.get_center()), _vowel_at(b.get_center()))
                      for b in self.bars]

    def _fill(self, alpha):
        f = DATA["joint_fit"]
        k = alpha * K_FULL
        self.surface.fill_to(f["bc"], f["bv"], k)
        for bar, kb in zip(self.bars, self.bar_k):
            o = 1 - (1 - BAR_DIM) * float(np.clip((k - kb) / DIM_WINDOW, 0, 1))
            bar.set_fill(opacity=o).set_stroke(opacity=o)

    @subscene
    def surface(self):
        self._setup_surface()
        self.add(self.surface)
        self.play(UpdateFromAlphaFunc(VGroup(self.surface, self.bars),
                                      lambda _, a: self._fill(a)),
                  run_time=1.5, rate_func=linear)
        picklable(self.surface)              # done filling: drop its function
        self.bar_k = None

    # w : the 50% line drawn on the surface, edge to edge, and its label "50% Chance"
    def _setup_line50(self):
        c0, c1 = _line_c(V_MAX), _line_c(0)
        self.line = Line(_pt(c0, V_MAX, 0.5), _pt(c1, 0, 0.5), color=LINE50_3D_COLOR,
                         stroke_width=LINE_STROKE).set_z_index(LINE50_Z)
        self.line_label = crisp_text(LINE50_LABEL, font_size=LABEL_SIZE, color=LINE50_3D_COLOR,
                                     weight=BOLD)          # bold, to hold on the yellow
        half = self.line_label.width / 2 / UNIT                # in consonant points
        c = _line_c(LINE50_LABEL_V) + LINE50_LABEL_GAP + half
        self.line_label.move_to(_pt(c, LINE50_LABEL_V, _p_joint(c, LINE50_LABEL_V)))
        self.line_label_flat = _pt(c, LINE50_LABEL_V, 0)

    @subscene
    def line50(self):
        self._setup_line50()
        self.camera.add_fixed_orientation_mobjects(self.line_label)
        self.sfx(LINE50_DRAW[0], gain=LINE50_DRAW[1])
        self.play(Create(self.line), run_time=0.24)    # LINE50_DRAW's length
        self.play(FadeIn(self.line_label), run_time=0.5)

    # x : the bars, surface and z axis fade (the title stays); overhead; the line drops to
    #     the floor; the axis names turn along their axes
    @subscene
    def flatten(self):
        ax, ay = self._axis_angles()
        # the title stays (the user)
        leaving = VGroup(self.bars, self.surface, self.axes.z_axis, self.axis_labels[2])
        self.move_sfx(2.5)
        self.move_camera(phi=0, theta=-90 * DEGREES, zoom=FLAT_ZOOM, frame_center=ORIGIN,
                         added_anims=[FadeOut(leaving),
                                      self.line.animate.shift(IN * 0.5 * Z_LEN)
                                      .set_color(LINE50_COLOR),
                                      self.line_label.animate.move_to(self.line_label_flat)
                                      .set_color(LINE50_COLOR),
                                      Rotate(self.axis_labels[0][-1], -ax),
                                      Rotate(self.axis_labels[1][-1], PI / 2 - ay)],
                         run_time=2.5)
        self.remove(self.bars, self.surface)
        self.bars = self.surface = None
        # flat now: the x axis drawn by z_index, over the 50% line (the user). A 3D
        # axis is shade_in_3d, which the 3D camera draws before every plain stroke
        # whatever its z_index
        for m in self.axes.x_axis.get_family():
            m.shade_in_3d = False
        self.axes.x_axis.set_z_index(1)

    # y : the right triangle along the line, a leg per marker tick (the user: in x, not w)
    def _triangle_points(self):
        """The triangle's corners: p on the line, q over -1 (TRI_OVER points) from it, r up
        from q by the fit's slope, back on the line."""
        c_q = TRI_C - TRI_OVER
        return (_pt(TRI_C, _line_v(TRI_C), 0), _pt(c_q, _line_v(TRI_C), 0),
                _pt(c_q, _line_v(c_q), 0))

    def _setup_triangle(self):
        p, q, r = self._triangle_points()
        # round caps, so the two legs meet cleanly at the corner; under the 50% line,
        # which is under the x axis (the user, 2026-11-22)
        self.over = Line(p, q, color=ACCENT_GOLD, stroke_width=LINE_STROKE,
                         cap_style=CapStyleType.ROUND).set_z_index(TRI_Z)
        self.up = Line(q, r, color=ACCENT_GOLD, stroke_width=LINE_STROKE,
                       cap_style=CapStyleType.ROUND).set_z_index(TRI_Z)

    @subscene
    def triangle(self):
        self._setup_triangle()
        self.sfx(TRI_DRAW[0][0], gain=TRI_DRAW[0][1])
        self.play(Create(self.over), run_time=0.26)     # the first tick's length
        self.wait(0.07)                                  # the ticks' gap in the recording
        self.sfx(TRI_DRAW[1][0], gain=TRI_DRAW[1][1])
        self.play(Create(self.up), run_time=0.24)       # the second tick's length

    # z : the triangle's 1 and 1.55 rise in as list items, with the tut (the user: a beat
    #     of their own after the triangle)
    def _setup_numbers(self):
        p, q, r = self._triangle_points()
        rise = -DATA["joint_fit"]["slope"]
        self.over_label = crisp_text("1", font_size=TRI_LABEL_SIZE, color=ACCENT_GOLD)
        self.over_label.move_to((p + q) / 2 + DOWN * TRI_LABEL_GAP)
        self.up_label = crisp_text(f"{rise:.2f}", font_size=TRI_LABEL_SIZE, color=ACCENT_GOLD)
        self.up_label.move_to((q + r) / 2 + LEFT * (TRI_LABEL_GAP + self.up_label.width / 2))

    @subscene
    def numbers(self):
        self._setup_numbers()
        self.play_items([self.over_label, self.up_label], run_time=0.6)
