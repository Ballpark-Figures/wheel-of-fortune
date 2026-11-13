"""Scene 08: once you know the answer, solve now or spin once more?

  a puzzle      — THE ANSWER TO THIS PUZZLE (CLUE), every letter but W, P and Z shown, the
                  boxes over it at red $1,750, yellow $2,400, blue $600 (stand-ins, START), yellow's turn: on screen from the first frame (it
                  follows talking head THE), so a has no animation of its own
  b bubble      — yellow's bubble with the answer, the board left as it is
  c wheel       — the view shrinks up as the wheel (with a PRIZE wedge) rises, not turning;
                  the bubble fades
  d spin        — yellow's money spin creeps over the peg into LOSE A TURN's first third,
                  with its sound; the red $800 lit as a landing is while the flapper is in
                  it, the light moving to LOSE A TURN as the flapper crosses (the user)
  e full_wheel  — the view and the pointers off the top; the wheel to the centre, full
                  height, turning the little way to put LOSE A TURN's middle at the top
  f bad         — the Bankrupt and Lose a Turn spaces emphasised
  g mdw_off     — the MDW/BANKRUPT space flies off, a pink $500 under it, the wheel still
                  dimmed
  h undim       — everything back to full (the user: after the MDW is gone, its own beat)
  i safe_half   — the 13 spaces with no Bankrupt or Lose a Turn emphasised
  j special     — Top Dollar, the Wild Card, the PRIZE, the $900s, the red $800 and the
                  orange $850 emphasised (the user, over the script's "valuable spaces on
                  other side")
  k mdw_back    — the MDW space flies back in; Bankrupt and Lose a Turn emphasised again
                  (the user, 2026-11-13)
  l money       — off the top; Money Changes and the Current Round Money bar (its label on
                  three lines) up from the bottom
  m lose        — the bar covered in pink from the top; 15% above it
  n opponent    — the pink extends down, a third of the current part, a dividing line
                  between: Opponent's Round Money, on three lines on the column's right
  o consonant   — the green bar up from the pink's top right: 85% under it, $730 on it,
                  Consonant Earnings right of it on two lines
  p little      — the column's total on it; the column shorter, then faded
  q lots        — the column longer, back to full as it grows, then the green faded
  r balance     — the column to $4,050, its total $4,050 on it, the areas equal; the green
                  back to full
  s table       — off the top; the board (all but P) and, over the table only, Score
                  Cutoff by / Consonant Copies; once the move is over, the P's tile blue
                  with the ding (the user)
  t row_1       — row 1, with the list sound
  u board_2     — the board all but the Zs (blue, with the ding), its own beat (the user)
  v two         — row 2
  w board_3     — the board all but the Ts, with the ding
  x three       — row 3
  y win_model   — (Win % Model) on a third line; the cutoffs count to the win-% model's
  z no_million  — (No Million) on the third line; the cutoffs count to the simple model's
                  with the MDW taken

THE SCRIPT'S BEATS h-i ARE THESE i-j, ITS j-p ARE l-r, ITS q, r AND s ARE s-t, u-v AND w-x,
AND ITS t-u ARE y-z: the user split g's unfading into a beat of its own, added k (the MDW back), which
the script does not have, and split the table's rows from their board changes (t-x).

Follows talking head THE and ends into talking head THF, so it starts with the board up
and ends with the table up.

NUMBERS: all from assets/finish_game_cache.json (assets/finish_game_data.py):
  15% / 85%, $730  — early_rounds.ipynb's p_lose (11/72) and AVG_VALUE ($730.33)
  $4,050 / $8,100 / $12,150 — its no-minimum cutoffs, $4,050 x copies (k-s)
  $3,836 / $8,228 / $12,072 — regular.ipynb's spin-or-solve thresholds, Round 1, no prize (t)
  $5,117 / $10,233 / $15,350 — early_rounds.ipynb's cutoffs with MDW_TAKEN (u, the user's pick)
The bars' widths are p_lose and 1 - p_lose of one width, their heights one dollar scale,
so p's areas are equal by the model. j-o's pink amounts are ILLUSTRATIVE, and n and o show
theirs on the bar (the user asked for numbers there): $3,200, $2,200, $7,000. FLAGGED.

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
  bars (j-p)      — bpkfigures.bar_graph `get_stacked_column` (its gap the dividing line,
                    07's TIER_GAP), resized with `stacked_column_to(anchor=UP)`, k's cover
                    a copy of the current part; `grow_bars` for k's cover and m's bar;
                    BAR_UP / BAR_DOWN as 07; labels at 07's MONEY_LABEL_SIZE, white; on a
                    bar navy bold (07u's inside labels); the total a CrispCounter; the
                    rest to WHEEL_DIM (the user: fade less than 05's 0.2)
  board (q-s)     — 05's half-size board and pill on the left (07vowel_cost.py:953-958);
                    a missing letter's tiles board.LIT_COLOR, turned with `Board.tint` and
                    the glock (07's ding for a lit tile)
  title (q-u)     — 03j's look, centred over the table, a line a crisp_text
  table (q-u)     — 03's hand-laid rows on bpkfigures.table `row_stripes`
                    (03first_guess.py:810-851), rows in by `play_items`; each cutoff a
                    bpkfigures.style `CrispCounter`, counted with no flash as 07x

FLAGGED (choices the script and the user did not settle):
  - the bubble's answer on two lines: THE ANSWER TO / THIS PUZZLE
  - d's spin starts from rest with the $650 (space 6) at the top
  - e's wheel at full height, ring radius FULL_R
  - g's space flies out along its own radius
  - j-o's pink amounts (illustrative, shown in n and o); the column's top stays where the
    green bar sits, so it shortens and lengthens from the bottom; the total fades in at
    the start of n, before the column moves; it is set at 24, as 28 is wider than the bar
  - no table header (column 2 names none); the cutoffs right-aligned
  - no sound for the emphasis changes

Render:  render 08b --fast
"""
from pathlib import Path
import importlib.util
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from bpkfigures.bar_graph import (grow_bars, get_stacked_column, stacked_column_to,
                                  stacked_column_spans)
from bpkfigures.style import CrispCounter, place_on_baseline
from bpkfigures.table import row_stripes
from assets.board import Board, LIT_COLOR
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
# the boxes' money from the first frame: FLAGGED stand-ins (the user asked for realistic
# money, as 12, 17 and 18 have); yellow's is k-l's Current Round Money (CURRENT0)
START = {"red": 1750, "yellow": 2400, "blue": 600}

OFF = 9.5                                # 05's: a shift that takes a thing off the frame
TITLE_Y, TITLE_SIZE = 3.5, 44            # 03j's title

# c-d: the wheel
SPIN_FROM = 6                            # at the top before d's spin: the orange $650
SPIN_PEAK = 2.0                          # 02's
FAKE_POS = LAT_POS + 1                   # d: the red $800, the space the flapper is in just
                                         #   before LOSE A TURN, highlighted as it passes
LAND = 1 / 3                             # LOSE A TURN's first third, where the spin stops
CREEP = 3.0                              # Wheel.spin's ease: longer creeping than its 1.7
PASS_FADE = 0.12                         # d: the highlight's fade in, in spaces of travel
SWITCH_TIME = 0.15                       # d: its move to LOSE A TURN, seconds
FINAL_LAP = 0.4                          # d: the play's share by which the first pass
                                         #   over the $800 (a third of the spin in) is over
FULL_R = 4.15                            # e: the ring's outer radius, full height
FLY = 12.0                               # g: how far the MDW space flies
# i: Top Dollar, the Wild Card and the PRIZE (the user, 2026-11-09), then the $900s, the
# red $800 and the orange $850 (the user, the same day)
SPECIAL = {TD_POS, WILD_POS, PRIZE_POS}
SPECIAL_VALUES = ("$900", "$800", "$850")

# j-p: the money bars; one dollar scale, the widths p_lose and 1 - p_lose of BAR_W
BAR_X0 = -2.5                           # the pink column's left edge
BAR_W = 8.0
TOTAL_SIZE = 24                          # the total on the pink: 28 is wider than the bar
Y_T = 1.4                                # the pink column's top, the green bar's bottom
UNIT = 0.00078                           # height per dollar
BAR_COLOR = LIGHT_BLUE                   # charts are light blue (the video's rule)
PINK = ManimColor(WHEEL_PINK)            # Didn't Win's pink (07u)
GREEN = LIGHT_GREEN                      # the script: light green
CURRENT0, OPPONENT0 = 2400, 800         # j-m's amounts, illustrative; the opponent's a
SHARE = CURRENT0 / (CURRENT0 + OPPONENT0)   # third of the current (the user)
LITTLE, LOTS = 2200, 7000                # n's and o's totals, illustrative, shown on the bar
                                         # (n's no shorter, or its two labels meet)
PART_GAP = 0.05                          # the dividing line between the parts (07's TIER_GAP)
DIM = WHEEL_DIM                          # an un-emphasised part: the wheel's lighter dim
                                         # (the user: fade less than 05's 0.2)
MONEY_LABEL_SIZE = 28                    # 07's
LABEL_GAP = 0.3
M_TITLE = "Money Changes"                # the script's

# q-u: the table, its title over it on two lines (the user), a third line in t and u
T_TITLE = ("Score Cutoff by", "Consonant Copies")   # the script's
THIRD_LINES = ("(Win % Model)", "(No Million)")
T_TOP = 4.0                              # the title's first line's cap height
T_TITLE_SIZE = 36                        # smaller than a frame title (the user, 2026-11-09)
TITLE_PITCH = 0.62 * T_TITLE_SIZE / 44   # baseline to baseline: 0.62 at 44, scaled
TABLE_SIZE = 40
COPY_X, CUT_RIGHT = 2.7, 6.4             # the copies' centre, the cutoffs' right edge
ROW_Y0, ROW_PITCH = 1.0, 0.9
STRIPE_L, STRIPE_R = 1.9, 7.0
TITLE_X = (STRIPE_L + STRIPE_R) / 2      # the title over the table: its stripes' middle

# a counter's format: a str method, which pickles into a snapshot (07's)
_dollars = "${:,.0f}".format


def _label(text, color=WHITE, weight=NORMAL):
    return crisp_text(text, font_size=MONEY_LABEL_SIZE, color=color, weight=weight)


def _lines(*lines, align=RIGHT):
    """A label on several lines, aligned on `align`, on evenly spaced baselines: one
    crisp_text a line, since crisp_paragraph("Current", "Round", "Money") comes back with
    its third line empty (2026-11-09; its other uses here and in 07 are whole)."""
    cap = crisp_text("H", font_size=MONEY_LABEL_SIZE).height
    rows = [_label(s) for s in lines]
    for k, m in enumerate(rows):
        place_on_baseline(m, (0, -k * cap * 1.5))
        m.align_to(ORIGIN, align)
    return VGroup(*rows)


def _solid(mob, under=BG_COLOR):
    """Every piece of `mob` that is partly see-through made opaque in the colour it shows
    now over `under` (for a label, the colour of the fill it is drawn on). Pieces already
    opaque are left alone."""
    for m in mob.family_members_with_points():
        op = m.get_fill_opacity()
        if 0 < op < 1:
            m.set_fill(interpolate_color(ManimColor(under), m.get_fill_color(), op), opacity=1)
        sop = m.get_stroke_opacity()
        if 0 < sop < 1:
            m.set_stroke(interpolate_color(ManimColor(under), m.get_stroke_color(), sop),
                         opacity=1)
    return mob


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
    mdw_off    — the MDW space off, the pink $500 under it, the wheel still dimmed
    undim      — everything back to full
    safe_half  — the 13 spaces with no bad space emphasised
    special    — Top Dollar, the Wild Card and the PRIZE emphasised
    mdw_back   — the MDW space back in; Bankrupt and Lose a Turn emphasised again
    money      — off the top; Money Changes and the Current Round Money bar up
    lose       — pink down over the bar; 15%
    opponent   — the pink extends down: Opponent's Round Money
    consonant  — the green bar up: 85%, $730, Consonant Earnings
    little     — the pink shorter; the green emphasised
    lots       — the pink longer and emphasised
    balance    — the pink to $4,050, the areas equal; everything back
    table      — off the top; the board (all but P) and the title; the P blue
    row_1      — row 1
    board_2    — the board all but the Zs
    two        — row 2
    board_3    — the board all but the Ts
    three      — row 3
    win_model  — (Win % Model); the cutoffs count to its values
    no_million — (No Million); the cutoffs count to the MDW-taken values
    """

    def setup_scene(self):
        # on screen from the first frame: the scene follows a talking head
        self.view = ScoreboardView(PHRASE, CATEGORY)
        self.view.board.show_letters("".join(sorted(set(PHRASE.replace(" ", ""))
                                                    - set(HIDDEN_A))))
        for s in SEATS:
            self.view.boxes.box(s).set_value(START[s])
            if s != SEAT:                       # yellow's turn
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

    def _passing_highlight(self, spin_time, settle):
        """While the spin is slowing over its last space before LOSE A TURN, the red $800,
        the $800 is highlighted as a landing is (the rest dimmed, its border in), from the
        moment the flapper enters it; as the flapper crosses into LOSE A TURN the
        highlight moves there, ending as spin_dims' landing would (the user: the motion
        unchanged). Where the flapper is comes from the spin's own rate, worked out here
        exactly as Wheel.spin works it out; call this BEFORE play_spin, which turns the
        wheel's record to the landing. Pass it to play_spin after spin_dims, which it
        overrides while it runs."""
        w = self.wheel
        n = len(w.layout)
        clip = lambda x: min(1.0, max(0.0, x))
        pieces = [w.space(i) for i in range(n)]
        total = spin_time + settle
        # where the wheel really is, read from it each frame (a position worked out from
        # the spin's rate ran ahead of it: the switch came early). The flapper is in the
        # $800 from FAKE_POS + 0.5 down; the peg between it and LOSE A TURN reaches the
        # pointer's line at FAKE_POS - 0.5 but pushes the flapper on for a while, and
        # the flapper CROSSES when that peg lets it go and it springs back (the user):
        # so past the line, the switch waits for the yellow flapper's swing, having
        # risen, to start falling, then takes SWITCH_TIME.
        state = {"final": False, "peak": 0.0, "at": None}

        def step(_, a):
            pos = (w.pose()[2] / w.step) % n
            # the last lap: the flapper passes the $800 once before, at full speed
            state["final"] = state["final"] or (a > FINAL_LAP and pos > FAKE_POS)
            if not state["final"]:
                return                                            # spin_dims' frame stands
            d = clip((FAKE_POS + 0.5 - pos) / PASS_FADE)         # how far dimmed
            if d == 0:
                return
            if state["at"] is None and pos < FAKE_POS - 0.5:
                swing = abs(self.pointers._swing[0])
                if state["peak"] > 0.05 and swing < state["peak"] - 1e-3:
                    state["at"] = a                               # let go: springing back
                state["peak"] = max(state["peak"], swing)
            lat = (1.0 if a >= 1 else 0.0) if state["at"] is None else \
                clip((a - state["at"]) * total / SWITCH_TIME)     # the $800 to LOSE A TURN
            base = interpolate(1.0, WHEEL_DIM, d)
            lit = {FAKE_POS: 1 - lat, LAT_POS: lat}
            for i, m in enumerate(pieces):
                m.set_opacity(interpolate(base, 1.0, lit.get(i, 0.0)))
            w.ring.set_opacity(base)
            w.pegs.set_opacity(base)
            for i, b in enumerate(w.borders):
                b.set_stroke(opacity=d * lit.get(i, 0.0))
        return UpdateFromAlphaFunc(w, step)

    # d : yellow's money spin creeps over the peg into LOSE A TURN's first third; the
    #     $800 lights as the flapper passes through it, then LOSE A TURN (the user)
    @subscene
    def spin(self):
        highlight = self._passing_highlight(4.5, 0.8)
        self.sfx(LOSE_A_TURN[0], at=4.5, gain=LOSE_A_TURN[1])
        self.play_spin(self.view, self.wheel, self.pointers, self.rise, LAT_POS, SEAT,
                       highlight, spin_time=4.5, settle=0.8, peak=SPIN_PEAK, in_place=True,
                       turns=1, land=LAND, ease=CREEP)

    # e : the view and the pointers off the top; the wheel to the centre, full height,
    #     turning the little way to put LOSE A TURN's middle at the top (the user)
    @subscene
    def full_wheel(self):
        w = self.wheel
        w.generate_target()
        w.target.undim()
        c = w.ring.get_center()
        w.target.rotate(-LAND * w.step, about_point=c)
        w.target.scale(FULL_R / (w.ring.width / 2), about_point=c, scale_stroke=True)
        w.target.shift(ORIGIN - c)
        w.turned = LAT_POS * w.step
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

    # g : the MDW/BANKRUPT space flies off, the pink $500 under it (the wheel still dimmed)
    def _setup_mdw_off(self):
        w = self.wheel
        # the space with the MDW taken, from a wheel at the same pose, slipped in under
        # the MDW space's fills
        bare = Wheel(mdw=False, prize=True)
        _, _, turn = w.pose()
        # centre and size from the pegs (true points on a circle): the ring's bounding
        # box, which pose() reads, takes in its curves' control points, so it is a little
        # too big, and by how much depends on the turn (the $500 came out too big)
        c, c0 = (np.mean([p.get_center() for p in x.pegs], axis=0) for x in (w, bare))
        k = (np.linalg.norm(w.pegs[0].get_center() - c)
             / np.linalg.norm(bare.pegs[0].get_center() - c0))
        bare.rotate(turn, about_point=c0).scale(k, about_point=c0, scale_stroke=True)
        bare.shift(c - c0)
        thirds = w._space_fills[MDW_POS]
        backs = [w.fills[w.fills.submobjects.index(f) - 1] for f in thirds if _is_black(f)]
        first = min(w.fills.submobjects.index(m) for m in backs + thirds)
        under = bare.space(MDW_POS)
        for m in reversed(list(under)):
            w.fills.submobjects.insert(first, m)
        under.set_opacity(WHEEL_DIM)             # dimmed, as the rest is (h undims it)
        self.under = under
        self.spaces_now = bare.layout            # the wheel's spaces from now on
        self.flying = [*backs, *thirds, w.labels[MDW_POS]]
        out = thirds[1].get_center() - c
        self.fly_by = out / np.linalg.norm(out) * FLY

    @subscene
    def mdw_off(self):
        self._setup_mdw_off()
        # a dimmed piece is see-through, so the $500 under it showed through the MDW's
        # middle third as it left (the user): each flying piece takes, solid, the colour
        # it shows dimmed over the navy, so it hides what is under it and looks the same
        w = self.wheel
        thirds = w._space_fills[MDW_POS]
        for f, label in zip(thirds, w.labels[MDW_POS]):
            _solid(f)
            _solid(label, under=f.get_fill_color())     # over its third, as it is drawn
        done = [0.0]

        def fly(_, a):
            for m in self.flying:
                m.shift(self.fly_by * (a - done[0]))
            done[0] = a
        self.quick_whoosh_sfx(1.0)
        self.play(UpdateFromAlphaFunc(self.wheel, fly, rate_func=rush_into), run_time=1.0)
        for m in self.flying:                    # off the frame: gone for good
            m.set_opacity(0)
        self.flying = None

    # h : everything back to full, a beat of its own after the MDW is gone (the user)
    @subscene
    def undim(self):
        self._emph(lambda i, j: True, run_time=0.6)

    # i : the 13 spaces with no Bankrupt or Lose a Turn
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

    # j : Top Dollar, the Wild Card, the PRIZE, the $900s, the red $800, the orange $850
    @subscene
    def special(self):
        assert self.spaces_now[PRIZE_POS] == "PRIZE"
        assert self.spaces_now[WILD_POS] == "WILD CARD"
        keep = SPECIAL | {i for i, s in enumerate(self.spaces_now) if s in SPECIAL_VALUES}
        assert len(keep) == len(SPECIAL) + 4, keep      # two $900s, one $800, one $850
        self._emph(lambda i, j: i in keep, run_time=0.8)

    # k : the MDW space flies back in, and the emphasis is on Bankrupt and Lose a Turn
    #     again (the user, 2026-11-13: a beat of its own before the money)
    def _setup_mdw_back(self):
        """The MDW space's pieces, off the frame since g, back in their own colours (g
        made them solid in their dimmed colour, and then invisible) at f's emphasis:
        the two BANKRUPT thirds at full, the middle third and its label in the colour
        they show dimmed, solid, so the $500 under it never shows through (g's trick)."""
        w = self.wheel
        fresh = Wheel(prize=True)                # the same wheel, for its colours
        thirds, labels = w._space_fills[MDW_POS], w.labels[MDW_POS]
        for mine, theirs in zip([*thirds, *labels],
                                [*fresh._space_fills[MDW_POS], *fresh.labels[MDW_POS]]):
            for m, t in zip(mine.family_members_with_points(),
                            theirs.family_members_with_points()):
                m.set_fill(t.get_fill_color(), opacity=t.get_fill_opacity())
                m.set_stroke(t.get_stroke_color(), opacity=t.get_stroke_opacity())
        # each black third's backing piece, found as g found it (g's flight took it too)
        backs = [w.fills[w.fills.submobjects.index(f) - 1] for f in thirds if _is_black(f)]
        for b in backs:
            b.set_opacity(1)
        mid_f, mid_l = thirds[1], labels[1]
        VGroup(mid_f, mid_l).set_opacity(WHEEL_DIM)
        _solid(mid_f)
        _solid(mid_l, under=mid_f.get_fill_color())
        self.flying = [*backs, *thirds, *labels]
        self.spaces_now = w.layout               # the MDW is back

    def _mdw_back(self, *, run_time):
        """The MDW space in along the line it left by (g's flight, backwards), with the
        quick whoosh, as the rest of the wheel goes to f's emphasis."""
        w = self.wheel
        bad = lambda i, j: w.layout[i] in ("BANKRUPT", "LOSE A TURN")
        done = [0.0]

        def fly(_, a):
            for m in self.flying:
                m.shift(-self.fly_by * (a - done[0]))
            done[0] = a
        self.quick_whoosh_sfx(run_time)
        self._emph(bad, UpdateFromAlphaFunc(w, fly, rate_func=rush_from), run_time=run_time)
        self.flying = None

    @subscene
    def mdw_back(self):
        self._setup_mdw_back()
        # the MDW back in; Bankrupt and Lose a Turn emphasised again
        self._mdw_back(run_time=1.0)

    # ── the money bars (j-p) ────────────────────────────────────────────────────────

    def _parts(self, total):
        """The pink column's parts for `total` dollars, bottom to top: [opponent's,
        current], SHARE of it current."""
        return [total * (1 - SHARE), total * SHARE]

    def _label_moves(self, parts, now=False):
        """The pink column's labels to where `parts` puts their parts (the column hanging
        from Y_T): animations, or at once with `now`."""
        (o_lo, o_hi), (c_lo, c_hi) = stacked_column_spans(self.col, parts, anchor=UP)
        # the current money's on the column's left, the opponent's on its right (the user)
        spots = [(self.cur_label, [BAR_X0, (c_lo + c_hi) / 2, 0], LEFT),
                 (self.opp_label, [BAR_X0 + self.pink_w, (o_lo + o_hi) / 2, 0], RIGHT)]
        if now:
            for m, p, d in spots:
                m.next_to(p, d, buff=LABEL_GAP)
            return []
        return [m.animate.next_to(p, d, buff=LABEL_GAP) for m, p, d in spots]

    def _column_mid(self):
        """The pink column's middle now, where its total sits."""
        segs = self.col.segments
        return (segs[0].get_bottom()[1] + segs[-1].get_top()[1]) / 2

    def _column_to(self, total, run_time, *also):
        """The pink column to `total` dollars, its top fixed, its labels riding it and its
        total on it counting along (the user: numbers on the bar in n-p); `also`
        alongside."""
        parts = self._parts(total)
        counter = self.total
        # the readout's y follows the column's middle: an updater added before the count's
        counter.mob.add_updater(lambda m: setattr(counter, "y", self._column_mid()))
        count = counter.count_anim(total, flash="none")
        # ...and, rebuilt each frame by the count, it takes the column's opacity after,
        # so it fades with the column (p's unfading as it grows)
        seg = self.col.segments[1]
        counter.mob.add_updater(lambda m: m.set_opacity(seg.get_fill_opacity()))
        self.play(*stacked_column_to(self.col, parts, anchor=UP), *self._label_moves(parts),
                  count, *also, run_time=run_time)
        counter.end_count()

    def _pinks(self):
        return [*self.col.segments, self.cur_label, self.opp_label, self.pct_lose,
                self.total.mob]

    def _greens(self):
        return [self.green, self.pct_win, self.value, self.earnings]

    # l : off the top; Money Changes and the Current Round Money bar up from the bottom
    def _setup_money(self):
        p_lose = SIMPLE["lose_thirds"] / SIMPLE["total_thirds"]
        self.pink_w = BAR_W * p_lose
        self.pink_x = BAR_X0 + self.pink_w / 2
        green_w = BAR_W - self.pink_w
        # the opponent's part (none yet) under the current money, light blue until k
        # covers it; a gap between them, the dividing line (the user)
        self.col = get_stacked_column([0, CURRENT0], [PINK, BAR_COLOR], width=self.pink_w,
                                      unit=UNIT, gap=PART_GAP).shift(
            [self.pink_x, Y_T - CURRENT0 * UNIT, 0])
        # each on three lines (the user), against its side of the column
        self.cur_label = _lines("Current", "Round", "Money")
        self.opp_label = _lines("Opponent's", "Round", "Money", align=LEFT)
        self.pct_lose = _label(f"{round(100 * p_lose)}%").next_to(
            [self.pink_x, Y_T, 0], UP, buff=0.15)
        self.green_col = get_stacked_column([SIMPLE["avg_value"]], [GREEN], width=green_w,
                                            unit=UNIT).shift([BAR_X0 + self.pink_w + green_w / 2,
                                                              Y_T, 0])
        self.green = self.green_col.segments[0]
        # m (the user): 85% under the bar, $730 on it, Consonant Earnings right of it
        self.pct_win = _label(f"{round(100 * (1 - p_lose))}%").next_to(self.green, DOWN,
                                                                       buff=0.15)
        self.value = _label(_dollars(SIMPLE["avg_value"]), color=BG_COLOR,
                            weight=BOLD).move_to(self.green)
        assert self.value.height < self.green.height
        self.earnings = crisp_paragraph("Consonant", "Earnings", font_size=MONEY_LABEL_SIZE,
                                        color=WHITE, alignment="left").next_to(
            self.green, RIGHT, buff=0.2)
        # the column's total, on it (n-p): illustrative in n and o, the cutoff in p
        self.total = CrispCounter("", ValueTracker(CURRENT0 + OPPONENT0), left=self.pink_x,
                                  y=0, font_size=TOTAL_SIZE, color=BG_COLOR,
                                  weight=BOLD, fmt=_dollars, align=ORIGIN)
        assert crisp_text(_dollars(LOTS), font_size=TOTAL_SIZE,
                          weight=BOLD).width < self.pink_w, "o's total is wider than the bar"
        self.m_title = crisp_text(M_TITLE, font_size=TITLE_SIZE, color=WHITE,
                                  weight=BOLD).move_to([0, TITLE_Y, 0])
        # the frame checks: o's longest column, and n's shortest (the opponent's label clear
        # of the 85% above it)
        self._label_moves(self._parts(LOTS), now=True)
        (lo, _), _ = stacked_column_spans(self.col, self._parts(LOTS), anchor=UP)
        assert lo > -config.frame_y_radius + 0.2, "o's column runs off the bottom"
        fits(VGroup(self.col, self.green_col, self.cur_label, self.opp_label,
                    self.pct_lose, self.pct_win, self.earnings, self.m_title), "k-q's bars")
        for total in (LITTLE, CURRENT0 + OPPONENT0):
            self._label_moves(self._parts(total), now=True)
            assert self.opp_label.get_top()[1] < self.pct_win.get_bottom()[1] - 0.1, \
                f"the opponent's label meets 85% at ${total:,}"
        self._label_moves([0, CURRENT0], now=True)
        self.total.place(y=Y_T - (CURRENT0 + OPPONENT0) * UNIT / 2)
        # every part in one group, the ones not in yet at opacity 0 (each comes in as a
        # part of it, so nothing is drawn twice)
        self.chart = VGroup(self.col, self.green_col, self.cur_label, self.opp_label,
                            self.pct_lose, self.pct_win, self.value, self.earnings,
                            self.total.mob)
        for m in [self.opp_label, self.pct_lose, self.total.mob, *self._greens()]:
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

    # m : the bar covered in pink from the top; 15% above it
    @subscene
    def lose(self):
        # the current part's own size: column_cover's whole column also takes in the
        # gap under it, so the pink ran past the bar's bottom and snapped back
        cover = self.col.segments[1].copy().set_fill(PINK).set_z_index(1)
        self.chart.add(cover)
        name, gain, _ = BAR_DOWN
        self.sfx(name, gain=gain)
        grow_bars(self, [cover], 0.8, edge=UP,
                  extra=[_fades([(self.pct_lose, 1.0)], self.chart)])
        # the bar is pink now: the cover's work is done
        self.col.segments[1].set_fill(PINK)
        self.chart.remove(cover)

    # n : the pink extends down: Opponent's Round Money
    @subscene
    def opponent(self):
        parts = [OPPONENT0, CURRENT0]
        self._label_moves(parts, now=True)
        name, gain, _ = BAR_DOWN2
        self.sfx(name, gain=gain)
        self.play(*stacked_column_to(self.col, parts, anchor=UP),
                  _fades([(self.opp_label, 1.0)], self.chart,
                         rate_func=squish_rate_func(smooth, 0.3, 1)), run_time=0.8)

    # o : the green bar up from the pink's top right: 85%, $730, Consonant Earnings
    @subscene
    def consonant(self):
        self.green.set_opacity(1)
        self.bars_up_sfx()
        grow_bars(self, [self.green], 0.8, extra=[
            _fades([(m, 1.0) for m in self._greens()[1:]], self.chart,
                   rate_func=squish_rate_func(smooth, 0.4, 1))])

    # p : the column's total on it; the column shorter, then faded (the green emphasised)
    @subscene
    def little(self):
        self.play(_fades([(self.total.mob, 1.0)], self.chart), run_time=0.3)
        name, gain, _ = BAR_DOWN
        self.sfx(name, gain=gain)
        self._column_to(LITTLE, 1.0)
        self.play(_fades([(m, DIM) for m in self._pinks()], self.chart), run_time=0.5)

    # q : the column back to full, longer, then the green faded (the red emphasised)
    @subscene
    def lots(self):
        # back to full as it grows (the user), not before
        self.bars_up_sfx()
        self._column_to(LOTS, 1.2, _fades([(m, 1.0) for m in self._pinks()], self.chart))
        self.play(_fades([(m, DIM) for m in self._greens()], self.chart), run_time=0.5)

    # r : the column to the cutoff, its total $4,050 on it, the two areas equal; the green
    #     back to full with it
    @subscene
    def balance(self):
        total = SIMPLE["cutoffs"][1]
        # equal areas, by the model: p_lose x cutoff = (1 - p_lose) x the average value
        p = SIMPLE["lose_thirds"] / SIMPLE["total_thirds"]
        assert abs(p * total - (1 - p) * SIMPLE["avg_value"]) < 1e-6
        name, gain, _ = BAR_DOWN
        self.sfx(name, gain=gain)
        self._column_to(total, 1.2, _fades([(m, 1.0) for m in self._greens()], self.chart))

    # ── the table (q-u) ─────────────────────────────────────────────────────────────

    def _row_y(self, k):
        return ROW_Y0 - (k - 1) * ROW_PITCH

    def _cells(self, letter):
        return [(r, c) for r, c, ch in self.board.puzzle if ch == letter]

    def _board_shows(self, shown, hidden, run_time):
        """The table board's `shown` letter appearing on white as `hidden`'s go, their
        tiles turning blue (the user: a missing letter's boxes blue, a lit tile's
        LIT_COLOR), with the ding (the glock that lights a tile: the user)."""
        b = self.board
        self.sfx(GLOCK[0], gain=GLOCK[1])
        glyphs = [(b.letters[rc], 1.0) for rc in self._cells(shown)]
        glyphs += [(b.letters[rc], 0.0) for rc in self._cells(hidden)]
        return [_fades(glyphs, b), b.tint(self._cells(shown), WHITE, run_time),
                b.tint(self._cells(hidden), LIT_COLOR, run_time)]

    def _title_line(self, text, k):
        """Line k (0 first) of the table's title: 03j's look, centred over the table, on
        evenly spaced baselines from T_TOP."""
        cap = crisp_text("H", font_size=T_TITLE_SIZE, weight=BOLD).height
        y = T_TOP - cap - k * TITLE_PITCH
        return crisp_text(text, font_size=T_TITLE_SIZE, color=WHITE, weight=BOLD,
                          baseline_at=(TITLE_X, y)).set_x(TITLE_X)

    def _setup_table(self):
        self.board = Board()
        self.board.show_puzzle(PHRASE)
        self.board.show_letters("".join(sorted(set(PHRASE.replace(" ", ""))
                                               - {TABLE_HIDDEN[1]})))
        self.board.scale(P05.HALF, scale_stroke=True)
        pill = CategoryPill(CATEGORY).scale(P05.HALF, scale_stroke=True)
        pill.next_to(self.board, DOWN, buff=P05.PILL_BUFF * P05.HALF)
        self.left = VGroup(self.board, pill).move_to(P05.LEFT_BOARD)
        # over the table only, on two lines (the user); t and u add a third
        self.t_title = VGroup(*[self._title_line(s, k) for k, s in enumerate(T_TITLE)])
        thirds = [self._title_line(s, 2) for s in THIRD_LINES]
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
        fits(VGroup(self.left, self.t_title, *thirds, *self.copies.values(),
                    *[c.mob for c in self.cutoffs.values()], stripes), "q-u's table")
        assert self.left.get_right()[0] < STRIPE_L, "the board meets the table"
        assert all(t.get_bottom()[1] > ROW_Y0 + ROW_PITCH / 2 for t in thirds), \
            "the title's third line meets the table"
        # row 1 waits until the move is over (the user), so it is not in the move
        self.table_new = VGroup(self.left, self.t_title).shift(DOWN * OFF)

    def _row(self, k):
        return VGroup(self.copies[k], self.cutoffs[k].mob,
                      *([self.stripe_of[k]] if k in self.stripe_of else []))

    # s : off the top; the board (all but P) and the title up from the bottom; the P blue
    @subscene
    def table(self):
        self._setup_table()
        leaving = Group(*self.mobjects)
        self.whoosh_sfx(1.5)
        self.play(leaving.animate.shift(UP * OFF), self.table_new.animate.shift(UP * OFF),
                  run_time=1.5)
        self.remove(leaving, *leaving.submobjects)
        self.remove(self.table_new)              # its parts on their own from here
        self.add(self.left, self.t_title)
        self.t_third = None
        self.m_title = self.chart = self.table_new = None
        self.col = self.green_col = self.green = None
        self.cur_label = self.opp_label = self.total = None
        self.pct_lose = self.pct_win = self.value = self.earnings = None
        # once the move is over (the user): the P's tile blue, with the ding
        self.sfx(GLOCK[0], gain=GLOCK[1])
        self.play(self.board.tint(self._cells(TABLE_HIDDEN[1]), LIT_COLOR, 0.6),
                  run_time=0.6)

    # t : row 1, with the list sound (the ding is in s, u and w now)
    @subscene
    def row_1(self):
        self.play_items([self._row(1)], run_time=0.6)

    # u : the board all but the Zs, with the ding (the user: its own beat)
    @subscene
    def board_2(self):
        self.play(*self._board_shows(TABLE_HIDDEN[1], TABLE_HIDDEN[2], 0.6), run_time=0.6)

    # v : row 2
    @subscene
    def two(self):
        self.play_items([self._row(2)], run_time=0.6)

    # w : the board all but the Ts, with the ding
    @subscene
    def board_3(self):
        self.play(*self._board_shows(TABLE_HIDDEN[2], TABLE_HIDDEN[3], 0.6), run_time=0.6)

    # x : row 3
    @subscene
    def three(self):
        self.play_items([self._row(3)], run_time=0.6)

    # ── the title's third line and the counts (t, u) ────────────────────────────────

    def _count_to(self, values, line, run_time):
        """The title's third line to `line` (the old one fading as it comes in) as the
        cutoffs count to `values`."""
        new = self._title_line(line, 2)
        anims = [FadeIn(new)] + ([FadeOut(self.t_third)] if self.t_third else [])
        counts = [self.cutoffs[k].count_anim(values[k], flash="none")
                  for k in TABLE_HIDDEN]
        self.play(*anims, *counts, run_time=run_time)
        for c in self.cutoffs.values():
            c.end_count()
        self.t_third = new

    # y : (Win % Model) on a third line (the user); the cutoffs count to the win-% model's
    @subscene
    def win_model(self):
        self._count_to({k: WIN[k]["cutoff"] for k in TABLE_HIDDEN}, THIRD_LINES[0], 1.2)

    # z : (No Million) on the third line; the cutoffs count to the simple model's with the
    #     MDW taken
    @subscene
    def no_million(self):
        self._count_to(SIMPLE_MDW["cutoffs"], THIRD_LINES[1], 1.2)
