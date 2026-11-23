"""Scene 10: the Mystery Wedge. 09's table goes off the top as Round 2's wheel comes up;
yellow lands on a Mystery Wedge and calls H; the safe $1,000 a letter, undone; the two
wedges brought up big and flipped, $10,000 and BANKRUPT; Mystery Values, the simple
reading as two areas; then the model's should-flip tables, by appearances, round money
and margin, and what players actually did by margin.

  a wheel_in      — 09's last frame (rebuilt live from 09's module) off the top as the
                    Round 2 wheel, bare and full height (08e's), comes up from the bottom
  b emph          — the two Mystery Wedges emphasised, the rest to WHEEL_DIM (08f's)
  c spin          — in one move, the wheel down to its wheel-view spot (back to full), the
                    view and the pointers down from the top together (the user: the wheel
                    comes up to meet them); then yellow spins to Mystery 1. The wheel STAYS UP (the
                    user), through e
  d call_h        — yellow's bubble H (the user: its own beat)
  e safe          — the two H's quick-score as yellow's box counts up $2,000, the bubble fading
  f undo          — the box back to $0; the H's stay (the user: the money, not the letters)
  g wedges        — both Mystery Wedges come off the wheel, uncovering the spaces under
                    them, and fly up, upright, big, side by side (the landed one left),
                    the landed one's border going, as everything behind fades
  h flip_win      — the left one flips to its $10,000 face
  i flip_bankrupt — the right one flips to BANKRUPT
  j values        — off the top; Mystery Values and the left bar up from the bottom: half
                    its width $10,000 tall, half 0, each half 50%, labelled $10,000 and
                    Bankrupt (08k-q's money bars: width a chance, height dollars)
  k consonants    — the right bar up, the full width, $5,000 tall, $5,000 above it
  l consonant_label — 5 Consonant Appearances on the bar's left; a dividing line at each
                    $1,000 (the user, 2026-11-13)
  m red           — a red bar from the Bankrupt half's 0 down off the frame
  n emph_win      — the $10,000 half emphasised
  o emph_bankrupt — the Bankrupt half (and the red bar) emphasised
  p emph_right    — the right bar emphasised
  q deemph        — everything back to full
  r flip_usage    — off the top; from the bottom, Mystery Flip Frequency, Actual and Model
                    growing (17i's graph; the user, 2026-11-13)
  s table_appear  — the graph off the top; How Often Should People Flip? and the table by
                    consonant appearances up from the bottom
  t table_money   — the table off the left, the one by round money in from the right
  u table_margin  — the same, by game margin
  v historical    — the table shifts left as the Historical Flip % column comes in

Follows 09 (animated) and ends into talking head THG, so it opens on 09's last frame and
ends with the table up.

09'S LAST FRAME IS REBUILT LIVE (the shared rule, 2026-11-09): 09's module is loaded by
path and its own `_setup_table` builds the table, so the frame follows 09 as it changes.
The view's state (the board back to T, yellow's $2,500, yellow's turn) is 09h's end, read
from 09's constants.

NUMBERS: all from assets/mystery_cache.json (assets/mystery_data.py), wedges.ipynb's
"Should the Mystery Wedge be flipped?" over 518 pickups (games from 2016-10-28, USABLE and
non-theme-week), checked against its saved output:
  r — of the 518, Actual 71.4% flipped (370), Model 58.3% should (302)
  s — should flip % by appearances (1 / 2 / 3 / 4+): 78 / 54 / 28 / 3
  t — by round money held: $0-999 70, $1,000-2,499 59, $2,500-4,999 39, $5,000-7,499 23,
      $7,500+ 0 (the notebook's top two bands pooled, 23 pickups)
  u — by margin to the higher-ranked opponent before the round: 87 81 68 55 54 20 18 11
  v — the % of the same pickups that flipped, by margin: 72 77 72 67 75 68 70 59
  $10,000, $1,000 a letter, 50% — the rule (the notebook's FLIP_VALUE, MYSTERY_VALUE);
  $5,000 = 5 x $1,000 (the script); H's two copies from the puzzle.

REUSE MAP
  09's frame (a)  — 09's module: ScoreboardView with 09's PHRASE/CATEGORY/FIRST/
                    START_MONEY, to_wheel_view, then 09's `_setup_table` and view_k
                    (09prize_wedge.py:524-552); off the top with whoosh_sfx
                    (08finish_game.py:599-602)
  wheel (a)       — assets/wheel.py `Wheel(round=2)` (both Mystery Wedges at MYSTERY_POS),
                    full height at 08e's FULL_R (08finish_game.py:359-371), up from
                    DOWN * OFF in the same play
  emph (b)        — 08's `_emph` (08finish_game.py:377-400): scoreboard `_fades`
  view, pointers (c) — ScoreboardView + to_wheel_view + place_wheel (08c,
                    08finish_game.py:276-294); the move a step a frame (09's _view_to);
                    yellow's turn by WHEEL_DIM / POINTER_DIM
  spin (c)        — config `play_spin(in_place=True, turns=0)` (09prize_wedge.py:321)
  bubble, score (d) — scoreboard `guess_bubble` + config `play_bubble`; 02's reveal with
                    its glock and thud, the box's `count_anim` alongside (01intro.py:131),
                    no money flying (the user: off by default)
  undo (e)        — the box's `count_anim` back, as 09e's (09prize_wedge.py:246-270)
  wedges up (f)   — take_wedge's flight (scoreboard.py:302-319), to the middle instead of
                    the corner; the fade behind multiplies each piece's opacity (09's
                    _looks/_set_looks), so the board's hidden letters stay hidden; MOVE
  flip (g, h)     — NEW (no sibling): the wedge narrows to nothing about its vertical
                    axis and widens again showing its face; quick whoosh, REGISTER for
                    the $10,000, the BANKRUPT whistle for the BANKRUPT
  faces (g, h)    — a Wheel built with $10000 (light green, the user's, from the show)
                    and BANKRUPT where the Mystery Wedges are, its two spaces turned
                    upright as the fronts are
  bars (i-o)      — bpkfigures.bar_graph `get_stacked_column` and `grow_bars` as 08k-q,
                    08's MONEY_LABEL_SIZE white labels, BAR_UP / BAR_DOWN, the rest to DIM
                    (WHEEL_DIM) with `_fades` (08finish_game.py:596-662); title 07j's look
                    (crisp_text 44 bold, y 3.5), up with its content
  % colours (p-s) — wordle's `win_color`, red to green round the hue wheel, halfway at
                    50% as wordle 18's and 19's tables (copied: wordle is its only home)
  tables (p-s)    — 08's hand-laid rows on bpkfigures.table `row_stripes`
                    (08finish_game.py:698-720), 08's TABLE_SIZE; p up with the title as 08r
                    (08finish_game.py:735-743); q, r: off the left / in from the right with
                    whoosh_sfx; s: move_sfx, the new column faded in as the table moves

FLAGGED (choices the script and the user did not settle):
  - the $10,000 face's text is black, as a value's on a light space
  - the scores are stand-ins: yellow $1,500 (the user: money before the H), the others
    $0; yellow to $3,500 in d and back in e
  - f: the faded view, wheel and pointers at WHEEL_DIM times their opacity
  - i-k: the $10,000 half LIGHT_GREEN, the right bar LIGHT_BLUE (the user swapped
    them), the red bar LIGHT_RED; "50%" under each half, the names above; the
    Bankrupt half's "50%" drawn over k's red bar, which runs down through it
  - p-s: the colour from the exact %, not the rounded one; the % as whole numbers; column headers bold white (no sibling: 03's and 08's
    tables have none); every cell centred on its column
  - r's labels: a hyphen range where both ends are positive (as q's), "to" where one is
    negative
  - no sound for the emphasis changes (as 08)

Render:  render 10a --very-fast
"""
from pathlib import Path
from types import MethodType, SimpleNamespace
import colorsys
import importlib.util
import math
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from bpkfigures.bar_graph import grow_bars, get_stacked_column, get_bar_chart
from bpkfigures.table import row_stripes
from assets.scoreboard import (ScoreboardView, guess_bubble, bubble_out, place_wheel,
                               to_wheel_view, _fades, fade_to, SEATS,
                               WHEEL_DIM, POINTER_DIM)
from assets.tiles import fits
from assets.wheel import (Wheel, Pointers, LAYOUT, POSITION_COLORS, TOP_DOLLAR, TD_POS,
                          MYSTERY_POS)
from assets.mystery_data import load

# scene 09's module, for its last frame (loaded by path, as 09 loads 08)
_spec = importlib.util.spec_from_file_location(
    "prize_wedge_09", Path(__file__).resolve().parent / "09prize_wedge.py")
P09 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P09)

# scene 17's module, for u's graph: its Wild Usage Frequency chart's size and place,
# and 12's bar names and % labels through it (loaded by path, as 17 loads 12)
_spec = importlib.util.spec_from_file_location(
    "wild_card_17", Path(__file__).resolve().parent / "17wild_card.py")
P17 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P17)

DATA = load()

PHRASE = "AND THEN THERE WERE NONE"     # the script's
PHRASE_LINES = "AND THEN\nTHERE WERE\nNONE"   # on the board in 3 lines (the user, 2026-11-22)
assert " ".join(PHRASE_LINES.split()) == PHRASE, "PHRASE_LINES must spell PHRASE"
CATEGORY = "TITLE"
HIDDEN_C = "DHWO"                        # c: everything filled in but these
SHOWN_C = "".join(sorted(set(PHRASE.replace(" ", "")) - set(HIDDEN_C)))
LETTER = "H"                             # d: the script's
SEAT = "yellow"                          # the script: yellow spins
START_MONEY = 1500                       # FLAGGED: a stand-in (the user: money before the H)
MYSTERY_VALUE = DATA["mystery_value"]    # $1,000 a letter
FLIP_VALUE = DATA["flip_value"]          # $10,000
LANDED, OTHER = MYSTERY_POS              # c: yellow lands on Mystery 1, LOSE A TURN's left
SPIN_FROM = 23                           # at the top before c's spin: 6 spaces clockwise to Mystery 1 (17), was 13 from 6 (the user: a shorter spin)
SPIN_PEAK = 2.0                          # 02's

OFF = 9.5                                # 05's: a shift that takes a thing off the frame
SIDE_OFF = 16.0                          # q, r: off the side, the table's whole width
TITLE_Y, TITLE_SIZE = 3.5, 44            # 03j's title
FULL_R = 4.15                            # a: the ring's outer radius, full height (08e's)

# f-h: the two wedges, upright, side by side
WEDGE_H = 3.6
WEDGE_X = 2.4                            # their centres, either side of the middle
FADE = WHEEL_DIM                         # f: everything behind, times this

# i-o: the bars, one dollar scale; widths are chances of one width
BAR_W = 5.0
LEFT_X0 = -6.5                           # the left bar's left edge
RIGHT_X0 = 1.5                           # the right bar's left edge (was 1.0: l's label on its left needs the room)
BASE_Y = -2.6                            # the bars' bottom
UNIT = 0.00044                           # height per dollar
DOWN_TO = -5.0                           # k: the red bar's bottom, below the frame
WIN_COLOR, SAFE_COLOR, LOSS_COLOR = LIGHT_GREEN, LIGHT_BLUE, LIGHT_RED   # the user's
DIM = WHEEL_DIM                          # 08's: an un-emphasised part
MONEY_LABEL_SIZE = 28                    # 07's, 08's
LABEL_GAP = 0.2
DIVIDE_GAP = 0.05                        # l: the right bar's dividing lines (07's TIER_GAP, 08's PART_GAP)
V_TITLE = "Mystery Values"               # the script's
CONSONANTS = 5                           # j: the script's 5 consonant appearances

# p-s: the tables
T_TITLE = "How Often Should People Flip?"   # the script's
# u (the user, 2026-11-13: how often people should and do flip, as 17i's Wild Card graph):
# of the 518 pickups, the % flipped (Actual) and the % where flipping is better (Model),
# wedges.ipynb's "they flipped in 370 (71.4%)" and "flipping is better in 302 (58.3%)"
U_TITLE = "Mystery Flip Frequency"     # FLAGGED: not the script's; 17's title mirrored
U_BARS = [("Actual", 100 * DATA["flipped"] / DATA["n"]),
          ("Model", 100 * DATA["flip_better"] / DATA["n"])]
TABLE_SIZE = 40                          # 08's
HEAD_SIZE = 32
HEAD_Y = 2.35
ROW_Y0, ROW_PITCH = 1.45, 0.72
COL_X = (-2.6, 2.6)                      # two columns' centres
S_SHIFT = -1.8                           # s: the table's move left
COL3_X = 5.2                             # s: the third column's centre, after the move
STRIPE_PAD = 0.5                         # the stripes past the outer columns' text
TABLES = {
    "appearances": ("Consonant Appearances", "Should Flip %"),
    "money_scene": ("Round Money", "Should Flip %"),
    "margin": ("Game Margin", "Should Flip %"),
}
# the rows' labels on screen, by the cache's bands (the user, 2026-11-10: 4+, $7,500+, and
# the margins in dollars as the round money is). The margin bands include their top end
# (the notebook's pd.cut), the round money bands their bottom.
ROW_LABELS = {
    # (first number, joiner, second number): ranges with "to", every "to" aligned and
    # every number right-aligned (the user, 2026-11-22)
    "1": ("1", None, None),
    "2": ("2", None, None),
    "3": ("3", None, None),
    "4 or more": ("4", "+", None),
    "$0-999": ("$0", "to", "$999"),
    "$1,000-2,499": ("$1,000", "to", "$2,499"),
    "$2,500-4,999": ("$2,500", "to", "$4,999"),
    "$5,000-7,499": ("$5,000", "to", "$7,499"),
    "$7,500 or more": ("$7,500", "+", None),
    "below -10K": ("-$10,000", "or less", None),
    "-10K to -5K": ("-$9,999", "to", "-$5,000"),
    "-5K to -2K": ("-$4,999", "to", "-$2,000"),
    "-2K to 0": ("-$1,999", "to", "$0"),
    "0 to 2K": ("$1", "to", "$2,000"),
    "2K to 5K": ("$2,001", "to", "$5,000"),
    "5K to 10K": ("$5,001", "to", "$10,000"),
    "10K or more": ("$10,001", "+", None),
}
TO_GAP = 0.2                             # the space either side of "to" / before "or less"
HISTORICAL = "Historical Flip %"         # s: the script's

_pct = lambda v: f"{round(v)}%"
# p-s: a % coloured red to green, as wordle's tables (18slant_price.py:309,
# 19hard_mode.py:751): wordle's `win_color` (assets/strategy_line.py:73), copied verbatim,
# with its halfway point at 50% as those tables' TABLE_MID
WIN_LOW, WIN_HIGH = LIGHT_RED, LIGHT_GREEN
TABLE_MID = 0.5


def win_color(rate, mid=TABLE_MID):
    """wordle's: a rate (0..1) on the red -> green scale, halfway at `mid`, via a power
    law in the loss rate, interpolated round the hue wheel."""
    p = math.log(0.5) / math.log(1 - mid)
    t = 1 - (1 - rate) ** p
    (h0, s0, v0), (h1, s1, v1) = (colorsys.rgb_to_hsv(*ManimColor(c).to_rgb())
                                  for c in (WIN_LOW, WIN_HIGH))
    hsv = [a + (b - a) * t for a, b in ((h0, h1), (s0, s1), (v0, v1))]
    return ManimColor.from_rgb(colorsys.hsv_to_rgb(*hsv))


def _pct_color(v):
    return win_color(v / 100)


def _looks(mob):
    """09's: every piece's (fill, stroke, background stroke) opacity."""
    return P09._looks(mob)


def _times(mob, factor, owner=None, **kwargs):
    """`mob`'s every piece fading to `factor` times its opacity now (an animation): what
    is hidden (a board's unshown letters, an unseen border) stays hidden."""
    looks = _looks(mob)
    return UpdateFromAlphaFunc(owner or mob,
                               lambda _, a: P09._set_looks(mob, looks, interpolate(1, factor, a)),
                               **kwargs)


def _label(text, color=WHITE, weight=NORMAL):
    return crisp_text(text, font_size=MONEY_LABEL_SIZE, color=color, weight=weight)


def _upright(wheel, i):
    """The turn that stands wheel space i upright, rim at the top (take_wedge's)."""
    _, _, turn = wheel.pose()
    return (PI / 2 - wheel.space_angle(i) - turn + PI) % TAU - PI


def _face_wheel():
    """The Round 2 wheel with the Mystery Wedges' faces in their places: $10000 where
    Mystery 1 is, stacked down the wedge as a value is, on light green (the user,
    2026-11-09, from S44 episode 39), and BANKRUPT where Mystery 2 is."""
    layout = list(LAYOUT)
    colors = dict(POSITION_COLORS)
    layout[TD_POS], colors[TD_POS] = TOP_DOLLAR[3500]
    layout[LANDED] = "$" + f"{FLIP_VALUE:,}"
    colors[LANDED] = (LIGHT_GREEN, BLACK)
    layout[OTHER] = "BANKRUPT"
    colors.pop(OTHER, None)                  # BANKRUPT's own black and white
    return Wheel(layout=layout, colors=colors, top_dollar_pos=TD_POS)


class Mystery(WheelOfFortuneScene):
    """BEAT MAP
    wheel_in      — 09's frame off the top; the Round 2 wheel up from the bottom
    emph          — the Mystery Wedges emphasised
    spin          — the wheel to its spot, the view and pointers in; yellow spins Mystery
    call_h        — yellow calls H
    safe          — the two H's at $1,000 each, quick-scored
    undo          — the H's money undone
    wedges        — both Mystery Wedges up big, everything behind faded
    flip_win      — the left one flips: $10,000
    flip_bankrupt — the right one flips: BANKRUPT
    values        — off the top; Mystery Values, the left bar
    consonants    — the right bar up, $5,000 above it
    consonant_label — 5 Consonant Appearances on its left; a line at each $1,000
    red           — the red bar down off the frame
    emph_win      — the $10,000 half emphasised
    emph_bankrupt — the Bankrupt half emphasised
    emph_right    — the right bar emphasised
    deemph        — back to full
    flip_usage    — off the top; Mystery Flip Frequency, Actual and Model up
    table_appear  — the graph off the top; How Often Should People Flip?, by appearances
    table_money   — by round money, in from the right
    table_margin  — by game margin, in from the right
    historical    — the Historical Flip % column in, the table shifting left
    """

    def setup_scene(self):
        # 09's last frame (09i's end), rebuilt from 09's module: the view as 09h leaves
        # it (the board back to its first consonant, yellow's money, yellow's turn), in
        # the wheel view, then shrunk to the left as 09i does; the table 09i brings in
        v = ScoreboardView(P09.PHRASE, P09.CATEGORY)
        v.board.show_letters(P09.FIRST)
        v.boxes.box(P09.SEAT).set_value(P09.START_MONEY)
        for s in SEATS:
            if s != P09.SEAT:
                v.boxes.box(s).set_opacity(WHEEL_DIM)
        P09._done(to_wheel_view(v))
        ns = SimpleNamespace(view=v)
        ns._title_line = MethodType(P09.PrizeWedge._title_line, ns)
        P09.PrizeWedge._setup_table(ns)
        ns.table_new.shift(LEFT * P09.OFF)
        c = v.core().get_center()
        v.scale(ns.view_k, about_point=c, scale_stroke=True)
        v.shift(P09.TABLE_VIEW_CENTER - v.core().get_center())
        self.add(v, ns.table_new)

    # ── the beats' steps ──────────────────────────────────────────────────────────

    def _guess(self, text, run_time):
        self.bubble = guess_bubble(self.view, text)
        self.play_bubble(self.bubble, run_time=run_time)

    def _score(self, letter, value, run_time=None):
        """QUICK SCORING (the user's term; 09f's `_quick`, 12's `_quick_score`): every tile
        of `letter` lit at once with ONE glock, every letter shown P09.QUICK_STEP later
        with ONE thud, the bubble fading as they light, yellow's box counting up by
        `value` a copy over the reveal (the user, 2026-11-13). `run_time` scales the
        whole."""
        box = self.view.boxes.box(SEAT)
        to = START_MONEY + value * PHRASE.count(letter)
        reveal = self.view.board.reveal(letter, run_time, step=0, delay=P09.QUICK_STEP)
        self.sfx(GLOCK[0], gain=GLOCK[1])
        self.sfx(LETTER_THUD[0], at=reveal.show_times[0], gain=LETTER_THUD[1])
        self.play(reveal, bubble_out(self.bubble, 0, 0.5, reveal.run_time),
                  box.count_anim(to), run_time=reveal.run_time)
        box.end_count()
        self.bubble = None

    # a : 09's frame off the top as the Round 2 wheel, bare and full height, comes up
    def _setup_wheel_in(self):
        w = self.wheel = Wheel(round=2)
        self.pointers = Pointers(w)
        w.show_at_top(SPIN_FROM)
        self.rise = place_wheel(w, self.pointers)
        VGroup(w, self.pointers).shift(self.rise)
        # the wheel-view pose, for c to go back to
        self.wv_center = w.ring.get_center()
        self.wv_width = w.ring.width
        for s in SEATS:
            if s != SEAT:
                self.pointers.of(s).set_opacity(POINTER_DIM)
        self.pointers.shift(UP * OFF)            # c brings them down, with the view
        c = w.ring.get_center()
        w.scale(2 * FULL_R / w.ring.width, about_point=c, scale_stroke=True)
        w.shift(ORIGIN - w.ring.get_center())
        fits(w, "a's wheel")
        w.shift(DOWN * OFF)

    @subscene
    def wheel_in(self):
        self._setup_wheel_in()
        leaving = Group(*self.mobjects)
        self.whoosh_sfx(1.5)
        self.play(leaving.animate.shift(UP * OFF), self.wheel.animate.shift(UP * OFF),
                  run_time=1.5)
        self.remove(leaving, *leaving.submobjects)

    # b : the Mystery Wedges emphasised (08f's `_emph`)
    def _emph(self, keep, run_time):
        w = self.wheel
        n = len(w.layout)
        targets = [(w.space(i), 1.0 if keep(i) else WHEEL_DIM) for i in range(n)]
        ring = 1.0 if all(keep(i) for i in range(n)) else WHEEL_DIM
        targets += [(w.ring, ring), (w.pegs, ring)]
        self.play(_fades(targets, w), run_time=run_time)

    @subscene
    def emph(self):
        self._emph(lambda i: i in MYSTERY_POS, run_time=0.8)

    # c : the wheel to its wheel-view spot (back to full), the view down from the top,
    #     the pointers down with it; then yellow spins to Mystery 1
    def _setup_spin(self):
        self.view = ScoreboardView(PHRASE_LINES, CATEGORY)
        self.view.board.show_letters(SHOWN_C)
        self.view.boxes.box(SEAT).set_value(START_MONEY)
        for s in SEATS:                          # yellow's turn
            if s != SEAT:
                self.view.boxes.box(s).set_opacity(WHEEL_DIM)
        P09._done(to_wheel_view(self.view))
        self.view.shift(UP * OFF)

    def _wheel_back(self):
        """The wheel from the middle to its wheel-view spot and size, its dims lifting:
        a step each frame, so its opacities can move as it does."""
        w = self.wheel
        n = len(w.layout)
        parts = [w.space(i) for i in range(n)] + [w.ring, w.pegs]
        starts = [P09._looks(m) for m in parts]
        full = [[(1.0 if f > 0 else 0, 1.0 if s > 0 else 0, b) for f, s, b in st]
                for st in starts]
        c0, k = w.ring.get_center(), self.wv_width / w.ring.width
        done = [1.0]

        def step(_, a):
            s = interpolate(1, k, a)
            c = w.ring.get_center()
            w.scale(s / done[0], about_point=c, scale_stroke=True)
            w.shift(interpolate(c0, self.wv_center, a) - w.ring.get_center())
            done[0] = s
            for m, st, fu in zip(parts, starts, full):
                P09._set_looks(m, [tuple(interpolate(x, y, a) for x, y in zip(p, q))
                                   for p, q in zip(st, fu)])
        return UpdateFromAlphaFunc(w, step)

    @subscene
    def spin(self):
        self._setup_spin()
        self.add(self.view, self.pointers)
        self.whoosh_sfx(1.5)
        self.play(self._wheel_back(), self.view.animate.shift(DOWN * OFF),
                  self.pointers.animate.shift(DOWN * OFF), run_time=1.5)
        self.play_spin(self.view, self.wheel, self.pointers, self.rise, LANDED, SEAT,
                       spin_time=1.0, settle=0.8, peak=SPIN_PEAK, in_place=True, turns=0)

    # d : yellow calls H (the user: a beat of its own)
    @subscene
    def call_h(self):
        self._guess(LETTER, run_time=0.3)

    # e : the H's show; the safe option, $1,000 each
    @subscene
    def safe(self):
        self._score(LETTER, MYSTERY_VALUE)

    # f : the box back; the H's stay (the user, 2026-11-10: undo the money, not the letters)
    @subscene
    def undo(self):
        box = self.view.boxes.box(SEAT)
        self.play(box.count_anim(START_MONEY), run_time=0.6)
        box.end_count()

    # g : both Mystery Wedges up, upright and big, side by side; everything behind fades
    def _setup_wedges(self):
        w = self.wheel
        # the spaces under the Mystery Wedges, from a wheel without them at the same
        # pose, slipped in under their fills, dimmed as the rest (09b's `_setup_take`)
        bare = Wheel(round=2, mystery_1=False, mystery_2=False)
        c, _, turn = w.pose()
        c0 = bare.ring.get_center()
        bare.rotate(turn, about_point=c0)
        bare.scale(w.ring.width / bare.ring.width, about_point=c0, scale_stroke=True)
        bare.shift(c - c0)
        for i in MYSTERY_POS:
            first = min(w.fills.submobjects.index(f) for f in w._space_fills[i])
            under = bare.space(i).set_opacity(WHEEL_DIM)
            for m in reversed(list(under)):
                w.fills.submobjects.insert(first, m)
        faces = _face_wheel()
        self.fronts, self.fronts_end, self.faces = [], [], []
        for i, x in zip((LANDED, OTHER), (-WEDGE_X, WEDGE_X)):
            front = w.space(i).copy().set_opacity(1).set_z_index(5)
            end = front.copy().rotate(_upright(w, i))
            end.scale(WEDGE_H / end.height, scale_stroke=True).move_to([x, 0, 0])
            face = faces.space(i).copy().set_z_index(5)
            face.rotate(_upright(faces, i))
            face.scale(WEDGE_H / face.height, scale_stroke=True).move_to([x, 0, 0])
            self.fronts.append(front)
            self.fronts_end.append(end)
            self.faces.append(face)
        fits(VGroup(*self.fronts_end, *self.faces), "f's wedges")

    def _fly(self, k):
        """Front k's flight from its space to the middle, turning upright and growing
        (take_wedge's)."""
        m0, end = self.fronts[k].copy(), self.fronts_end[k]
        angle = _upright(self.wheel, (LANDED, OTHER)[k])
        kk = end.height / m0.copy().rotate(angle).height
        c0, c1 = m0.get_center(), end.get_center()

        def step(m, a):
            m.become(m0).rotate(angle * a).scale(interpolate(1, kk, a), scale_stroke=True)
            m.move_to(interpolate(c0, c1, a))
        return UpdateFromAlphaFunc(self.fronts[k], step)

    @subscene
    def wedges(self):
        self._setup_wedges()
        self.add(*self.fronts)
        for i in MYSTERY_POS:                    # the wedges leave the wheel: the copies
            space = self.wheel.space(i)          # fly, what is under them shows
            P09._set_looks(space, _looks(space), 0)
        self.move_sfx(1.4)
        # the landed wedge's border goes with it (after the wheel's fade, so it wins)
        self.play(self._fly(0), self._fly(1), _times(self.view, FADE),
                  _times(self.wheel, FADE), _times(self.pointers, FADE),
                  fade_to(self.wheel.border(LANDED), 0, self.wheel), run_time=1.4)

    # g, h : a wedge flips to its face
    def _flip(self, k, sound, run_time):
        """Front k narrows to nothing about its vertical axis and widens again as its
        face (an animation), `sound` (name, gain) as the face appears."""
        front, face = self.fronts_end[k], self.faces[k]

        def step(m, a):
            c = np.cos(PI * a)
            m.become(front if c > 0 else face)
            m.stretch(max(abs(c), 1e-3), dim=0)
        self.quick_whoosh_sfx(run_time)
        self.sfx(sound[0], at=run_time / 2, gain=sound[1])
        self.play(UpdateFromAlphaFunc(self.fronts[k], step), run_time=run_time)

    @subscene
    def flip_win(self):
        self._flip(0, REGISTER, run_time=0.8)

    @subscene
    def flip_bankrupt(self):
        self._flip(1, BANKRUPT, run_time=0.8)

    # j : off the top; Mystery Values and the left bar up from the bottom
    def _setup_values(self):
        half = BAR_W / 2
        self.win_bar = get_stacked_column([FLIP_VALUE], [WIN_COLOR], width=half, unit=UNIT).shift(
            [LEFT_X0 + half / 2, BASE_Y, 0])
        self.bk_x = LEFT_X0 + 1.5 * half
        self.win_pct = _label("50%").next_to([LEFT_X0 + half / 2, BASE_Y, 0], DOWN,
                                             buff=LABEL_GAP)
        # over k's red bar, which runs down through it
        self.bk_pct = _label("50%").next_to([self.bk_x, BASE_Y, 0], DOWN,
                                            buff=LABEL_GAP).set_z_index(1)
        self.win_name = _label(f"${FLIP_VALUE:,}").next_to(self.win_bar, UP, buff=LABEL_GAP)
        self.bk_name = _label("Bankrupt").next_to([self.bk_x, BASE_Y, 0], UP, buff=LABEL_GAP)
        self.v_title = crisp_text(V_TITLE, font_size=TITLE_SIZE, color=WHITE,
                                  weight=BOLD).move_to([0, TITLE_Y, 0])
        # j's bar and k's, in the chart from the start at opacity 0 (each comes in as
        # a part of it, as 08's)
        self.right_bar = get_stacked_column([CONSONANTS * MYSTERY_VALUE], [SAFE_COLOR],
                                            width=BAR_W, unit=UNIT).shift(
            [RIGHT_X0 + BAR_W / 2, BASE_Y, 0])
        # k: its value above it, as the left bar's; l: what it is, on its left, and a
        # dividing line at each $1,000 (the user, 2026-11-13)
        self.right_value = _label(f"${CONSONANTS * MYSTERY_VALUE:,}").next_to(
            self.right_bar, UP, buff=LABEL_GAP)
        self.right_name = crisp_paragraph(f"{CONSONANTS} Consonant", "Appearances",
                                          font_size=MONEY_LABEL_SIZE, color=WHITE,
                                          alignment="right").next_to(
            self.right_bar, LEFT, buff=LABEL_GAP)
        self.right_lines = VGroup(*[
            Rectangle(width=BAR_W, height=DIVIDE_GAP, stroke_width=0, fill_color=BG_COLOR,
                      fill_opacity=1).move_to([RIGHT_X0 + BAR_W / 2,
                                               BASE_Y + k * MYSTERY_VALUE * UNIT, 0])
            for k in range(1, CONSONANTS)])
        # from the 0 down past the frame's bottom: a column standing on DOWN_TO, grown
        # down from its top (k)
        self.red_bar = get_stacked_column([(BASE_Y - DOWN_TO) / UNIT], [LOSS_COLOR],
                                          width=half, unit=UNIT).shift(
            [self.bk_x, DOWN_TO, 0]).segments[0]
        fits(VGroup(self.win_bar, self.win_pct, self.bk_pct, self.win_name, self.bk_name,
                    self.v_title, self.right_bar, self.right_value, self.right_name),
             "j-l's bars")
        assert self.right_name.get_left()[0] > self.bk_x + BAR_W / 4, \
            "5 Consonant Appearances meets the left chart"
        self.chart = VGroup(self.win_bar, self.win_pct, self.bk_pct, self.win_name,
                            self.bk_name, self.right_bar, self.right_value, self.right_name,
                            self.right_lines, self.red_bar)
        for m in (self.right_bar, self.right_value, self.right_name, self.right_lines,
                  self.red_bar):
            m.set_opacity(0)
        self.values_new = VGroup(self.v_title, self.chart).shift(DOWN * OFF)

    @subscene
    def values(self):
        self._setup_values()
        leaving = Group(*self.mobjects)
        # far enough that the whole wheel, which runs below the frame, clears the top
        rise = max(OFF, config.frame_y_radius - leaving.get_bottom()[1] + 0.2)
        self.whoosh_sfx(1.5)
        self.play(leaving.animate.shift(UP * rise), self.values_new.animate.shift(UP * OFF),
                  run_time=1.5)
        self.remove(leaving, *leaving.submobjects)
        self.remove(self.values_new)
        self.add(self.v_title, self.chart)
        self.view = self.wheel = self.pointers = self.rise = None
        self.fronts = self.fronts_end = self.faces = self.values_new = None

    # k : the right bar up, the full width, $5,000 tall
    def _right_bar_up(self, *, run_time, value_starts_at):
        """The right bar up over `run_time` with BAR_UP, its $5,000 fading in from
        `value_starts_at` seconds."""
        bar = self.right_bar.segments[0]
        bar.set_opacity(1)
        self.bars_up_sfx()
        grow_bars(self, [bar], run_time, extra=[
            _fades([(self.right_value, 1.0)], self.chart,
                   rate_func=squish_rate_func(smooth, value_starts_at / run_time, 1))])

    @subscene
    def consonants(self):
        # the right bar up, $5,000 above it
        self._right_bar_up(run_time=0.8, value_starts_at=0.32)

    # l : 5 Consonant Appearances on the bar's left, a dividing line at each $1,000 (the user)
    @subscene
    def consonant_label(self):
        self.play(_fades([(self.right_name, 1.0), *[(m, 1.0) for m in self.right_lines]],
                         self.chart), run_time=0.6)

    # m : a red bar from the Bankrupt half's 0 down off the frame
    @subscene
    def red(self):
        self.red_bar.set_opacity(1)
        name, gain, _ = BAR_DOWN
        self.sfx(name, gain=gain)
        grow_bars(self, [self.red_bar], 0.8, edge=UP)

    # l-o : each outcome emphasised, then back
    def _parts(self):
        return {"win": [self.win_bar, self.win_pct, self.win_name],
                "bankrupt": [self.red_bar, self.bk_pct, self.bk_name],
                "right": [self.right_bar, self.right_value, self.right_name,
                          self.right_lines]}

    def _emph_part(self, keep, run_time):
        targets = [(m, 1.0 if keep in (None, k) else DIM)
                   for k, ms in self._parts().items() for m in ms]
        self.play(_fades(targets, self.chart), run_time=run_time)

    @subscene
    def emph_win(self):
        self._emph_part("win", run_time=0.5)

    @subscene
    def emph_bankrupt(self):
        self._emph_part("bankrupt", run_time=0.5)

    @subscene
    def emph_right(self):
        self._emph_part("right", run_time=0.5)

    @subscene
    def deemph(self):
        self._emph_part(None, run_time=0.5)

    # p-s : the tables
    def _row_y(self, k):
        return ROW_Y0 - k * ROW_PITCH

    def _cell(self, text, k, color=WHITE):
        """A cell's text in row k, on the row's text baseline (left edge at x=0)."""
        return crisp_text(text, font_size=TABLE_SIZE, color=color,
                          baseline_at=(0, self._row_y(k) - self._digit_h() / 2))

    def _digit_h(self):
        return crisp_text("0", font_size=TABLE_SIZE).height

    def _column(self, header, cells, x, colors=None):
        """A column: its header centred on `x`, its cells (numbers) right-aligned, the
        block of them centred on `x`, in `colors` (default white)."""
        head = crisp_text(header, font_size=HEAD_SIZE, color=WHITE, weight=BOLD).move_to(
            [x, HEAD_Y, 0])
        colors = colors or [WHITE] * len(cells)
        body = VGroup(*[self._cell(c, k, col) for k, (c, col) in enumerate(zip(cells, colors))])
        right = x + max(m.width for m in body) / 2
        for m in body:
            m.shift(RIGHT * (right - m.get_right()[0]))
        return VGroup(head, body)

    def _range_column(self, header, labels, x):
        """The label column: each row's first number right-aligned to one edge, every
        "to" and "or less" starting at one x, the second numbers right-aligned to the
        column's right edge, a "+" right after its number. The block centred on `x`."""
        head = crisp_text(header, font_size=HEAD_SIZE, color=WHITE, weight=BOLD).move_to(
            [x, HEAD_Y, 0])
        rows = [(self._cell(a, k), b, self._cell(b, k) if b else None,
                 self._cell(c, k) if c else None)
                for k, (a, b, c) in enumerate(ROW_LABELS[l] for l in labels)]
        to_w = max([j.width for _, w, j, _ in rows if w == "to"], default=0)
        second_w = max([c.width for *_, c in rows if c is not None], default=0)
        to_x = TO_GAP                            # where every "to" starts; the first
        edge2 = to_x + to_w + TO_GAP + second_w  # numbers end at 0, the second here
        plus_gap = self._cell("$0+", 0).width - self._cell("$0", 0).width \
            - self._cell("+", 0).width           # "+" as close as it sets in "$0+"
        body = VGroup()
        for first, word, join, second in rows:
            first.shift(LEFT * first.get_right()[0])
            body.add(first)
            if word == "+":
                join.shift(RIGHT * (plus_gap - join.get_left()[0]))
            elif join is not None:
                join.shift(RIGHT * (to_x - join.get_left()[0]))
            if join is not None:
                body.add(join)
            if second is not None:
                second.shift(RIGHT * (edge2 - second.get_right()[0]))
                body.add(second)
        body.shift(RIGHT * (x - body.get_center()[0]))
        return VGroup(head, body)

    def _stripes(self, n, cols):
        left = min(c.get_left()[0] for c in cols) - STRIPE_PAD
        right = max(c.get_right()[0] for c in cols) + STRIPE_PAD
        return row_stripes([self._row_y(k) for k in range(n)], left, right,
                           ROW_PITCH).set_z_index(-1)

    def _table(self, key):
        rows = DATA[key]
        labels = list(rows)
        cols = [self._range_column(TABLES[key][0], labels, COL_X[0]),
                self._column(TABLES[key][1], [_pct(rows[l]["pct"]) for l in labels], COL_X[1],
                             [_pct_color(rows[l]["pct"]) for l in labels])]
        t = VGroup(*cols, self._stripes(len(labels), cols))
        t.cols = cols
        fits(t, f"{key}'s table")
        return t

    # r : the Mystery Values bars off the top; from the bottom, how often people should and do
    #     flip, as 17i's graph: the title and axis up, then Actual and Model grow (the user)
    def _setup_usage(self):
        self.u_title = crisp_text(U_TITLE, font_size=TITLE_SIZE, color=WHITE,
                                  weight=BOLD).move_to([0, TITLE_Y, 0])
        self.u_chart = get_bar_chart(U_BARS, center=P17.U_CENTER, width=P17.U_WIDTH,
                                     height=P17.U_HEIGHT, y_max=100, bar_color=LIGHT_BLUE,
                                     ink_color=WHITE, label_factory=P17.P12._name, x_axis=True)
        self.u_pcts = [crisp_text(f"{v:.1f}%", font_size=P17.P12.MONEY_LABEL_SIZE, color=WHITE)
                       .next_to(bar, UP, buff=P17.P12.PCT_GAP)
                       for bar, (_, v) in zip(self.u_chart.bars, U_BARS)]
        fits(VGroup(self.u_title, self.u_chart, *self.u_pcts), "u's chart")
        assert max(p.get_top()[1] for p in self.u_pcts) < self.u_title.get_bottom()[1] - 0.2, \
            "a % meets the title"
        self.u_coming = VGroup(self.u_title, self.u_chart.x_axis,
                               *self.u_chart.labels).shift(DOWN * OFF)

    def _swap_up(self, leaving, coming, *, run_time):
        """`leaving` off the top as `coming` (below the frame) comes up, with the whoosh:
        each frame swap in this scene (j's, r's)."""
        self.whoosh_sfx(run_time)
        self.play(leaving.animate.shift(UP * OFF), coming.animate.shift(UP * OFF),
                  run_time=run_time)
        self.remove(*leaving.submobjects)
        self.add(*coming.submobjects)

    def _usage_bars(self, *, run_time, pcts_start_at):
        """Actual and Model grow over `run_time` with one BAR_UP (12's), their %s fading in
        from `pcts_start_at` seconds (17i's)."""
        late = squish_rate_func(smooth, pcts_start_at / run_time, 1)
        self.bars_up_sfx(0)
        grow_bars(self, list(self.u_chart.bars), run_time, lag=0.3,
                  extra=[FadeIn(p, rate_func=late) for p in self.u_pcts])

    @subscene
    def flip_usage(self):
        self._setup_usage()
        # everything (Mystery Values and its bars) off the top; the graph's title and axis up
        self._swap_up(Group(*self.mobjects), self.u_coming, run_time=1.5)
        self.u_coming = None
        self.v_title = self.chart = self.win_bar = self.right_bar = self.red_bar = None
        self.win_pct = self.bk_pct = self.win_name = self.bk_name = self.right_name = None
        self.right_value = self.right_lines = None
        # Actual and Model grow, their %s in late
        self._usage_bars(run_time=1.2, pcts_start_at=0.48)

    # s : the graph off the top; How Often Should People Flip? and the table by consonant
    #     appearances up from the bottom
    @subscene
    def table_appear(self):
        self.table = self._table("appearances")
        self.t_title = crisp_text(T_TITLE, font_size=TITLE_SIZE, color=WHITE,
                                  weight=BOLD).move_to([0, TITLE_Y, 0])
        new = VGroup(self.t_title, self.table).shift(DOWN * OFF)
        graph = VGroup(self.u_title, self.u_chart.x_axis, *self.u_chart.labels,
                       *self.u_chart.bars, *self.u_pcts)
        self._swap_up(graph, new, run_time=1.5)
        self.remove(*graph.submobjects)
        self.u_title = self.u_chart = self.u_pcts = None

    def _next_table(self, key, run_time):
        new = self._table(key).shift(RIGHT * SIDE_OFF)
        self.whoosh_sfx(run_time)
        self.play(self.table.animate.shift(LEFT * SIDE_OFF), new.animate.shift(LEFT * SIDE_OFF),
                  run_time=run_time)
        self.remove(self.table)
        self.table = new

    # t : the table off the left, the one by round money in from the right
    @subscene
    def table_money(self):
        self._next_table("money_scene", 1.5)

    # u : by game margin, in from the right

    @subscene
    def table_margin(self):
        self._next_table("margin", 1.5)

    # v : the table shifts left as the Historical Flip % column comes in
    def _setup_historical(self):
        rows = DATA["margin_flipped"]
        assert list(rows) == list(DATA["margin"])
        self.col3 = self._column(HISTORICAL, [_pct(v["pct"]) for v in rows.values()], COL3_X,
                                 [_pct_color(v["pct"]) for v in rows.values()])
        moved = [c.copy().shift(RIGHT * S_SHIFT) for c in self.table.cols]
        self.stripes3 = self._stripes(len(rows), [*moved, self.col3])
        fits(VGroup(*moved, self.col3, self.stripes3), "s's table")
        self.col3.set_opacity(0)

    @subscene
    def historical(self):
        self._setup_historical()
        old_stripes = self.table[-1]
        self.add(self.col3)
        self.move_sfx(1.2)
        self.play(*[c.animate.shift(RIGHT * S_SHIFT) for c in self.table.cols],
                  Transform(old_stripes, self.stripes3),
                  self.col3.animate(rate_func=squish_rate_func(smooth, 0.3, 1)).set_opacity(1),
                  run_time=1.2)
