"""Scene 11: what things in a game do to your chance of winning it. A table of Event and
Win %, filled a row at a time; between, the $1,000 toss-up given to each player in turn in
two real games; then the Adjusted Win % column, and the rest of the table.

  a table       — the header, Event / Win %: on screen from the first frame (the scene
                  follows talking head THG), so a has no animation of its own
  b default     — Default, 33.3%
  c tossup_1k   — $1000 Toss-Up
  d tossup_2k   — $2000 Toss-Up
  e strips      — red, yellow and blue strips up from the bottom: game 1's money by TU1,
                  TU2, R1, R2, R3, Triple Toss-Up, R4 and its Total, the labels over them
  f reassign    — a green check by the winner; the $1K to yellow, the totals counting, a
                  check by the winner (beside the first: red still wins); the same to blue
  g reassign_2  — game 2's money in place of game 1's; the same three steps, where the $1K
                  changes the winner
  h strips_off  — the strips off the bottom
  i adjusted    — the table left as Adjusted Win % comes in, its Default, 1K and 2K values;
                  Win % faded
  j round_1     — Round 1 Win
  k round_2     — Round 2 Win
  l pw_pickup   — Prize Wedge Pickup
  m pw_win      — Prize Wedge Win
  n ttu         — a row left empty but for its stripe, then Triple Toss-Up
  o ttu_sweep   — TTU Sweep
  p round_4     — Round 4 Win
  q final_spin  — Round 4 Win (Final Spin)
  r round_3     — Round 3 Win, in the empty row, its name in its Adjusted Win %'s colour

Follows talking head THG; scene 12 is voiceover only and THH follows it, so 11 starts with
the header up and ends with the whole table up.

NUMBERS: all from assets/win_prob_cache.json (assets/win_prob_data.py):
  the table  — math/win_events.py, prize_round.ipynb's table (S39 on, USABLE, the theme
               filter, 804 games): Win % = "% who did it won the game", Adjusted = "% win if
               given to each player"; Triple Toss-Up is the pooled row "Won a Triple Toss-Up
               puzzle" (the user, 2026-11-09); Round 3 Win the Prize Puzzle round; Round 4 Win
               (Final Spin) the Speed-Up. Default's 33.3% is the script's.
  game 1     — ep174574 (2026-10-09), the most recent sample game with a $1K toss-up
  game 2     — ep170267 (2026-03-12), the most recent where the $1K, given to each player,
               makes the most players the winner (2; no game makes all three)
  seats      — the colour each recap prints the name in. The R4 column is the Speed-Up, as
               the final spin came during Round 4 in both games; the columns add up to each
               Total (asserted in the data module).

REUSE MAP
  table cells (a-r) — 10's columns (10mystery.py:575-597): every cell crisp_text white,
                    centred on its column, the header bold (10's HEAD_SIZE to TABLE_SIZE,
                    scaled to fit 12 rows), on bpkfigures.table `row_stripes` (z -1)
  % colours (b-r)  — 10's: each % by its value, red to green (wordle's
                    win_color, assets/pct_color.py), the table's smallest % red and its
                    largest green (the user); Round 3 Win's name in its Adjusted Win %'s
                    (r, the user)
  rows in (b-d, j-r) — config `play_items` with its tut (08finish_game.py:757-768,
                    03first_guess.py:845-851), each row with its stripe as 08's `_row`
  table left (i)  — 10's `historical` (10mystery.py:631-649): the columns shift, the
                    stripes Transform to the wider ones, the new column fading in over the
                    move's last 70%, move_sfx; then Win % to WHEEL_DIM with scoreboard
                    `_fades` (08's "faded", 08finish_game.py:648)
  faded cells (j-r) — Win % cells come in already at WHEEL_DIM (the user)
  strips (e-g)    — across the whole frame (the user); scoreboard ScoreBox's look
                    (scoreboard.py:68-81): RoundedRectangle in
                    SEAT_COLORS, BOX_STROKE, BOX_CORNER; amounts bold BG_COLOR (07u/08's on-
                    bar labels), without the $ but on
                    the Total (the user); totals a CrispCounter with scoreboard `money`, no flash
  strips up / off (e, h) — a shift by OFF (08finish_game.py:599-601), with
                    quick_whoosh_sfx both ways (the user)
  labels (e)      — crisp_text white at 08's MONEY_LABEL_SIZE; Triple Toss-Up on two lines,
                    one crisp_text a line (08's `_lines`)
  check (f, g)    — NO precedent: a two-stroke check in ACCENT_GREEN (the user), FadeIn with
                    the speech bubbles' PING (the user)
  the $1K's flight (f, g) — NO precedent (the user: cell to cell): `.animate.move_to`,
                    move_sfx, both totals counting with it
  game swap (g)   — NO precedent (the user: the strips stay): game 1's amounts, totals and
                    checks fade out as game 2's fade in

FLAGGED (choices the script and the user did not settle):
  - the $1K visits the players in seat order after its holder (game 1 red, yellow, blue;
    game 2 blue, red, yellow)
  - no player names on the strips (column 2 names none)

Render:  render 11e --very-fast
"""
from pathlib import Path
import sys
from types import SimpleNamespace

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from bpkfigures.style import CrispCounter
from bpkfigures.table import row_stripes
from assets.scoreboard import (SEATS, SEAT_COLORS, BOX_STROKE, BOX_CORNER, WHEEL_DIM,
                               money, _fades)
from assets.tiles import fits
from assets.pct_color import win_color
from assets.win_prob_data import load

DATA = load()
TABLE = DATA["table"]
GAMES = DATA["examples"]

OFF = 9.5                                # 05's: a shift that takes a thing off the frame

# the table
HEADERS = ("Event", "Win %")             # the script's
ADJUSTED = "Adjusted Win %"              # i: the script's
TABLE_SIZE = 34                          # 10's 40, smaller to fit 12 rows
HEAD_SIZE = 28                           # 10's 32 to 40, scaled the same
HEAD_Y = 3.75
ROW_Y0, ROW_PITCH = 3.1, 0.6
COL_X = (-2.4, 2.6)                      # Event, Win %: the columns' centres before i
I_SHIFT = -2.0                           # i: the table's move left
COL3_X = 4.6                             # i: Adjusted Win %'s centre, after the move
STRIPE_PAD = 0.5                         # 10's: the stripes past the outer columns' text
GAP_ROW = 7                              # m leaves it empty, q fills it (Round 3 Win)
DIM = WHEEL_DIM

# e-h: the strips
COLUMNS = ["TU1", "TU2", "R1", "R2", "R3", "TTU", "R4", "Total"]
LABELS = {"TTU": ("Triple", "Toss-Up")}  # the script's: on two lines
STRIP_L, STRIP_R = -7.6, 5.7                # the columns' span; the strips run off both edges
STRIP_W = 17                                # e: all the way across the frame (the user)
STRIP_H = 0.8
STRIP_Y = {"red": -0.6, "yellow": -1.65, "blue": -2.7}
AMOUNT_SIZE = 26
MONEY_LABEL_SIZE = 28                    # 07's, 08's
LABEL_Y = 0.2                            # a one-line label's centre
LINE_PITCH = 0.36                        # a two-line label's baselines apart
CHECK_X0, CHECK_STEP = 6.15, 0.55         # the first check's centre, and the next's step
CHECK_SIZE = 0.42

_pct = lambda v: f"{v:.1f}%"
# a % coloured as 10's tables are (wordle's win_color), the table's smallest % red and its
# largest green (the user, 2026-11-10), over both columns so a value has one colour
_ALL = [r[c] for r in TABLE for c in ("win", "adjusted")]
PCT_LO, PCT_HI = min(_ALL), max(_ALL)
_color = lambda v: win_color((v - PCT_LO) / (PCT_HI - PCT_LO))


def _col_x(c):
    w = (STRIP_R - STRIP_L) / len(COLUMNS)
    return STRIP_L + (COLUMNS.index(c) + 0.5) * w


def _check():
    """A green check: two strokes, CHECK_SIZE wide."""
    m = VMobject(stroke_color=ACCENT_GREEN, stroke_width=9)
    m.set_points_as_corners([[-0.5, 0.0, 0], [-0.15, -0.38, 0], [0.5, 0.42, 0]])
    m.set_cap_style(CapStyleType.ROUND)
    m.set_joint_type(LineJointType.ROUND)
    return m.scale_to_fit_width(CHECK_SIZE)


class WinProb(WheelOfFortuneScene):
    """Beat map:
      table        — a: the header (on screen from the first frame)
      default      — b: Default
      tossup_1k    — c: $1000 Toss-Up
      tossup_2k    — d: $2000 Toss-Up
      strips       — e: game 1's strips up from the bottom
      reassign     — f: the $1K to each player, checks by the winners
      reassign_2   — g: game 2, the same
      strips_off   — h: the strips off the bottom
      adjusted     — i: the table left, Adjusted Win %; Win % faded
      round_1      — j: Round 1 Win
      round_2      — k: Round 2 Win
      pw_pickup    — l: Prize Wedge Pickup
      pw_win       — m: Prize Wedge Win
      ttu          — n: a gap row, Triple Toss-Up
      ttu_sweep    — o: TTU Sweep
      round_4      — p: Round 4 Win
      final_spin   — q: Round 4 Win (Final Spin)
      round_3      — r: Round 3 Win, in the gap row
    """

    # ── the table ───────────────────────────────────────────────────────────────

    def _row_y(self, k):
        return ROW_Y0 - k * ROW_PITCH

    def _cell(self, text, x, k, color=WHITE):
        return crisp_text(text, font_size=TABLE_SIZE, color=color).move_to([x, self._row_y(k), 0])

    def _head(self, text, x):
        return crisp_text(text, font_size=HEAD_SIZE, color=WHITE,
                          weight=BOLD).move_to([x, HEAD_Y, 0])

    def _stripe_span(self, cols_x, widest):
        """The stripes' left and right, past the outer columns' widest text."""
        return (cols_x[0] - widest[0] / 2 - STRIPE_PAD, cols_x[-1] + widest[-1] / 2 + STRIPE_PAD)

    def setup_scene(self):
        # on screen from the first frame: the scene follows a talking head
        n = len(TABLE)
        self.heads = [self._head(h, x) for h, x in zip(HEADERS, COL_X)]
        # every cell built now at its place before i; the later columns join in i
        # r: Round 3 Win's name in its Adjusted Win %'s colour (the user)
        self.events = [self._cell(r["row"], COL_X[0], k,
                                  _color(r["adjusted"]) if k == GAP_ROW else WHITE)
                       for k, r in enumerate(TABLE)]
        self.wins = [self._cell(_pct(r["win"]), COL_X[1], k, _color(r["win"]))
                     for k, r in enumerate(TABLE)]
        w_event = max(m.width for m in self.events)
        w_pct = max(m.width for m in self.wins)
        before = self._stripe_span(COL_X, (w_event, w_pct))
        after_x = (COL_X[0] + I_SHIFT, COL3_X)
        w_adj = crisp_text(ADJUSTED, font_size=HEAD_SIZE, weight=BOLD).width
        after = self._stripe_span(after_x, (w_event, max(w_adj, w_pct)))
        ys = [self._row_y(k) for k in range(n)]
        odd = list(range(1, n, 2))
        self.stripe_before = dict(zip(odd, row_stripes(ys, *before, ROW_PITCH).set_z_index(-1)))
        self.stripe_after = dict(zip(odd, row_stripes(ys, *after, ROW_PITCH).set_z_index(-1)))
        self.adj_cells = {k: self._cell(_pct(r["adjusted"]), COL3_X, k, _color(r["adjusted"]))
                         for k, r in enumerate(TABLE)}
        self.adj_head = self._head(ADJUSTED, COL3_X)
        fits(VGroup(*self.heads, *self.events, *self.wins, *self.stripe_before.values()),
             "the table before i")
        whole = VGroup(*[m.copy().shift(RIGHT * I_SHIFT) for m in
                         (*self.heads, *self.events, *self.wins)],
                       self.adj_head, *self.adj_cells.values(), *self.stripe_after.values())
        fits(whole, "the table after i")
        self.adj_on = False                     # i on: the Adjusted column is up
        self.stripes_on = set()                 # rows whose stripe is up (m brings GAP_ROW's)
        self.add(*self.heads)

    def _stripe(self, k):
        """Row k's stripe, if it has one and it is not up yet."""
        stripes = self.stripe_after if self.adj_on else self.stripe_before
        if k in stripes and k not in self.stripes_on:
            self.stripes_on.add(k)
            return [stripes[k]]
        return []

    def _row(self, k, *also):
        """Row k as it comes in: its cells and its stripe (08's `_row`); `also`: other
        rows' stripes coming in with it."""
        parts = [self.events[k], self.wins[k]]
        if k in self.adj_cells and self.adj_on:
            parts.append(self.adj_cells[k])
        parts += self._stripe(k)
        for j in also:
            parts += self._stripe(j)
        return VGroup(*parts)

    def _rows_in(self, ks, run_time, also=()):
        self.play_items([self._row(k, *(also if i == 0 else ())) for i, k in enumerate(ks)],
                        run_time=run_time, lag_ratio=0.45 if len(ks) > 1 else 0.12)

    # a : the header, on screen from the first frame; nothing moves
    @subscene
    def table(self):
        pass

    # b : Default
    @subscene
    def default(self):
        self._rows_in([0], 0.5)

    # c : $1000 Toss-Up
    @subscene
    def tossup_1k(self):
        self._rows_in([1], 0.5)

    # d : $2000 Toss-Up
    @subscene
    def tossup_2k(self):
        self._rows_in([2], 0.5)

    # ── the strips (e-h) ──────────────────────────────────────────────────────────

    def _label(self, c):
        x = _col_x(c)
        lines = LABELS.get(c, (c,))
        cap = crisp_text("H", font_size=MONEY_LABEL_SIZE).height
        base0 = LABEL_Y - cap / 2 + (len(lines) - 1) * LINE_PITCH / 2
        return VGroup(*[crisp_text(s, font_size=MONEY_LABEL_SIZE, color=WHITE,
                                   baseline_at=(x, base0 - i * LINE_PITCH)).set_x(x)
                        for i, s in enumerate(lines)])

    def _amount(self, v, seat, c):
        # no dollar sign but on the Total (the user, 2026-11-10)
        return crisp_text(f"{v:,}", font_size=AMOUNT_SIZE, color=BG_COLOR,
                          weight=BOLD).move_to([_col_x(c), STRIP_Y[seat], 0])

    def _game(self, g):
        """One game's amounts (blank where nothing was won) and Total counters."""
        cells = {s: {c: self._amount(v, s, c) for c, v in g["money"][s].items() if v}
                 for s in SEATS}
        totals = {s: CrispCounter("", ValueTracker(sum(g["money"][s].values())),
                                  left=_col_x("Total"), y=STRIP_Y[s], font_size=AMOUNT_SIZE,
                                  color=BG_COLOR, weight=BOLD, fmt=money, align=ORIGIN)
                  for s in SEATS}
        group = VGroup(*[m for cs in cells.values() for m in cs.values()],
                       *[t.mob for t in totals.values()])
        return SimpleNamespace(data=g, cells=cells, totals=totals, group=group)

    def _setup_strips(self):
        self.rects = VGroup(*[
            RoundedRectangle(width=STRIP_W, height=STRIP_H,
                             corner_radius=BOX_CORNER, stroke_color=BOX_STROKE[0],
                             stroke_width=BOX_STROKE[1], fill_color=SEAT_COLORS[s],
                             fill_opacity=1).move_to([0, STRIP_Y[s], 0])
            for s in SEATS])
        self.labels = VGroup(*[self._label(c) for c in COLUMNS])
        self.game = self._game(GAMES[0])
        self.checks = {s: [] for s in SEATS}
        self.strip_group = VGroup(self.rects, self.labels, self.game.group)
        fits(VGroup(self.labels, self.game.group, *[self._check_at(s, 2) for s in SEATS]),
             "the strips' text and checks")
        assert self.labels.get_top()[1] < self._row_y(2) - ROW_PITCH / 2, "labels meet row 3"

    def _check_at(self, seat, n):
        return _check().move_to([CHECK_X0 + n * CHECK_STEP, STRIP_Y[seat], 0])

    # e : the strips up from the bottom
    @subscene
    def strips(self):
        self._setup_strips()
        self.strip_group.shift(DOWN * OFF)
        self.quick_whoosh_sfx(1.2)
        self.play(self.strip_group.animate.shift(UP * OFF), run_time=1.2)

    def _check_winner(self, seat, run_time):
        """A check by `seat`'s strip, beside any already there, with the ding."""
        c = self._check_at(seat, len(self.checks[seat]))
        self.checks[seat].append(c)
        self.sfx(PING[0], gain=PING[1])         # the speech bubbles' (the user, 2026-11-10)
        self.play(FadeIn(c, scale=0.6), run_time=run_time)

    def _give(self, frm, to, amount, run_time):
        """The $1K from `frm`'s TU1 cell to `to`'s, both totals counting with it."""
        g = self.game
        mob = g.cells[frm].pop("TU1")
        g.cells[to]["TU1"] = mob
        target = [_col_x("TU1"), STRIP_Y[to], 0]
        counts = [g.totals[frm].count_anim(g.totals[frm].tracker.get_value() - amount, flash="none"),
                  g.totals[to].count_anim(g.totals[to].tracker.get_value() + amount, flash="none")]
        self.move_sfx(run_time)
        self.play(mob.animate.move_to(target), *counts, run_time=run_time)
        for s in (frm, to):
            g.totals[s].end_count()

    def _visit(self, k):
        """The $1K's k-th visit in this game: the seat it goes to, from the one before."""
        v = self.game.data["visits"]
        return v[k - 1]["holder"], v[k]["holder"], v[k]["winner"]

    # f : a check by the winner; the $1K to yellow, then blue, a check each time
    @subscene
    def reassign(self):
        amount = self.game.data["amount"]
        self._check_winner(self.game.data["visits"][0]["winner"], 0.4)
        frm, to, winner = self._visit(1)
        self._give(frm, to, amount, 0.8)
        self._check_winner(winner, 0.4)
        frm, to, winner = self._visit(2)
        self._give(frm, to, amount, 0.8)
        self._check_winner(winner, 0.4)

    def _setup_reassign_2(self):
        self.game_new = self._game(GAMES[1])

    # g : game 2's money in place of game 1's; the same three steps
    @subscene
    def reassign_2(self):
        self._setup_reassign_2()
        old = VGroup(self.game.group, *[c for cs in self.checks.values() for c in cs])
        new = self.game_new.group
        self.play(FadeOut(old), FadeIn(new), run_time=0.8)
        self.strip_group.remove(self.game.group)
        self.remove(old)
        self.game, self.game_new = self.game_new, None
        self.strip_group.add(new)
        self.checks = {s: [] for s in SEATS}
        amount = self.game.data["amount"]
        self._check_winner(self.game.data["visits"][0]["winner"], 0.4)
        frm, to, winner = self._visit(1)
        self._give(frm, to, amount, 0.8)
        self._check_winner(winner, 0.4)
        frm, to, winner = self._visit(2)
        self._give(frm, to, amount, 0.8)
        self._check_winner(winner, 0.4)

    # h : the strips off the bottom
    @subscene
    def strips_off(self):
        leaving = VGroup(self.rects, self.labels, *[c for cs in self.checks.values() for c in cs],
                         *[m for cs in self.game.cells.values() for m in cs.values()],
                         *[t.mob for t in self.game.totals.values()])
        self.quick_whoosh_sfx(1.2)
        self.play(leaving.animate.shift(DOWN * OFF), run_time=1.2)
        self.remove(leaving, *leaving.submobjects)
        self.strip_group = self.rects = self.labels = self.game = self.checks = None

    # ── the Adjusted Win % column, and the rest (i-q) ───────────────────────────────

    # i : the table left as Adjusted Win % comes in (1K and 2K); Win % faded
    @subscene
    def adjusted(self):
        shown = [0, 1, 2]
        new = VGroup(self.adj_head, *[self.adj_cells[k] for k in shown if k in self.adj_cells])
        new.set_opacity(0)
        self.add(new)
        moving = [*self.heads, *[self.events[k] for k in shown], *[self.wins[k] for k in shown]]
        # every row's cells to their place after the move, the unshown ones too
        for k in range(len(TABLE)):
            if k not in shown:
                self.events[k].shift(RIGHT * I_SHIFT)
                self.wins[k].shift(RIGHT * I_SHIFT)
        stripes = [(self.stripe_before[k], self.stripe_after[k]) for k in shown
                   if k in self.stripe_before]
        self.move_sfx(1.2)
        self.play(*[m.animate.shift(RIGHT * I_SHIFT) for m in moving],
                  *[Transform(a, b) for a, b in stripes],
                  new.animate(rate_func=squish_rate_func(smooth, 0.3, 1)).set_opacity(1),
                  run_time=1.2)
        for a, b in stripes:
            self.remove(a)
            self.add(b)
        self.adj_on = True
        self.stripes_on = {k for k in shown if k in self.stripe_after}
        win_col = [self.heads[1], *[self.wins[k] for k in shown]]
        self.play(_fades([(m, DIM) for m in win_col], VGroup(*win_col)), run_time=0.5)
        # the rows still to come bring their Win % in already faded (the user)
        for k in range(len(TABLE)):
            if k not in shown:
                self.wins[k].set_opacity(DIM)

    # j : Round 1 Win
    @subscene
    def round_1(self):
        self._rows_in([3], 0.5)

    # k : Round 2 Win
    @subscene
    def round_2(self):
        self._rows_in([4], 0.5)

    # l : Prize Wedge Pickup
    @subscene
    def pw_pickup(self):
        self._rows_in([5], 0.5)

    # m : Prize Wedge Win
    @subscene
    def pw_win(self):
        self._rows_in([6], 0.5)

    # n : a row left empty (GAP_ROW, Round 3 Win's) but its stripe, then Triple Toss-Up
    @subscene
    def ttu(self):
        self._rows_in([GAP_ROW + 1], 0.5, also=[GAP_ROW])

    # o : TTU Sweep
    @subscene
    def ttu_sweep(self):
        self._rows_in([9], 0.5)

    # p : Round 4 Win
    @subscene
    def round_4(self):
        self._rows_in([10], 0.5)

    # q : Round 4 Win (Final Spin)
    @subscene
    def final_spin(self):
        self._rows_in([11], 0.5)

    # r : Round 3 Win, in the empty row
    @subscene
    def round_3(self):
        self._rows_in([GAP_ROW], 0.5)

