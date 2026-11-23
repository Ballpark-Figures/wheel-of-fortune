"""Scene 12: the prize round and the Express. 11's table off the top as Round 3's wheel view
comes up on PROVIDENCE, RHODE ISLAND; yellow solves for the $10,000 prize, then back to C and
L; the top 10 letters, N against E, and N's chance after a spin; the answer, as you would
with the prize at stake; then the Express: the spin, N, the wedge taken, five letters on the
ride and a miss, Bankrupt; and how often it should be ridden.

  a board_in      — 11's last frame (rebuilt live from 11's module) off the top as the
                    wheel view comes up from the bottom: the Round 3 wheel, the board all
                    but P, V, D and H, ON THE MAP, red $0, yellow $3,500, blue $6,250,
                    yellow's turn
  b solve         — yellow's bubble with the answer; the rest of the letters, yellow's box
                    counting up $10,000 meanwhile; the wheel stays up
  c prizes_in     — low on the left (13b's corner), Prize Values: pairs of bars, prize
                    wedge and Prize Puzzle, each band's share of its kind: <$7K, $1,000 bands, $15K+;
                    the bars grow up, the title, legend and $ ticks fade in
  d prizes_out    — and straight back down, the text fading (13c's)
  e undo          — the board back to C and L, one letter after another, the box counting
                    back to $3,500, yellow's turn back
  f letters       — the wheel off the bottom and the view into the left half; the top 10
                    letters' rows in on the right (07m's); no fading (the user)
  g spin_risk     — every consonant's bar slides left by 11/72 together, its faded
                    remains showing (07k's vowel cost); "(after spinning)" over N's
  h buy_e         — yellow buys E (the user: its own beat): its bubble, then its tiles, the
                    box counting $250 off meanwhile (no cost animation: the user)
  i answer        — yellow's bubble with the answer, and no more; both f's and g's bubbles
                    at the top of the frame, above the score boxes
  j spin          — in one move: the rows off the right, the bubble fading, the view back
                    to the wheel view, the wheel back up; then yellow spins to EXPRESS,
                    three-quarters of a turn (SPIN_FROM)
  k call_n        — yellow's bubble N
  l score_n       — two N's, the box counting $1,000 each
  m take          — the wheel down; the EXPRESS to the money-wedge spot (the board's
                    bottom-left corner), the red $700 under it
  n ride          — I, A, D, O, H, each in its bubble, then QUICK SCORING (the user's):
                    all its tiles lit with one glock, all shown with one thud, the box
                    counting in one go (up a consonant's $1,000s, down a vowel's $250; no
                    cost animation, the user)
  o bankrupt      — T in its bubble, a miss: the wrong sound and its box in, the BANKRUPT
                    whistle, the box to $0, the EXPRESS out with the poof, the turn to blue
  p title         — off the top; Riding Express Frequency up from the bottom
  q actual        — bar Actual up, its % above it, the x-axis with it
  r model         — bar Model
  s model_zero    — bar Model ($0 Consonants)

Follows 11 (animated) and ends into talking head THH, so it opens on 11's last frame and
ends with the chart up.

11'S LAST FRAME IS REBUILT LIVE (the shared rule): 11's module is loaded by path and its own
`setup_scene` builds every cell; `_end_of_11` puts them where 11i-q leave them (the table
shifted left, the Adjusted column in, Win % faded, every row in).

NUMBERS: all from assets/express_cache.json (assets/express_data.py):
  the rows (f)    — next_letter.PatternRates' chances with C and L showing (05/07/09's
                    rates): N 97.3% top, E 94.0% the top vowel; 61/72 of N, 82.4%, is below
                    E (asserted)
  11/72 (g)       — spin_or_solve.wheel_thirds(3): 11 lose thirds of 72 on the Round 3 wheel
  E (h), the top vowel; N x2 (k-l); I A D O H (n) — the likeliest letter of all each time, each a hit (asserted)
  T (o)           — the user's: every absent letter is at 0% there
  81.1% / 87.7% / 60.5% (q-s) — wedges.ipynb's "Should the Express be boarded?" over its 397
                    decided pickups: boarded, ride model says board, the same at $0 a
                    consonant (express_decision.score), checked against the saved output
  $10,000 (b)     — the script's; $1,000 a copy and $250 a vowel the rules
  Prize Values (c) — prizes.ipynb's first cell, games aired since 2021-10-31 (09's window):
                    197 prize-wedge and 916 Prize Puzzle prizes, each $1,000 band's % of its
                    kind, under $7K and $15K+ pooled (the user's), checked against the saved
                    output (means $8,876 / $9,675, medians $8,305 / $9,000)
  red $0 / yellow $3,500 / blue $6,250 — stand-ins (the user's pick)

REUSE MAP
  11's frame (a)  — 11's module (importlib, as 10 loads 09, 10mystery.py:129-132): its
                    `setup_scene`, `_head`, `_cell`, `_stripe_span` on a namespace (10's
                    MethodType pattern, 10mystery.py:301-306); off the top with whoosh_sfx
                    (10mystery.py:352-360)
  view, wheel (a) — ScoreboardView + place_wheel + to_wheel_view at once (09's set-up,
                    09prize_wedge.py:199-217), `Wheel(round=3)`; up from DOWN * OFF in the
                    same play as 11's frame goes off
  bubbles (b, h, i, k) — scoreboard `guess_bubble` + config `play_bubble`, over WEDGE_Z
                    (09prize_wedge.py:222-226), never scaled (as in the wheel view)
  solve (b)       — config `play_solve` with `turn_undim` and the bubble's FadeOut
                    (09prize_wedge.py:240-244), the box's `count_anim` and REGISTER with it
  Prize Values (c, d) — 13b/c's corner chart (13final_spin.py:203-242): its corner,
                    text sizes, grow_bars + bars_up_sfx(0) in and shrink_bars + BAR_DOWN out,
                    the text fading with them; the pairs 06q's (06vowels_consonants.py:
                    502-525): a get_bar_chart per kind over the same slots, offset in each
                    band, LIGHT_BLUE / LIGHT_ORANGE, its swatch legend; $ ticks 09d's look
  undo (e)        — 09's `_undo` (09prize_wedge.py:246-270), `pass_turn` and the box
                    counting back (09prize_wedge.py:421-431)
  view moves (f, j) — 09's `_view_to` (09prize_wedge.py:386-400); f to 09i's left-half
                    layout (09prize_wedge.py:524-530), the wheel off with it
                    (09prize_wedge.py:546-552); j back to a's wheel-view pose, the wheel
                    rising (09prize_wedge.py:497-503); whoosh each
  rows (f, g, j)  — 07's `_row` look (07vowel_cost.py:846-864): tiles at P05.LETTER_X, a
                    `get_stacked_bar` from P05.BAR_X0, vowels VOWEL_BAR, consonants
                    BAR_COLOR; in with play_items (07vowel_cost.py:937-939); no fading (the
                    user); off the right in j (09e's histogram off,
                    09prize_wedge.py:425-426)
  consonant bars (g) — 07k's vowel cost (07vowel_cost.py:778-784, 822-824) sideways: its
                    faded remains (07's FADED) under a cover of the whole chance, the cover
                    sliding left to 61/72 of it, with BAR_DOWN (the user); "(after
                    spinning)" over N's faded part (the user), FadeIn
  spin (j)        — config `play_spin(in_place=True, turns=0)` (09prize_wedge.py:321)
  letter call (k-l) — 10's `_score` (10mystery.py:315-330): the box counting, no money flying
                    (the user's default there)
  take (m)        — scoreboard `take_wedge` to `wedge_spot` (the money wedges', 02rules.py:
                    265-270) + `play_return`, with 09's `_setup_take` (09prize_wedge.py:
                    278-298) for the red $700 from a bare wheel at the same pose
  ride (n)        — bubbles as k's; quick scoring as 09f's `_quick` (09prize_wedge.py:438-449), the bubble
                    fading as the tiles light
  miss (o)        — config `play_miss` (scoreboard `miss_box`, WRONG, pass_turn), with
                    BANKRUPT, the box to $0 and the EXPRESS's FadeOut under the poof
                    (quick_whoosh, 03's `_poof`)
  title (p)       — 10i's look (crisp_text 44 bold white at y 3.5), up from the bottom as
                    everything goes off the top, whoosh (10mystery.py:528-541)
  bars (q-s)      — 07u's (07vowel_cost.py:1086-1127): bpkfigures.bar_graph `get_bar_chart`
                    with its x-axis, LIGHT_BLUE, `grow_bars` with bars_up_sfx(0) (one sound
                    for every bar: the user), the name and % fading in with it; % at 07's MONEY_LABEL_SIZE

SETTLED (the user, 2026-11-10): the board C L; the miss T; Actual the 397 decided pickups'
boarded %; Worth 0 the $0 run; b in the wheel view; c undoes the money; %s on
the bars; "(after spinning)" over the faded part; the EXPRESS poofs out on the Bankrupt; g
one move then the spin; red $0, yellow $3,500, blue $6,250; the red $700 under the EXPRESS. Later the
same day: the board on two lines; e's slide; f's bubble above the boxes; g's longer spin;
j's calls in bubbles, a ding and a count a copy; k's T in a bubble. Then: no fading in d;
every consonant down in e; E bought in f, so yellow starts with red's $3,500 and red $0;
every bar's sound the same. Then: E its own beat (f); the spin three-quarters
of a turn; the EXPRESS to the money-wedge spot; $0 Consonants; b adds the $10,000. Then:
Prize Values as two new beats, c and d (the old c-p now e-r): the full distribution in
pairs of bars, $500 bands, 13's corner, in and out as 13's; then pooled under $7K and from
$15K (the user: the bars were hard to tell apart); then $1,000 bands (the user's). (The letters above, before this line,
are each change's letters at the time.) Then m's calls with quick scoring, no vowel cost animation (the user's); none in h either.

FLAGGED (choices the script and the user did not settle):
  - SPIN_FROM 22: three-quarters of a turn to EXPRESS in the same 2 s
  - k counts the box (10's `_score`), where the plan said money flights
  - q-s's bars' y runs 0-100%, no y-axis
  - c's labels <$7K, $10K, $15K+: the pooled bands named at the axis's ends, one $10K tick
    between; $15K+ not >$15K, as five Prize Puzzle prizes are exactly $15,000
  - c: no y axis or %s (13's and 09's charts show none); the legend in the chart's top
    right (the user), a swatch a line (06q's)

Render:  render 12a --very-fast
"""
from pathlib import Path
from types import MethodType, SimpleNamespace
import importlib.util
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from bpkfigures.bar_graph import AXIS_Z, get_bar_chart, get_stacked_bar, grow_bars, shrink_bars
from bpkfigures import tier_list as tl
from assets.board import FRAME_WIDTH
from assets.scoreboard import (bubble_fade, ScoreboardView, guess_bubble, bubble_out, place_wheel,
                               to_wheel_view, pass_turn, turn_undim, SEATS, WHEEL_DIM,
                               POINTER_DIM, WEDGE_Z, take_wedge)
from assets.tiles import tiles, fits
from assets.wheel import Wheel, Pointers, EXPRESS_POS
from assets.express_data import load


def _module(name, file):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).resolve().parent / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


P09 = _module("prize_wedge_09", "09prize_wedge.py")    # its view moves, undo, take, quick fill
P11 = _module("win_prob_11", "11win_prob.py")          # its last frame
P07 = _module("vowel_cost_07", "07vowel_cost.py")      # its letter rows' look
P05 = P07.P05

DATA = load()
LET = DATA["letters"]
EX = DATA["express"]
LOSE = DATA["thirds"]["lose"] / DATA["thirds"]["of"]   # 11/72

PHRASE = LET["puzzle"]                   # the script's PROVIDENCE, RHODE ISLAND
CATEGORY = LET["category"]               # ON THE MAP
ANSWER = "PROVIDENCE,\nRHODE ISLAND"
BOARD_LINES = ANSWER                     # the board on two lines (the user, 2026-11-10)
assert BOARD_LINES.replace("\n", " ") == PHRASE
HIDDEN_A = LET["hidden_a"]               # a: everything but P V D H
SHOWN = LET["shown"]                     # c-k: C and L (the user's)
TOP = LET["top"]                         # f: the top 10, with their chances
CONSONANT, VOWEL = LET["consonant"], LET["vowel"]      # N, E
PICKUP = LET["pickup"]                   # k: N, two copies
RIDE = LET["ride"]                       # m: I A D O H
MISS = LET["miss"]                       # n: T
assert [c["letter"] in "AEIOU" for c in RIDE] == [True, True, False, True, False], \
    "n's beat is unrolled for I A D O H: vowel, vowel, consonant, vowel, consonant"
SEAT, NEXT = "yellow", "blue"            # the player; the turn after the Bankrupt
START = {"red": 0, "yellow": 3500, "blue": 6250}   # stand-ins (the user's: yellow has
                                                    # red's $3,500, so f can buy E)
PRIZE = 10000                            # b: the script's 10k
VALUE, VOWEL_COST = EX["value"], EX["vowel_cost"]   # $1,000 a copy, $250 a vowel
VOWELS = "AEIOU"                         # Y a consonant (the video's rule)
SPIN_FROM = 22                           # at the top before j's spin: 3/4 of a turn from
                                         # EXPRESS (the user: a longer spin than 08's 6)
SPIN_PEAK = 2.0                          # 02's

OFF = 9.5                                # 05's: a shift that takes a thing off the frame
TITLE_Y, TITLE_SIZE = 3.5, 44            # 03j's title
MONEY_LABEL_SIZE = 28                    # 07's
LETTERS_CENTER = np.array([-4.0, 0.0, 0])   # f: the shrunk view's core (09i's)
SPIN_LABEL = "(after spinning)"          # g: the script's
SPIN_LABEL_SIZE = 20
SPIN_LABEL_GAP = 0.08
BUBBLE_ABOVE = 0.2                       # h, i: the bubble's bottom above the boxes' top
                                         # (scoreboard's BUBBLE_BOX_GAP, the other way)

# c-d: Prize Values, low on the left of the wheel view (13b's corner and sizes)
PZ = DATA["prizes"]
PZ_TITLE = "Prize Values"                # the user's
PZ_SERIES = [("Prize Wedge", "Prize wedge", LIGHT_BLUE),       # 06q's series colours
             ("Prize Puzzle", "Prize Puzzle", LIGHT_ORANGE)]   # (the notebook's)
PZ_LEFT, PZ_BOTTOM = -7.6, -3.9          # 13's ROUNDS_LEFT / ROUNDS_BOTTOM
PZ_RIGHT = -4.1                          # clear of the board (-3.71) and pointers (-3.72)
PZ_H = 1.8                               # the tallest band's bar
PZ_BAR_RATIO = 0.85                      # of a band's slot, shared by its pair
PZ_TEXT_SIZE, PZ_TITLE_SIZE = 22, 28     # 13's ROUNDS_TEXT_SIZE / ROUNDS_TITLE_SIZE
PZ_TICKS = (10000,)                      # at its band edge; the pooled bands named apart
PZ_SWATCH, PZ_GAP = 0.2, 0.18

# q-s: the bars
B_TITLE = "Riding Express Frequency"     # the script's
B_BARS = [("Actual", EX["actual"]), ("Model", EX["model"]),
          ("Model\n($0 Consonants)", EX["worth_0"])]   # the script's names (the third the user's)
B_CENTER = np.array([0.0, -0.7, 0])
B_WIDTH, B_HEIGHT = 9.0, 4.8
PCT_GAP = 0.15


def _name(text):
    """A bar's name under it, a line per line of `text`."""
    return crisp_paragraph(*text.split("\n"), font_size=MONEY_LABEL_SIZE, color=WHITE,
                           alignment="center")


class Express(WheelOfFortuneScene):
    """BEAT MAP
    board_in      — 11's frame off the top; the wheel view up, all but P V D H
    solve         — yellow solves; $10,000 into the box
    prizes_in     — Prize Values, low on the left
    prizes_out    — and back down
    undo          — back to C and L, the box back to $0
    letters       — the view left; the top 10 rows
    spin_risk     — the consonants' bars slide left by 11/72, (after spinning)
    buy_e         — yellow buys E
    answer        — yellow's answer bubble
    spin          — back to the wheel view; yellow spins EXPRESS
    call_n        — N, in its bubble
    score_n       — two N's, $1,000 each
    take          — the wheel down, the EXPRESS to the money-wedge spot
    ride          — I A D O H, each called, counted a copy at a time
    bankrupt      — T missed: Bankrupt, the EXPRESS gone
    title         — off the top; Riding Express Frequency
    actual        — bar Actual
    model         — bar Model
    model_zero    — bar Model ($0 Consonants)
    """

    def _end_of_11(self):
        """11's last frame: its own set-up, then where 11i-q leave every cell."""
        ns = SimpleNamespace()
        for m in ("_row_y", "_cell", "_head", "_stripe_span"):
            setattr(ns, m, MethodType(getattr(P11.WinProb, m), ns))
        ns.add = lambda *mobs: None
        P11.WinProb.setup_scene(ns)
        shift = RIGHT * P11.I_SHIFT
        for m in (*ns.heads, *ns.events, *ns.wins):
            m.shift(shift)
        for m in (ns.heads[1], *ns.wins):
            m.set_opacity(P11.DIM)
        return [*ns.stripe_after.values(), *ns.heads, ns.adj_head, *ns.events, *ns.wins,
                *ns.adj_cells.values()]

    def setup_scene(self):
        # on screen from the first frame: 11's last frame (it is followed straight on)
        self.add(*self._end_of_11())
        self.bubble = None

    # ── the beats' steps ──────────────────────────────────────────────────────────

    def _box(self):
        return self.view.boxes.box(SEAT)

    def _guess(self, text, run_time):
        """Yellow calls `text` (a letter or a whole solve): its bubble grows (02's), over
        the held wedge (09's)."""
        self.bubble = guess_bubble(self.view, text).set_z_index(WEDGE_Z + 1)
        self.play_bubble(self.bubble, run_time=run_time)

    def _view_to(self, scale, center, rate_func=smooth):
        return P09.PrizeWedge._view_to(self, scale, center, rate_func)

    # a : 11's frame off the top as the wheel view comes up from the bottom
    def _setup_board_in(self):
        v = self.view = ScoreboardView(BOARD_LINES, CATEGORY)
        v.board.show_letters("".join(sorted({ch for ch in PHRASE if ch.isalpha()}
                                             - set(HIDDEN_A))))
        for s in SEATS:
            v.boxes.box(s).set_value(START[s])
            if s != SEAT:                       # yellow's turn
                v.boxes.box(s).set_opacity(WHEEL_DIM)
        self.wheel = Wheel(round=3)
        self.pointers = Pointers(self.wheel)
        self.wheel.show_at_top(SPIN_FROM)
        self.rise = place_wheel(self.wheel, self.pointers)
        VGroup(self.wheel, self.pointers).shift(self.rise)
        for s in SEATS:
            if s != SEAT:
                self.pointers.of(s).set_opacity(POINTER_DIM)
        P09._done(to_wheel_view(v))
        # the wheel-view pose, for g to go back to
        self.wv_core = v.core().get_center()
        self.wv_board_w = v.board.frame.width
        self.coming = VGroup(v, self.wheel, self.pointers).shift(DOWN * OFF)

    @subscene
    def board_in(self):
        self._setup_board_in()
        leaving = Group(*self.mobjects)
        self.add(self.coming)
        self.whoosh_sfx(1.5)
        self.play(leaving.animate.shift(UP * OFF), self.coming.animate.shift(UP * OFF),
                  run_time=1.5)
        self.remove(leaving, *leaving.submobjects, self.coming)
        self.add(self.view, self.wheel, self.pointers)
        self.coming = None

    # b : yellow solves; the box counts to $10,000 during it (the script's "during")
    @subscene
    def solve(self):
        self._guess(ANSWER, run_time=0.3)
        self.sfx(REGISTER[0], gain=REGISTER[1])
        self.play_solve(self.view.board, step=0.1,
                        also=[turn_undim(self.view.boxes, SEAT), bubble_fade(self.bubble),
                              self._box().count_anim(START[SEAT] + PRIZE)])   # the prize on
                                                                              # top (the user)
        self._box().end_count()
        self.bubble = None

    # c : low on the left, Prize Values: pairs of bars, prize wedge and Prize Puzzle, each
    #     band's share of its kind (the user: the full distribution, $1,000 bands, 13's corner)
    def _setup_prizes(self):
        n = len(PZ["kinds"]["Prize wedge"]["pct"])   # <$7K, 8 $1,000 bands, $15K+
        width = PZ_RIGHT - PZ_LEFT
        slot = width / n
        y_max = max(v for _, kind, _ in PZ_SERIES for v in PZ["kinds"][kind]["pct"])
        txt = lambda t: crisp_text(t, font_size=PZ_TEXT_SIZE, color=WHITE)
        edge = lambda d: PZ_LEFT + (1 + (d - PZ["low"]) / PZ["bin"]) * slot   # a band edge
        # the pooled bands' names aligned to the axis's ends (centred on their bands they
        # ran past the corner)
        ticks = VGroup(txt(f"<${PZ['low'] // 1000}K").align_to([PZ_LEFT, 0, 0], LEFT),
                       *[txt(f"${d // 1000}K").move_to([edge(d), 0, 0]) for d in PZ_TICKS],
                       txt(f"${PZ['top'] // 1000}K+").align_to([PZ_RIGHT, 0, 0], RIGHT))
        ticks.set_y(PZ_BOTTOM + ticks.height / 2)
        base = ticks.get_top()[1] + 0.12
        self.pz_axis = Line([PZ_LEFT, base, 0], [PZ_RIGHT, base, 0], color=WHITE,
                            stroke_width=3).set_z_index(AXIS_Z)   # over the bars
        # 06q's pairs: a chart per kind over the same slots, side by side in each band
        w = slot * PZ_BAR_RATIO / len(PZ_SERIES)
        self.pz_bars = []
        for k, (_, kind, color) in enumerate(PZ_SERIES):
            ch = get_bar_chart([(str(i), v) for i, v in enumerate(PZ["kinds"][kind]["pct"])],
                               center=[(PZ_LEFT + PZ_RIGHT) / 2, base + PZ_H / 2, 0],
                               width=width, height=PZ_H, y_max=y_max, n_slots=n,
                               bar_color=color, bar_ratio=PZ_BAR_RATIO / len(PZ_SERIES),
                               show_labels=False)
            ch.bars.shift(RIGHT * (k - (len(PZ_SERIES) - 1) / 2) * w)
            self.pz_bars += list(ch.bars)
        legend = VGroup()
        for name, _, color in PZ_SERIES:
            sw = Square(PZ_SWATCH, fill_color=color, fill_opacity=1, stroke_width=0)
            legend.add(VGroup(sw, txt(name).next_to(sw, RIGHT, buff=0.12)))
        # 06q's: one swatch a line, left-aligned; in the chart's top right (the user), over
        # the short bars of the high bands
        legend.arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        legend.move_to([PZ_RIGHT, base + PZ_H, 0], aligned_edge=UR)
        title = crisp_text(PZ_TITLE, font_size=PZ_TITLE_SIZE, color=WHITE,
                           weight=BOLD).next_to([0, base + PZ_H, 0], UP, buff=PZ_GAP)
        title.set_x((PZ_LEFT + PZ_RIGHT) / 2)
        top = max(b.get_top()[1] for b in self.pz_bars if b.get_left()[0] > legend.get_left()[0] - 0.05)
        assert top < legend.get_bottom()[1] - 0.05, "a bar reaches the legend"
        self.pz_text = VGroup(title, legend, ticks, self.pz_axis)
        whole = VGroup(self.pz_text, *self.pz_bars)
        fits(whole, "c's chart")
        assert whole.get_right()[0] < self.view.board.frame.get_left()[0] - 0.2, \
            (f"the chart meets the board ({self.view.board.frame.get_left()[0]:.2f}): title, "
             f"legend, ticks, axis right {[round(m.get_right()[0], 2) for m in self.pz_text]}")
        assert whole.get_right()[0] < self.pointers.get_left()[0] - 0.2, \
            "the chart meets the pointers"

    @subscene
    def prizes_in(self):
        self._setup_prizes()
        self.bars_up_sfx(0)
        grow_bars(self, self.pz_bars, 0.85, extra=[FadeIn(self.pz_text)])

    # d : and straight back down (13c's)
    @subscene
    def prizes_out(self):
        self.sfx(BAR_DOWN[0], gain=BAR_DOWN[1])
        shrink_bars(self, self.pz_bars, 0.85, extra=[FadeOut(self.pz_text)])
        self.remove(self.pz_text, *self.pz_bars)
        self.pz_text = self.pz_axis = self.pz_bars = None

    # e : back to C and L, one letter after another; the box back to $0 (the user)
    @subscene
    def undo(self):
        P09.PrizeWedge._undo(self, SHOWN, 1.6, 0.15, pass_turn(self.view.boxes, SEAT),
                             self._box().count_anim(START[SEAT], follow=True))
        self._box().end_count()

    # f : the wheel off the bottom and the view into the left half; the top 10 rows in
    #     (no fading: the user)
    def _row(self, letter, chance, slot):
        """07's row: the letter on its tile at P05.LETTER_X, its bar from P05.BAR_X0 (a
        vowel's VOWEL_BAR, a consonant's BAR_COLOR); a consonant's with its faded
        remains in two parts under a cover, for e."""
        y = P05._slot_y(slot)
        lab = tiles(letter, P05.LETTER_TILE).move_to([P05.LETTER_X, y, 0])
        lab.cells[0][1].set_color(tl.ink_color(letter, tl.WITHOUT_Y))
        lab.fade_level = 0
        color = P07.VOWEL_BAR if letter in VOWELS else P07.BAR_COLOR
        bar = get_stacked_bar([chance], [color], length=P05.BAR_FULL,
                              height=P05.BAR_H).shift([P05.BAR_X0, y, 0])
        row = VGroup(lab, bar)
        row.cover = None
        if letter not in VOWELS:
            # 07k's vowel cost, sideways: the faded remains under a cover of the whole
            # chance, which e slides left to the chance after a spin
            remains = get_stacked_bar([chance * (1 - LOSE), chance * LOSE], [color] * 2,
                                      length=P05.BAR_FULL, height=P05.BAR_H,
                                      opacity=P07.FADED).shift([P05.BAR_X0, y, 0])
            row = VGroup(lab, remains, bar)
            row.cover, row.kept_w = bar, chance * (1 - LOSE) * P05.BAR_FULL
        fits(row, f"{letter}'s row")
        row.letter, row.tile, row.bar = letter, lab, bar
        return row

    def _setup_letters(self):
        self.rows = [self._row(r["letter"], r["chance"], k) for k, r in enumerate(TOP)]
        assert [r.letter for r in self.rows].index(CONSONANT) == 0, "N is not the top row"
        k = FRAME_WIDTH * P05.HALF / self.view.board.frame.width
        core = self.view.core()
        right = LETTERS_CENTER[0] + core.width * k / 2
        assert right < P05.LETTER_X - P05.LETTER_TILE / 2 - 0.1, "the view meets the rows"
        self.letters_k = k

    @subscene
    def letters(self):
        self._setup_letters()
        self.whoosh_sfx(1.5)
        self.play(VGroup(self.wheel, self.pointers).animate.shift(-self.rise),
                  self._view_to(self.letters_k, LETTERS_CENTER), run_time=1.5)
        self.play_items(self.rows, run_time=0.75, lag_ratio=0.22)

    # g : every consonant's bar slides left by 11/72 together, its faded remains showing
    #     (07k's vowel cost, with its BAR_DOWN, the user); "(after spinning)" over N's
    #     faded part (the user)
    def _setup_spin_risk(self):
        bar = self.rows[0].bar
        self.spin_label = crisp_text(SPIN_LABEL, font_size=SPIN_LABEL_SIZE, color=WHITE)
        self.spin_label.next_to(bar, UP, buff=SPIN_LABEL_GAP).align_to(bar, RIGHT)
        fits(self.spin_label, "g's label")

    @subscene
    def spin_risk(self):
        self._setup_spin_risk()
        name, gain, _ = BAR_DOWN
        self.sfx(name, gain=gain)
        self.play(*[r.cover.animate.stretch_to_fit_width(r.kept_w, about_edge=LEFT)
                    for r in self.rows if r.cover is not None],
                  FadeIn(self.spin_label, rate_func=squish_rate_func(smooth, 0.4, 1)),
                  run_time=0.85)

    # h : yellow buys E (the user: its own beat); its bubble, as g's, at the top of the
    #     frame, above the score boxes (the user)
    def _guess_top(self, text, run_time):
        self.bubble = guess_bubble(self.view, text).set_z_index(WEDGE_Z + 1)
        lift = self.view.boxes.get_top()[1] + BUBBLE_ABOVE - self.bubble.get_bottom()[1]
        self.bubble.shift(UP * lift)
        # its top only: the tail's tip sits at the frame's edge by design (guess_bubble)
        assert self.bubble.get_top()[1] < config.frame_y_radius - 0.2, "a bubble is off the top"
        self.play_bubble(self.bubble, run_time=run_time)

    @subscene
    def buy_e(self):
        e = {"letter": VOWEL, "copies": PHRASE.count(VOWEL)}
        self._guess_top(VOWEL, run_time=0.3)
        self._ride_reveal(e, step=0.9, delay=0.4, count_time=0.4)

    # i : yellow's bubble with the answer, and no more (09g's), above the boxes
    @subscene
    def answer(self):
        self._guess_top(ANSWER, run_time=0.3)

    # j : in one move: the rows off the right, the bubble fading, the view back to the
    #     wheel view, the wheel back up; then yellow spins to EXPRESS
    @subscene
    def spin(self):
        rows = VGroup(*self.rows, self.spin_label)
        scale = self.wv_board_w / self.view.board.frame.width
        self.whoosh_sfx(1.5)
        self.play(rows.animate.shift(RIGHT * OFF), bubble_out(self.bubble, 0, 0.5, 1.5),
                  self._view_to(scale, self.wv_core),
                  VGroup(self.wheel, self.pointers).animate.shift(self.rise), run_time=1.5)
        self.remove(rows, *rows.submobjects)
        self.rows = self.spin_label = self.bubble = None
        self.play_spin(self.view, self.wheel, self.pointers, self.rise, EXPRESS_POS, SEAT,
                       spin_time=2.0, settle=0.8, peak=SPIN_PEAK, in_place=True, turns=0)

    # k : yellow calls N, in its bubble
    def _score(self, letter, value, run_time=None):
        box = self._box()
        to = box.counter.tracker.get_value() + value * PHRASE.count(letter)
        reveal = self.view.board.reveal(letter, run_time)
        for t in reveal.light_times:
            self.sfx(GLOCK[0], at=t, gain=GLOCK[1])
        for t in reveal.show_times:
            self.sfx("thud", at=t, gain=-18)
        self.play(reveal,
                  bubble_out(self.bubble, reveal.light_times[0], 0.5, reveal.run_time),
                  box.count_anim(to), run_time=reveal.run_time)
        box.end_count()
        self.bubble = None

    @subscene
    def call_n(self):
        self._guess(PICKUP["letter"], run_time=0.3)

    # l : two N's, $1,000 each, the box counting (the user: the call and the scoring as
    # two beats, as 10d-e)
    @subscene
    def score_n(self):
        assert PHRASE.count(PICKUP["letter"]) == PICKUP["copies"]
        self._score(PICKUP["letter"], VALUE)

    # m : the wheel down; the EXPRESS to the money-wedge spot, the red $700 under it
    def _setup_take(self):
        """09's `_setup_take` for the EXPRESS: the space it sits on, from a wheel at the
        same pose without it, slipped in under its fills."""
        w = self.wheel
        bare = Wheel(round=3, express=False)
        c, _, turn = w.pose()
        c0 = bare.ring.get_center()
        bare.rotate(turn, about_point=c0)
        bare.scale(w.ring.width / bare.ring.width, about_point=c0, scale_stroke=True)
        bare.shift(c - c0)
        first = min(w.fills.submobjects.index(f) for f in w._space_fills[EXPRESS_POS])
        self.under = bare.space(EXPRESS_POS).set_opacity(WHEEL_DIM)   # the wheel is dimmed
        for m in reversed(list(self.under)):
            w.fills.submobjects.insert(first, m)
        self.express_space = w.space(EXPRESS_POS)
        # to the money wedges' spot, the board's bottom-left corner (the user)
        return take_wedge(self.view, w, EXPRESS_POS)

    @subscene
    def take(self):
        wedge, move = self._setup_take()
        P09._set_looks(self.express_space, P09._looks(self.express_space), 0)
        self.play_return(self.view, self.wheel, self.pointers, self.rise, move, run_time=1.0)
        self.view.set_wedge(wedge)
        self.remove(self.wheel, self.pointers)   # below the frame: gone for good
        self.wheel = self.pointers = self.rise = self.under = self.express_space = None

    # n : the model's five letters on the ride, each called in its bubble (the user): a
    #     vowel's $250 counted off in its scoring (no cost animation); each scored with
    #     QUICK SCORING (the user's). `_copies` and `_ride_reveal` (a ding and a count a copy) are h's E
    def _copies(self, reveal, count_time):
        """The box up by VALUE as each of `reveal`'s letters shows, over `count_time`
        each (money_flights' count, without the flying values)."""
        box = self._box()
        v0 = box.counter.tracker.get_value()
        hits = reveal.show_times

        def step(_, a):
            t = a * reveal.run_time
            box.set_value(v0 + sum(VALUE * smooth(np.clip((t - h) / count_time, 0, 1))
                                   for h in hits))
        return UpdateFromAlphaFunc(box, step, rate_func=linear)

    def _ride_reveal(self, call, *, step, delay, count_time):
        """`call`'s tiles lighting `step` apart with the glock and showing `delay` later
        with the thud, the bubble fading as the first lights; a consonant's copies each
        counted into the box over `count_time` as it shows, a vowel's cost counted off over
        the reveal (no cost animation after scene 02: the user). Its timing is these three,
        keyword-only (a reveal's run time follows from them)."""
        letter = call["letter"]
        assert PHRASE.count(letter) == call["copies"]
        vowel = letter in VOWELS
        to = self._box().counter.tracker.get_value() + (-VOWEL_COST if vowel
                                                        else VALUE * call["copies"])
        reveal = self.view.board.reveal(letter, step=step, delay=delay,
                                        tail=0 if vowel else count_time)   # the last count
                                                                             # starts as its
                                                                             # letter shows
        for t in reveal.light_times:
            self.sfx(GLOCK[0], at=t, gain=GLOCK[1])
        for t in reveal.show_times:
            self.sfx("thud", at=t, gain=-18)
        self.play(reveal, bubble_out(self.bubble, reveal.light_times[0], 0.5, reveal.run_time),
                  self._box().count_anim(to) if vowel else self._copies(reveal, count_time),
                  run_time=reveal.run_time)
        if vowel:
            self._box().end_count()
        self.bubble = None
        assert abs(self._box().counter.tracker.get_value() - to) < 1e-6, \
            "a copy's $1,000 did not finish counting"

    def _quick_score(self, call, run_time):
        """QUICK SCORING (the user's term; 07m-t's and 09f's): every tile of the letter lit
        at once with ONE glock, every letter shown P07.QUICK_STEP later with ONE thud, the
        bubble fading as they light; the box counting over the reveal, up by a consonant's
        whole $1,000s or down by a vowel's cost (no cost animation: the user). `run_time`
        scales the whole (09's `_quick`)."""
        letter = call["letter"]
        assert PHRASE.count(letter) == call["copies"]
        box = self._box()
        to = box.counter.tracker.get_value() + (-VOWEL_COST if letter in VOWELS
                                                else VALUE * call["copies"])
        reveal = self.view.board.reveal(letter, run_time, step=0, delay=P07.QUICK_STEP)
        self.sfx(GLOCK[0], gain=GLOCK[1])
        self.sfx(LETTER_THUD[0], at=reveal.show_times[0], gain=LETTER_THUD[1])
        self.play(reveal, bubble_out(self.bubble, 0, 0.5, reveal.run_time),
                  box.count_anim(to), run_time=reveal.run_time)
        box.end_count()
        self.bubble = None

    @subscene
    def ride(self):
        i, a, d, o, h = RIDE
        self._guess(i["letter"], run_time=0.3)
        self._quick_score(i, run_time=0.6)
        self._guess(a["letter"], run_time=0.3)
        self._quick_score(a, run_time=0.6)
        self._guess(d["letter"], run_time=0.3)
        self._quick_score(d, run_time=0.6)
        self._guess(o["letter"], run_time=0.3)
        self._quick_score(o, run_time=0.6)
        self._guess(h["letter"], run_time=0.3)
        self._quick_score(h, run_time=0.6)

    # o : T, in its bubble, a miss: Bankrupt, the box to $0, the EXPRESS out with the poof
    @subscene
    def bankrupt(self):
        assert MISS not in PHRASE
        self._guess(MISS, run_time=0.3)
        wedge = self.view.drop_wedge()
        self.sfx(BANKRUPT[0], gain=BANKRUPT[1])
        self.quick_whoosh_sfx(0.8)
        self.play_miss(self.view, MISS, NEXT, self._box().count_anim(0, follow=True),
                       FadeOut(wedge), bubble_out(self.bubble, 0, 0.5, 0.8), run_time=0.8)
        self.bubble = None
        self._box().end_count()
        self.remove(wedge)

    # p : everything off the top; the title up from the bottom (10i's)
    def _setup_title(self):
        self.b_title = crisp_text(B_TITLE, font_size=TITLE_SIZE, color=WHITE,
                                  weight=BOLD).move_to([0, TITLE_Y, 0])
        fits(self.b_title, "p's title")
        self.b_title.shift(DOWN * OFF)

    @subscene
    def title(self):
        self._setup_title()
        leaving = Group(*self.mobjects)
        self.whoosh_sfx(1.5)
        self.play(leaving.animate.shift(UP * OFF), self.b_title.animate.shift(UP * OFF),
                  run_time=1.5)
        self.remove(leaving, *leaving.submobjects)
        self.view = None

    # q-s : the bars, one a beat (07u's)
    def _setup_actual(self):
        self.chart = get_bar_chart(B_BARS, center=B_CENTER, width=B_WIDTH, height=B_HEIGHT,
                                   y_max=100, bar_color=LIGHT_BLUE, ink_color=WHITE,
                                   label_factory=_name, x_axis=True)
        self.pcts = [crisp_text(f"{v:.1f}%", font_size=MONEY_LABEL_SIZE, color=WHITE)
                     .next_to(bar, UP, buff=PCT_GAP)
                     for bar, (_, v) in zip(self.chart.bars, B_BARS)]
        fits(VGroup(self.chart, *self.pcts), "q-s's chart")
        assert max(p.get_top()[1] for p in self.pcts) < self.b_title.get_bottom()[1] - 0.2, \
            "a % meets the title"

    def _bar(self, k):
        late = squish_rate_func(smooth, 0.4, 1)
        self.bars_up_sfx(0)                      # one sound for every bar (the user)
        grow_bars(self, [self.chart.bars[k]], 0.85, extra=[
            FadeIn(self.chart.labels[k]), FadeIn(self.pcts[k], rate_func=late),
            *([FadeIn(self.chart.x_axis)] if k == 0 else [])])

    @subscene
    def actual(self):
        self._setup_actual()
        self._bar(0)

    @subscene
    def model(self):
        self._bar(1)

    @subscene
    def model_zero(self):
        self._bar(2)
