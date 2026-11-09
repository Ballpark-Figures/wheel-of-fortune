"""Scene 08: once you know the answer, solve now or spin once more?

  a puzzle      — THE ANSWER TO THIS PUZZLE (CLUE), every letter but W, P and Z shown, the
                  boxes over it at $0, yellow's turn: on screen from the first frame (it
                  follows talking head THE), so a has no animation of its own
  b bubble      — yellow's bubble with the answer, the board left as it is
  c wheel       — the view shrinks up as the wheel (with a PRIZE wedge) rises, not turning;
                  the bubble fades
  d spin        — yellow spins: a money spin that creeps over the peg into the first third
                  of LOSE A TURN, with its sound
  e full_wheel  — the view and the pointers off the top; the wheel to the centre, full height
  f bad         — the Bankrupt and Lose a Turn spaces emphasised
  g mdw_off     — the MDW/BANKRUPT space flies off, a pink $500 under it; everything back
  h safe_half   — the 13 spaces with no Bankrupt or Lose a Turn emphasised
  i special     — Top Dollar, the Wild Card and the PRIZE emphasised (the user, over the
                  script's "valuable spaces on other side")
  j money       — off the top; Money Changes and the Current Round Money bar up from the bottom
  k lose        — the bar covered in pink from the top; 15% above it
  l opponent    — the pink extends down: Opponent's Round Money
  m consonant   — the green Consonant Earnings bar up from the pink's top right: 85%, $730
  n little      — the pink column shorter; the green emphasised
  o lots        — the pink column longer and emphasised
  p balance     — the pink column to $4,050, the areas equal; everything back; $4,050
  q table       — off the top; the board (all but P) and Score Cutoff by Consonant Copies, row 1
  r two         — row 2; the board all but the Zs
  s three       — row 3; the board all but the Ts
  t win_model   — (Win % Model); the cutoffs count to the win-% model's
  u no_million  — (No Million); the cutoffs count to the simple model's with the MDW taken

Follows talking head THE and ends into talking head THF, so it starts with the board up
and ends with the table up.

NUMBERS: all from assets/finish_game_cache.json (assets/finish_game_data.py):
  15% / 85%, $730  — early_rounds.ipynb's p_lose (11/72) and AVG_VALUE ($730.33)
  $4,050 / $8,100 / $12,150 — its no-minimum cutoffs, $4,050 x copies (k-s)
  $3,836 / $8,228 / $12,072 — regular.ipynb's spin-or-solve thresholds, Round 1, no prize (t)
  $5,117 / $10,233 / $15,350 — early_rounds.ipynb's cutoffs with MDW_TAKEN (u, the user's pick)
The bars' widths are p_lose and 1 - p_lose of one width, their heights one dollar scale,
so p's areas are equal by the model. j-o's pink heights are illustrative (no figure shown):
FLAGGED.

REUSE MAP
  board, boxes, pill (a-d) — assets/scoreboard.py `ScoreboardView` (02rules.py:217),
                    yellow's turn by its boxes' WHEEL_DIM (scoreboard.pass_turn's levels)
  bubble (b)      — scoreboard `guess_bubble`, config `play_bubble` (02rules.py:275-276)
  bubble out (c)  — scoreboard `bubble_out` (02rules.py:442)
  wheel up (c)    — scoreboard `place_wheel` + `to_wheel_view`, the wheel's rise as
                    config `play_return` moves it (config.py), the standard whoosh
  spin (d)        — config `play_spin` in place, LOSE_A_TURN at the stop (02rules.py:247)
  off the top (e, j, q) — a shift by OFF with whoosh_sfx (07vowel_cost.py:811-814)
  emphasis (f-i)  — scoreboard `_fades` (pass_turn's), the rest to WHEEL_DIM (the user)
  MDW off (g)     — quick_whoosh_sfx (one element going off)
  title (j, q)    — 07j's look: crisp_text 44 bold white at y 3.5, up with its content
                    (07vowel_cost.py:798, 813)
  bars (j-p)      — bpkfigures.bar_graph `grow_bars` for each part's entrance (k, l: from
                    the top, edge=UP), BAR_UP / BAR_DOWN as 07; resizing as one updater;
                    labels at 07's MONEY_LABEL_SIZE, white; inside the green bar navy bold
                    (07u's inside labels); the rest to DIM (0.2, 05tier_list.py:164)
  board (q-s)     — 05's half-size board and pill on the left (07vowel_cost.py:953-958)
  table (q-u)     — 03's hand-laid rows on bpkfigures.table `row_stripes`
                    (03first_guess.py:810-851), rows in by `play_items`; each cutoff a
                    bpkfigures.style `CrispCounter`, counted with no flash as 07x

FLAGGED (choices the script and the user did not settle):
  - the bubble's answer on two lines: THE ANSWER TO / THIS PUZZLE
  - d's spin starts from rest with the $650 (space 6) at the top
  - e's wheel at full height, ring radius FULL_R
  - g's space flies out along its own radius
  - j-o's pink amounts (illustrative); the column's top stays where the green bar sits,
    so it shortens and lengthens from the bottom; $4,050 to its right in p
  - no table header (column 2 names none); the cutoffs right-aligned
  - no sound for the emphasis changes or the board's letter switches

Render:  render 08b --fast
"""
from pathlib import Path
import importlib.util
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from bpkfigures.bar_graph import (grow_bars, get_stacked_column, column_cover,
                                  stacked_column_to, stacked_column_spans)
from bpkfigures.style import CrispCounter
from bpkfigures.table import row_stripes
from assets.board import Board
from assets.scoreboard import (ScoreboardView, CategoryPill, guess_bubble, bubble_out,
                               place_wheel, to_wheel_view, _fades, SEATS, WHEEL_DIM,
                               POINTER_DIM)
from assets.tiles import fits
from assets.wheel import Wheel, Pointers, LAT_POS, MDW_POS, TD_POS, WILD_POS, PRIZE_POS
from assets.finish_game_data import load

# scene 05's module, for its half-size board's layout (loaded by path, as 07 loads it)
_spec = importlib.util.spec_from_file_location(
    "tier_list_05", Path(__file__).resolve().parent / "05tier_list.py")
P05 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P05)

DATA = load()
SIMPLE, SIMPLE_MDW, WIN = DATA["simple"], DATA["simple_mdw_taken"], DATA["win"]

PHRASE = "THE ANSWER TO THIS PUZZLE"     # the script's
CATEGORY = "CLUE"
BUBBLE = "THE ANSWER TO\nTHIS PUZZLE"
HIDDEN_A = "WPZ"                         # a: everything filled in but these
# q, r, s: the letter left hidden, with 1, 2 and 3 copies
TABLE_HIDDEN = {1: "P", 2: "Z", 3: "T"}
for _k, _l in TABLE_HIDDEN.items():
    assert PHRASE.count(_l) == _k, (_l, _k)
SEAT = "yellow"                          # the script: yellow spins

OFF = 9.5                                # 05's: a shift that takes a thing off the frame
TITLE_Y, TITLE_SIZE = 3.5, 44            # 03j's title

# c-d: the wheel
SPIN_FROM = 6                            # at the top before d's spin: the orange $650
SPIN_PEAK = 2.0                          # 02's
LAND = 1 / 3                             # the first third of LOSE A TURN the pointer meets
CREEP = 3.0                              # Wheel.spin's ease: longer creeping than its 1.7
FULL_R = 4.15                            # e: the ring's outer radius, full height
FLY = 12.0                               # g: how far the MDW space flies

# j-p: the money bars; one dollar scale, the widths p_lose and 1 - p_lose of BAR_W
BAR_X0 = -2.5                           # the pink column's left edge
BAR_W = 8.0
Y_T = 1.4                                # the pink column's top, the green bar's bottom
UNIT = 0.00078                           # height per dollar
BAR_COLOR = LIGHT_BLUE                   # charts are light blue (the video's rule)
PINK = ManimColor(WHEEL_PINK)            # Didn't Win's pink (07u)
GREEN = LIGHT_GREEN                      # the script: light green
CURRENT0, OPPONENT0 = 2000, 1500         # j-m's amounts, illustrative
SHARE = CURRENT0 / (CURRENT0 + OPPONENT0)   # the current money's share of the column
LITTLE, LOTS = 1600, 7000                # n's and o's totals, illustrative
DIM = 0.2                                # an un-emphasised part (05's)
MONEY_LABEL_SIZE = 28                    # 07's
LABEL_GAP = 0.3
M_TITLE = "Money Changes"                # the script's

# q-u: the table
T_TITLE = "Score Cutoff by Consonant Copies"   # the script's
SUFFIXES = (" (Win % Model)", " (No Million)")
TABLE_SIZE = 40
COPY_X, CUT_RIGHT = 2.7, 6.4             # the copies' centre, the cutoffs' right edge
ROW_Y0, ROW_PITCH = 1.2, 0.9
STRIPE_L, STRIPE_R = 1.9, 7.0

# a counter's format: a str method, which pickles into a snapshot (07's)
_dollars = "${:,.0f}".format


def _label(text, color=WHITE, weight=NORMAL):
    return crisp_text(text, font_size=MONEY_LABEL_SIZE, color=color, weight=weight)


def _is_black(m):
    return ManimColor(m.get_fill_color()).to_hex() == ManimColor(BLACK).to_hex()


class FinishGame(WheelOfFortuneScene):
    """BEAT MAP
    puzzle     — on from the first frame: the board, all but W P Z, the boxes, yellow's turn
    bubble     — yellow's bubble with the answer
    wheel      — the view shrinks up as the wheel rises, not turning; the bubble fades
    spin       — yellow's spin creeps into LOSE A TURN
    full_wheel — view and pointers off the top; the wheel centred, full height
    bad        — the Bankrupt and Lose a Turn spaces emphasised
    mdw_off    — the MDW space off, the pink $500 under it; everything back
    safe_half  — the 13 spaces with no bad space emphasised
    special    — Top Dollar, the Wild Card and the PRIZE emphasised
    money      — off the top; Money Changes and the Current Round Money bar up
    lose       — pink down over the bar; 15%
    opponent   — the pink extends down: Opponent's Round Money
    consonant  — the green bar up: 85%, $730, Consonant Earnings
    little     — the pink shorter; the green emphasised
    lots       — the pink longer and emphasised
    balance    — the pink to $4,050, the areas equal; everything back
    table      — off the top; the board (all but P), the title and row 1
    two        — row 2; the board all but the Zs
    three      — row 3; the board all but the Ts
    win_model  — (Win % Model); the cutoffs count to its values
    no_million — (No Million); the cutoffs count to the MDW-taken values
    """

    def setup_scene(self):
        # on screen from the first frame: the scene follows a talking head
        self.view = ScoreboardView(PHRASE, CATEGORY)
        self.view.board.show_letters("".join(sorted(set(PHRASE.replace(" ", ""))
                                                    - set(HIDDEN_A))))
        for s in SEATS:                         # yellow's turn
            if s != SEAT:
                self.view.boxes.box(s).set_opacity(WHEEL_DIM)
        self.add(self.view)
        self.under = None                       # the $500 under the MDW, from g on

    # a : the board as it stands; nothing moves (the scene starts on it)
    @subscene
    def puzzle(self):
        pass

    # b : yellow's bubble with the answer
    @subscene
    def bubble(self):
        self.bubble = guess_bubble(self.view, BUBBLE)
        self.play_bubble(self.bubble, run_time=0.3)

    # c : the view shrinks up as the wheel rises, not turning; the bubble fades
    def _setup_wheel(self):
        self.wheel = Wheel(prize=True)
        self.pointers = Pointers(self.wheel)
        self.wheel.show_at_top(SPIN_FROM)
        self.rise = place_wheel(self.wheel, self.pointers)
        for s in SEATS:
            if s != SEAT:
                self.pointers.of(s).set_opacity(POINTER_DIM)

    @subscene
    def wheel(self):
        self._setup_wheel()
        self.add(self.wheel, self.pointers)
        rising = VGroup(self.wheel, self.pointers)
        self.whoosh_sfx(1.2)
        self.play(to_wheel_view(self.view), rising.animate.shift(self.rise),
                  bubble_out(self.bubble, 0, 0.5, 1.2), run_time=1.2)
        self.remove(rising)                      # the play's group out, the two on their own
        self.add(self.wheel, self.pointers)
        self.bubble = None

    # d : yellow's money spin creeps over the peg into LOSE A TURN's first third
    @subscene
    def spin(self):
        self.sfx(LOSE_A_TURN[0], at=4.5, gain=LOSE_A_TURN[1])
        self.play_spin(self.view, self.wheel, self.pointers, self.rise, LAT_POS, SEAT,
                       spin_time=4.5, settle=0.8, peak=SPIN_PEAK, in_place=True, turns=1,
                       land=LAND, ease=CREEP)

    # e : the view and the pointers off the top; the wheel to the centre, full height
    @subscene
    def full_wheel(self):
        w = self.wheel
        w.generate_target()
        w.target.undim()
        c = w.ring.get_center()
        w.target.scale(FULL_R / (w.ring.width / 2), about_point=c, scale_stroke=True)
        w.target.shift(ORIGIN - c)
        fits(w.target, "e's wheel")
        self.whoosh_sfx(1.5)
        leaving = VGroup(self.view, self.pointers)
        self.play(leaving.animate.shift(UP * OFF), MoveToTarget(w), run_time=1.5)
        self.remove(leaving, self.view, self.pointers)
        self.view = self.pointers = self.rise = None

    # ── the wheel's emphasis (f-i) ──────────────────────────────────────────────────

    def _pieces(self):
        """(space, third, mob) for every piece of the wheel: a whole space's fills and
        label; the MDW/BANKRUPT space third by third (0-2) until g, the $500 under it
        after."""
        w = self.wheel
        out = []
        for i in range(len(w.layout)):
            if i == MDW_POS and self.under is not None:
                out.append((i, None, self.under))
            elif i == MDW_POS:
                out += [(i, j, VGroup(f, l)) for j, (f, l) in
                        enumerate(zip(w._space_fills[i], w.labels[i]))]
            else:
                out.append((i, None, w.space(i)))
        return out

    def _emph(self, keep, *also, run_time):
        """Every piece `keep(space, third)` names at full, the rest, ring and pegs to
        WHEEL_DIM (the user: the wheel's own dim); everything at full if all are kept."""
        pieces = self._pieces()
        targets = [(m, 1.0 if keep(i, j) else WHEEL_DIM) for i, j, m in pieces]
        ring = 1.0 if all(keep(i, j) for i, j, _ in pieces) else WHEEL_DIM
        targets += [(self.wheel.ring, ring), (self.wheel.pegs, ring)]
        self.play(_fades(targets, self.wheel), *also, run_time=run_time)

    # f : the Bankrupt and Lose a Turn spaces
    @subscene
    def bad(self):
        w = self.wheel
        bad = lambda i, j: (w.layout[i] in ("BANKRUPT", "LOSE A TURN")
                            or (i == MDW_POS and j in (0, 2)))
        self._emph(bad, run_time=0.8)

    # g : the MDW/BANKRUPT space flies off, the pink $500 under it; everything back
    def _setup_mdw_off(self):
        w = self.wheel
        # the space with the MDW taken, from a wheel at the same pose, slipped in under
        # the MDW space's fills
        bare = Wheel(mdw=False, prize=True)
        c, k, turn = w.pose()
        c0 = bare.ring.get_center()
        bare.rotate(turn, about_point=c0).scale(k, about_point=c0, scale_stroke=True)
        bare.shift(c - c0)
        thirds = w._space_fills[MDW_POS]
        backs = [w.fills[w.fills.submobjects.index(f) - 1] for f in thirds if _is_black(f)]
        first = min(w.fills.submobjects.index(m) for m in backs + thirds)
        under = bare.space(MDW_POS)
        for m in reversed(list(under)):
            w.fills.submobjects.insert(first, m)
        self.under = under
        self.spaces_now = bare.layout            # the wheel's spaces from now on
        self.flying = [*backs, *thirds, w.labels[MDW_POS]]
        out = thirds[1].get_center() - c
        self.fly_by = out / np.linalg.norm(out) * FLY

    @subscene
    def mdw_off(self):
        old = self._pieces()                     # the thirds, before the swap below
        self._setup_mdw_off()
        done = [0.0]

        def fly(_, a):
            for m in self.flying:
                m.shift(self.fly_by * (a - done[0]))
            done[0] = a
        targets = [(m, 1.0) for _, _, m in old] + [(self.wheel.ring, 1.0),
                                                   (self.wheel.pegs, 1.0)]
        self.quick_whoosh_sfx(1.0)
        self.play(UpdateFromAlphaFunc(self.wheel, fly, rate_func=rush_into),
                  _fades(targets, self.wheel), run_time=1.0)
        for m in self.flying:                    # off the frame: gone for good
            m.set_opacity(0)
        self.flying = None

    # h : the 13 spaces with no Bankrupt or Lose a Turn
    @subscene
    def safe_half(self):
        n = len(self.spaces_now)
        bad = [i for i, s in enumerate(self.spaces_now) if s in ("BANKRUPT", "LOSE A TURN")]
        # the run of spaces between two bad ones that is longest, round the wheel
        runs = [[(a + d) % n for d in range(1, (b - a) % n)]
                for a, b in zip(bad, bad[1:] + bad[:1])]
        safe = set(max(runs, key=len))
        assert len(safe) == 13, len(safe)
        self._emph(lambda i, j: i in safe, run_time=0.8)

    # i : Top Dollar, the Wild Card and the PRIZE (the user, 2026-11-09)
    @subscene
    def special(self):
        assert self.spaces_now[PRIZE_POS] == "PRIZE"
        assert self.spaces_now[WILD_POS] == "WILD CARD"
        keep = {TD_POS, WILD_POS, PRIZE_POS}
        self._emph(lambda i, j: i in keep, run_time=0.8)

    # ── the money bars (j-p) ────────────────────────────────────────────────────────

    def _parts(self, total):
        """The pink column's parts for `total` dollars, bottom to top: [opponent's,
        current], SHARE of it current."""
        return [total * (1 - SHARE), total * SHARE]

    def _label_moves(self, parts, now=False):
        """The pink column's labels to where `parts` puts their parts (the column hanging
        from Y_T): animations, or at once with `now`."""
        (o_lo, o_hi), (c_lo, c_hi) = stacked_column_spans(self.col, parts, anchor=UP)
        spots = [(self.cur_label, [BAR_X0, (c_lo + c_hi) / 2, 0], LEFT),
                 (self.opp_label, [BAR_X0, (o_lo + o_hi) / 2, 0], LEFT),
                 (self.total_label, [BAR_X0 + self.pink_w, (o_lo + c_hi) / 2, 0], RIGHT)]
        if now:
            for m, p, d in spots:
                m.next_to(p, d, buff=LABEL_GAP)
            return []
        return [m.animate.next_to(p, d, buff=LABEL_GAP) for m, p, d in spots]

    def _column_to(self, total):
        """The pink column to `total` dollars, its top fixed, its labels riding it."""
        parts = self._parts(total)
        return [*stacked_column_to(self.col, parts, anchor=UP), *self._label_moves(parts)]

    def _pinks(self):
        return [*self.col.segments, self.cur_label, self.opp_label, self.pct_lose]

    def _greens(self):
        return [self.green, self.pct_win, self.value, self.earnings]

    # j : off the top; Money Changes and the Current Round Money bar up from the bottom
    def _setup_money(self):
        p_lose = SIMPLE["lose_thirds"] / SIMPLE["total_thirds"]
        self.pink_w = BAR_W * p_lose
        self.pink_x = BAR_X0 + self.pink_w / 2
        green_w = BAR_W - self.pink_w
        # the pink column: the opponent's part (none yet) under the current money, which
        # is light blue until k covers it
        self.col = get_stacked_column([0, CURRENT0], [PINK, BAR_COLOR], width=self.pink_w,
                                      unit=UNIT).shift([self.pink_x, Y_T - CURRENT0 * UNIT, 0])
        self.cur_label = _label("Current Round Money")
        self.opp_label = _label("Opponent's Round Money")
        self.total_label = _label(_dollars(SIMPLE["cutoffs"][1]))
        self.pct_lose = _label(f"{round(100 * p_lose)}%").next_to(
            [self.pink_x, Y_T, 0], UP, buff=0.15)
        self.green_col = get_stacked_column([SIMPLE["avg_value"]], [GREEN], width=green_w,
                                            unit=UNIT).shift([BAR_X0 + self.pink_w + green_w / 2,
                                                              Y_T, 0])
        self.green = self.green_col.segments[0]
        self.pct_win = _label(f"{round(100 * (1 - p_lose))}%").next_to(self.green, UP,
                                                                       buff=0.15)
        self.value = _label(_dollars(SIMPLE["avg_value"])).next_to(self.green, RIGHT,
                                                                   buff=0.2)
        self.earnings = _label("Consonant Earnings", color=BG_COLOR,
                               weight=BOLD).move_to(self.green)
        assert self.earnings.height < self.green.height and self.earnings.width < green_w
        self.m_title = crisp_text(M_TITLE, font_size=TITLE_SIZE, color=WHITE,
                                  weight=BOLD).move_to([0, TITLE_Y, 0])
        # the frame check at o's longest column, every label in
        self._label_moves(self._parts(LOTS), now=True)
        (lo, _), _ = stacked_column_spans(self.col, self._parts(LOTS), anchor=UP)
        assert lo > -config.frame_y_radius + 0.2, "o's column runs off the bottom"
        fits(VGroup(self.col, self.green_col, self.cur_label, self.opp_label,
                    self.total_label, self.pct_lose, self.pct_win, self.value,
                    self.m_title), "j-p's bars")
        assert self.pct_win.get_top()[1] < self.m_title.get_bottom()[1], "85% meets the title"
        self._label_moves([0, CURRENT0], now=True)
        # every part in one group, the ones not in yet at opacity 0 (each comes in as a
        # part of it, so nothing is drawn twice)
        self.chart = VGroup(self.col, self.green_col, self.cur_label, self.opp_label,
                            self.total_label, self.pct_lose, self.pct_win, self.value,
                            self.earnings)
        for m in [self.opp_label, self.total_label, self.pct_lose, *self._greens()]:
            m.set_opacity(0)
        self.money_new = VGroup(self.m_title, self.chart).shift(DOWN * OFF)

    @subscene
    def money(self):
        self._setup_money()
        leaving = Group(*self.mobjects)
        self.whoosh_sfx(1.5)
        self.play(leaving.animate.shift(UP * OFF), self.money_new.animate.shift(UP * OFF),
                  run_time=1.5)
        self.remove(leaving, *leaving.submobjects)
        self.remove(self.money_new)              # its parts on their own from here
        self.add(self.m_title, self.chart)
        self.wheel = self.under = self.spaces_now = self.money_new = None

    # k : the bar covered in pink from the top; 15% above it
    @subscene
    def lose(self):
        cover = column_cover(self.col, PINK)
        self.chart.add(cover)
        name, gain, _ = BAR_DOWN
        self.sfx(name, gain=gain)
        grow_bars(self, [cover], 0.8, edge=UP,
                  extra=[_fades([(self.pct_lose, 1.0)], self.chart)])
        # the bar is pink now: the cover's work is done
        self.col.segments[1].set_fill(PINK)
        self.chart.remove(cover)

    # l : the pink extends down: Opponent's Round Money
    @subscene
    def opponent(self):
        parts = [OPPONENT0, CURRENT0]
        self._label_moves(parts, now=True)
        name, gain, _ = BAR_DOWN2
        self.sfx(name, gain=gain)
        self.play(*stacked_column_to(self.col, parts, anchor=UP),
                  _fades([(self.opp_label, 1.0)], self.chart,
                         rate_func=squish_rate_func(smooth, 0.3, 1)), run_time=0.8)

    # m : the green bar up from the pink's top right: 85%, $730, Consonant Earnings
    @subscene
    def consonant(self):
        self.green.set_opacity(1)
        self.bars_up_sfx()
        grow_bars(self, [self.green], 0.8, extra=[
            _fades([(m, 1.0) for m in self._greens()[1:]], self.chart,
                   rate_func=squish_rate_func(smooth, 0.4, 1))])

    # n : the pink column shorter; the green emphasised
    @subscene
    def little(self):
        name, gain, _ = BAR_DOWN
        self.sfx(name, gain=gain)
        self.play(*self._column_to(LITTLE),
                  _fades([(m, DIM) for m in self._pinks()], self.chart), run_time=1.0)

    # o : the pink column longer and emphasised; the green dimmed
    @subscene
    def lots(self):
        self.bars_up_sfx()
        self.play(*self._column_to(LOTS),
                  _fades([(m, 1.0) for m in self._pinks()]
                         + [(m, DIM) for m in self._greens()], self.chart), run_time=1.2)

    # p : the pink column to the cutoff, the two areas equal; everything back; $4,050
    @subscene
    def balance(self):
        total = SIMPLE["cutoffs"][1]
        # equal areas, by the model: p_lose x cutoff = (1 - p_lose) x the average value
        p = SIMPLE["lose_thirds"] / SIMPLE["total_thirds"]
        assert abs(p * total - (1 - p) * SIMPLE["avg_value"]) < 1e-6
        name, gain, _ = BAR_DOWN
        self.sfx(name, gain=gain)
        self.play(*self._column_to(total),
                  _fades([(m, 1.0) for m in self._greens()], self.chart), run_time=1.2)
        self.play(_fades([(self.total_label, 1.0)], self.chart), run_time=0.5)

    # ── the table (q-u) ─────────────────────────────────────────────────────────────

    def _row_y(self, k):
        return ROW_Y0 - (k - 1) * ROW_PITCH

    def _board_shows(self, hidden):
        """The animation of the table board showing every letter but `hidden`, each
        glyph fading from where it is."""
        b = self.board
        glyphs = [(g, 0.0 if ch == hidden else 1.0)
                  for (r, c, ch) in b.puzzle if ch.isalpha() for g in [b.letters[r, c]]]
        return _fades(glyphs, b)

    def _setup_table(self):
        self.board = Board()
        self.board.show_puzzle(PHRASE)
        self.board.show_letters("".join(sorted(set(PHRASE.replace(" ", ""))
                                               - {TABLE_HIDDEN[1]})))
        self.board.scale(P05.HALF, scale_stroke=True)
        pill = CategoryPill(CATEGORY).scale(P05.HALF, scale_stroke=True)
        pill.next_to(self.board, DOWN, buff=P05.PILL_BUFF * P05.HALF)
        self.left = VGroup(self.board, pill).move_to(P05.LEFT_BOARD)
        self.t_title = crisp_text(T_TITLE, font_size=TITLE_SIZE, color=WHITE,
                                  weight=BOLD).move_to([0, TITLE_Y, 0])
        self.copies, self.cutoffs = {}, {}
        for k in TABLE_HIDDEN:
            y = self._row_y(k)
            self.copies[k] = crisp_text(str(k), font_size=TABLE_SIZE,
                                        color=WHITE).move_to([COPY_X, y, 0])
            self.cutoffs[k] = CrispCounter("", ValueTracker(SIMPLE["cutoffs"][k]),
                                           left=CUT_RIGHT, y=y, font_size=TABLE_SIZE,
                                           color=WHITE, fmt=_dollars, align=RIGHT)
        stripes = row_stripes([self._row_y(k) for k in TABLE_HIDDEN], STRIPE_L, STRIPE_R,
                              ROW_PITCH).set_z_index(-1)
        self.stripe_of = dict(zip(list(TABLE_HIDDEN)[1::2], stripes))
        fits(VGroup(self.left, self.t_title, *self.copies.values(),
                    *[c.mob for c in self.cutoffs.values()], stripes), "q-s's table")
        assert self.left.get_right()[0] < STRIPE_L, "the board meets the table"
        self.table_new = VGroup(self.left, self.t_title, self._row(1)).shift(DOWN * OFF)

    def _row(self, k):
        return VGroup(self.copies[k], self.cutoffs[k].mob,
                      *([self.stripe_of[k]] if k in self.stripe_of else []))

    # q : off the top; the board (all but P), the title and row 1 up from the bottom
    @subscene
    def table(self):
        self._setup_table()
        leaving = Group(*self.mobjects)
        self.whoosh_sfx(1.5)
        self.play(leaving.animate.shift(UP * OFF), self.table_new.animate.shift(UP * OFF),
                  run_time=1.5)
        self.remove(leaving, *leaving.submobjects)
        self.remove(self.table_new)              # its parts on their own from here
        self.add(self.left, self.t_title, self._row(1))
        self.t_suffix = None
        self.m_title = self.chart = self.table_new = None
        self.col = self.green_col = self.green = None
        self.cur_label = self.opp_label = self.total_label = None
        self.pct_lose = self.pct_win = self.value = self.earnings = None

    # r : row 2; the board all but the Zs
    @subscene
    def two(self):
        self.play_items([self._row(2)], self._board_shows(TABLE_HIDDEN[2]), run_time=0.6)

    # s : row 3; the board all but the Ts
    @subscene
    def three(self):
        self.play_items([self._row(3)], self._board_shows(TABLE_HIDDEN[3]), run_time=0.6)

    # ── the title's suffix and the counts (t, u) ────────────────────────────────────

    def _count_to(self, values, suffix, run_time):
        """The title to T_TITLE + `suffix`, centred: its own letters (`t_title`) move along
        to make room as the old suffix fades and the new one comes in; the cutoffs count
        to `values` together."""
        full = crisp_text(T_TITLE + suffix, font_size=TITLE_SIZE, color=WHITE,
                          weight=BOLD).move_to([0, TITLE_Y, 0])
        fits(full, "the title")
        n = len(self.t_title)
        anims = [Transform(self.t_title, full[:n]), FadeIn(full[n:])]
        if self.t_suffix is not None:
            anims.append(FadeOut(self.t_suffix))
        counts = [self.cutoffs[k].count_anim(values[k], flash="none")
                  for k in TABLE_HIDDEN]
        self.play(*anims, *counts, run_time=run_time)
        for c in self.cutoffs.values():
            c.end_count()
        self.t_suffix = full[n:]

    # t : (Win % Model); the cutoffs count to the win-% model's
    @subscene
    def win_model(self):
        self._count_to({k: WIN[k]["cutoff"] for k in TABLE_HIDDEN}, SUFFIXES[0], 1.2)

    # u : (No Million); the cutoffs count to the simple model's with the MDW taken
    @subscene
    def no_million(self):
        self._count_to(SIMPLE_MDW["cutoffs"], SUFFIXES[1], 1.2)
