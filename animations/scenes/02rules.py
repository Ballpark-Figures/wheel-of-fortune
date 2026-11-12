"""Scene 02: the rules, played out on the board for WHEEL OF FORTUNE: the score boxes come
in; red spins $500 and calls F, spins $700 and calls T, buys E, then spins $600 and calls
S, which is not in the puzzle, so the turn passes to yellow. Yellow spins LOSE A TURN,
blue and red BANKRUPT; yellow fills an H for $800 and tries CHEER OF FOOTAGE, which is
wrong; blue fills R, N and L and solves. The totals, then the game's shape: the four
round wheels, the two speed-round boards, the bonus wheel.

BEAT MAP
  a boxes    — the board and category on from the first frame; the red, yellow and blue
               $0 boxes come down from the top one at a time, a short whoosh each
  b spin     — everything shrinks up as the wheel rises already spinning, as in 01d, for
               red: yellow's and blue's pointers and boxes dim (red's turn), and it lands
               on a $500 under red's pointer, the rest of the wheel dimming as it stops
  c wedge    — the wheel goes back down and the board returns to full screen, as in 01e,
               while the $500 wedge turns upright, grows and moves to the bottom-left
               corner
  d guess_f  — red calls F: a speech bubble (hangman's) grows from the left edge, near
               the top left, with a ping
  e score_f  — the Fs light and show (01b's sounds); the bubble fades as the first
               lights; a $500 pops out of each F's tile as it lights blue and flies to
               red's box, which counts up as each lands
  f spin_700 — the $500 wedge leaves off the left (0.7s, as in i and m) as red spins
               again, as in (b), landing
               on a $700; the wheel goes down and the $700 wedge takes the corner, as in (c)
  g guess_t  — red calls T
  h score_t  — the T shows; $700 flies to red's box
  i guess_e  — red buys E: its bubble grows as the $700 wedge leaves off the left; then
               −$250 pops out of red's box (the register), which counts down
  j score_e  — the Es light and show; the bubble fades as the first lights
  k spin_600 — red spins again, landing on a $600, which takes the corner
  l guess_s  — red calls S
  m score_s  — S is not in the puzzle: all at once, with the wrong sound, the bubble
               fades, an S box (a board tile's size, red border) comes in from the right to
               the column right of the board, its top level with the board's, where it
               stays for the round (later misses go below it), the $600 wedge leaves off the left, and the turn
               passes to yellow (red's box dims, yellow's comes up)
  n spin_lose_turn — yellow spins, as in (b), landing on LOSE A TURN with its sound
               (config.py LOSE_A_TURN); the view STAYS the wheel view (the user's call)
  o pass_blue — the turn passes to blue: yellow's box and pointer off, blue's on, and
               the wheel back to full, its border going (the user: a beat of its own)
  p spin_bankrupt — from the wheel view, blue spins BANKRUPT from rest (the slide
               whistle, config.py BANKRUPT), with nothing to lose
  q pass_red — the turn passes to red, as (o)
  r spin_bankrupt_red — red spins BANKRUPT, likewise, its box counting down to $0
  s pass_yellow — the turn passes to yellow, as (o).
               In (r) red's box counts down to $0 as the wheel lands (the user's call).
               WHO spins in p and r is the agent's reading of the script's two "Spin
               Bankrupt" beats, flagged for the user
  t quick_h  — the wheel goes down and the board comes back (play_return, no wedge);
               then yellow's H, a QUICK FILL as (w): no spin, no wedge, no bubble, no
               sound, yellow's box counting up by the user's $800
  u guess_solve — yellow's bubble: CHEER OF FOOTAGE
  v wrong_solve — the wrong sound; the bubble fades and the turn passes to blue, together
  w quick_fill — R, N and L show as in 01b, back to back, with no sound (the user's
               call), blue's box counting by the script's $600, $950 and $500 for each
  x guess_wheel — blue's bubble: WHEEL OF FORTUNE
  y solve   — the rest of the letters show (play_solve); the bubble fades; the others'
               boxes back to full
  z totals  — 01g then 01h: all but the boxes off the left as the TOTAL boxes, all $0,
               come in from the right; the boxes bump into them, and blue's total counts
               to blue's round money
  za totals_off — the TOTAL boxes off the top
  zb round_wheels — four short hops, each with its own quick whoosh (the user,
               2026-11-12): the four round wheels, stacked, roll in from the left to R1's
               place; then R2 rolls out from under R1, R3 from under R2, R4 from under R3
  zc speed_boards — solved boards spelling FORTUNE FRENZY (over R1) and TRIPLE TOSS-UP
               (over R4) come down from the top, one at a time
  zd bonus_wheel — the bonus wheel spins up from the bottom to sit under the row (the
               user's layout, 2026-11-05). Everything comes in straight to its final
               place: nothing on screen moves to make room (the user's call)

NUMBERS: none from the pipeline. The phrase, category, calls and the quick fills'
$600, $950 and $500 and the H's $800 are the user's; the $500, $700 and $600 are labels of the S44
Round 1 wheel (wheel.LAYOUT), and WHICH of each (LANDINGS) is the agent's pick, flagged
for the user. The money is each value per letter on the board; a vowel costs
VOWEL_COST, the script's $250. Blue's total is blue's round money, read off its box.

REUSE MAP
  board, category, boxes  — assets/scoreboard.py `ScoreboardView` (01intro.py:117), the
                            phrase's line break by board.layout's "\\n"
  spin, return            — config.py `play_spin` / `play_return` (01d / 01e's, shared):
                            `Wheel()` (the S44 Round 1 wheel), `Wheel.top_for` to land
                            under red, `spin_dims(boxes=)`, peg sounds, the whoosh back
  the current wedge       — assets/scoreboard.py `take_wedge` / `ScoreboardView.set_wedge`,
                            `drop_wedge` / `wedge_out` as it leaves
  sounds                  — config.py's QUICK_WHOOSH_* for each box (as 01c's pill,
                            01intro.py:133)
  bubble                  — assets/scoreboard.py `guess_bubble` (hangman's game_board.bubble
                            look: bpkfigures speech_bubble, font 56, tail left, bold)
  reveal                  — assets/board.py `Board.reveal` (its default timetable), glock
                            and thud as 01b (01intro.py:94-97)
  money flying            — assets/scoreboard.py `money_flights`
  a vowel's cost          — config.py `play_cost` (scoreboard.py `money_out`, the register)
  a wrong letter          — config.py `play_miss` (scoreboard.py `miss_box` /
                            `ScoreboardView.add_miss`, `pass_turn`, the wrong sound)
  ENTRANCES / EXITS
    boxes in (a)          — a shift down from above the frame, as the script asks (01c's
                            pill rise, 01intro.py:130-135, the other way)
    view, wheel (b, c, f, k) — `play_spin` / `play_return`
    wedge in (c, f, k)    — `take_wedge`, with the wheel's move down
    wedge out (f, i, m)   — `wedge_out`, off the left, 0.7s each
    bubble in             — config.py `play_bubble`: GrowFromPoint from its tip (hangman
                            02rules.py:117) with wordle's intro ping, in 0.3s (wordle
                            01's called-out words, 01*.py:629)
    bubble out            — `bubble_out` (a FadeOut, hangman 02rules.py:141), from the
                            first tile lighting, or with the miss box (m)
    miss box in (m)       — in from the right edge (the user's call)
    quick fills (y)       — 01intro.py:122-142's letters beat (step == delay, glock and
                            thud, the box counting, the 1.5s ring-out)
    solve (za)            — config.py `play_solve` with `turn_undim`, as 01f
    totals (zb)           — scoreboard.py `total_boxes`, config.py `play_send` /
                            `play_bump` (01g-h's, shared)
    totals out (zc)       — a shift up off the top, the standard whoosh
    round wheels (zd)     — assets/wheel.py `Wheel(round=N)`, each `Wheel.spin` with a
                            rise (no pointers), all in one play; the standard whoosh
    speed boards (ze)     — assets/board.py `Board`, every letter shown, down from the
                            top as the boxes in (a), a quick whoosh each
    bonus wheel (zf)      — assets/wheel.py `BonusWheel` (new: the user's description),
                            `Wheel.spin` with a rise, the standard whoosh

Render:  render 02a --fast
"""
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from assets.scoreboard import (ScoreboardView, place_wheel, take_wedge, guess_bubble,
                               bubble_out, money_flights, flight_tail, wedge_out,
                               pass_turn, pass_pointers, wheel_undim, turn_undim,
                               landing_rate, total_boxes, SEATS)
from assets.wheel import Wheel, BonusWheel, Pointers, LAYOUT
from assets.board import Board, REVEAL_DELAY, FRAME_WIDTH, FRAME_HEIGHT

PHRASE = "WHEEL OF\nFORTUNE"        # the script: WHEEL OF on one line
CATEGORY = "FUN & GAMES"
SPINNER = "red"
NEXT = "yellow"             # whose turn it is after red's miss
# the agent's picks of each value's spaces on the wheel
LANDINGS = {500: 7,         # the purple $500
            700: 17,        # the blue $700
            600: 10}        # the red $600, on the MDW/BANKRUPT space's right
for _v, _i in LANDINGS.items():
    assert LAYOUT[_i] == f"${_v}"
LOSE_TURN_SPACE = LAYOUT.index("LOSE A TURN")
# the whole BANKRUPT spaces each spin lands on. p: from LOSE A TURN at the top, blue's
# pointer is 22 spaces from BANKRUPT 0, reached with no extra turn (the user, 2026-11-12:
# one bankrupt earlier than BANKRUPT 14 after a whole turn, 32 spaces); then red's
# pointer is 16 spaces from BANKRUPT 0, again with no extra turn (the user: r shortened
# the same way, from BANKRUPT 14 after a whole turn, 26 spaces)
BANKRUPT_P, BANKRUPT_R = 0, 0
assert LAYOUT[BANKRUPT_P] == LAYOUT[BANKRUPT_R] == "BANKRUPT"
VOWEL_COST = 250            # the script: a vowel costs $250
SPIN_PEAK = 2.0             # as 01intro.py: revs a second at top speed
RISE_SHARE = 1.0            # as 01intro.py: the wheel stops as the move up ends
WRONG_SOLVE = "CHEER OF\nFOOTAGE"   # the script: yellow's wrong solve, on two lines (the
                                    # user's call), as PHRASE
SOLVER = "blue"             # the script: the next player fills R, N, L and solves
# the end: the four round wheels in a row, the two speed-round boards over it, the
# bonus wheel under it (the user's calls, 2026-11-05)
ROUNDS_X = (-6.0, -2.0, 2.0, 6.0)   # the round wheels' centres, R1 to R4
WHEEL_D = 3.0               # a round wheel's (and the bonus wheel's) ring, across
SPEED_BOARD_W = 3.2         # a speed-round board's frame, across
SPEED_BOARDS = (("FORTUNE FRENZY", ROUNDS_X[0]),                    # over R1
                ("TRIPLE TOSS-UP", ROUNDS_X[3]))                    # over R4 (the user)


def _montage():
    """(boards' y, round wheels' y, bonus wheel's y) at the end: the boards, the round
    wheels and the bonus wheel stacked with equal gaps from the frame's top to its
    bottom. Each comes in straight to its place: nothing on screen moves to make room
    (the user's call)."""
    top = config.frame_y_radius
    board_h = SPEED_BOARD_W * FRAME_HEIGHT / FRAME_WIDTH
    gap = (2 * top - board_h - 2 * WHEEL_D) / 4
    boards = top - gap - board_h / 2
    rounds = top - 2 * gap - board_h - WHEEL_D / 2
    bonus = -top + gap + WHEEL_D / 2
    return boards, rounds, bonus


class Rules(WheelOfFortuneScene):
    """BEAT MAP
    boxes    — the $0 boxes come down from the top, one at a time
    spin     — shrink up as the wheel rises spinning; lands on $500 under red; dims
    wedge    — the wheel down, the board back; the wedge to the bottom-left corner
    guess_f  — red's F bubble
    score_f  — the Fs show; the bubble goes; $500 flies from each F to red's box
    spin_700 — the $500 wedge out; spin to $700; the $700 wedge in
    guess_t  — red's T bubble
    score_t  — the T shows; $700 flies to red's box
    guess_e  — the E bubble as the wedge leaves; −$250 out of red's box
    score_e  — the Es show; the bubble goes
    spin_600 — spin to $600; the $600 wedge in
    guess_s  — red's S bubble
    score_s  — no S: the S box in from the right, the $600 out, the turn to yellow
    spin_lose_turn    — yellow spins LOSE A TURN (its sound)
    pass_blue         — the turn to blue; the wheel back to full
    spin_bankrupt     — blue spins BANKRUPT (the slide whistle), from the wheel view
    pass_red          — the turn to red; the wheel back to full
    spin_bankrupt_red — red spins BANKRUPT; red's box counts to $0 as it lands
    pass_yellow       — the turn to yellow; the wheel back to full
    quick_h           — the board back; yellow's H, quickly, the box counting up by $800
    guess_solve       — yellow's CHEER OF FOOTAGE bubble
    wrong_solve       — the wrong sound; the bubble and wedge go; the turn to blue
    quick_fill        — blue's R, N, L, quickly, the box counting
    guess_wheel       — blue's WHEEL OF FORTUNE bubble
    solve             — the rest of the letters show
    totals            — off left, the TOTALs in; the boxes bump into them
    totals_off        — the TOTALs off the top
    round_wheels      — four hops: R1 in from the left, then each from under the last
    speed_boards      — FORTUNE FRENZY and TRIPLE TOSS-UP down from the top
    bonus_wheel       — the bonus wheel spins up from the bottom to its place
    """

    def setup_scene(self):
        self.view = ScoreboardView(PHRASE, CATEGORY)
        self.add(self.view.board, self.view.category)

    def _setup_boxes(self):
        for box in self.view.boxes:     # each from just above the frame
            box.drop = config.frame_y_radius - box.get_bottom()[1]
            box.shift(UP * box.drop)

    def _drop(self, seat, run_time):
        box = self.view.boxes.box(seat)
        self.sfx(QUICK_WHOOSH_SFX, at=max(0, run_time / 2 - QUICK_WHOOSH_PEAK),
                 gain=QUICK_WHOOSH_GAIN)
        self.play(box.animate.shift(DOWN * box.drop), run_time=run_time)

    # ── the beats' steps, each one play ─────────────────────────────────────────

    def _spin(self, value, *also, spin_time, settle, seat=SPINNER, in_place=False,
              turns=None):
        """`seat`'s spin (red's by default), landing on the LANDINGS space worth `value`;
        `in_place` and `turns` as in _spin_lose."""
        self.play_spin(self.view, self.wheel, self.pointers, self.rise, LANDINGS[value],
                       seat, *also, spin_time=spin_time, settle=settle, peak=SPIN_PEAK,
                       rise_share=RISE_SHARE, in_place=in_place, turns=turns)

    def _spin_lose(self, space, seat, sound, *also, spin_time, settle, in_place=False,
                   turns=None):
        """`seat` spins and lands on `space`, a LOSE A TURN or a BANKRUPT, with `sound`
        (config.py's (name, gain)) as it stops. `in_place`: from the wheel view, where
        the last such spin left it, the wheel starting from rest, making `turns` whole
        extra revolutions. `also`: animations alongside (e.g. _bankrupt_loss)."""
        self.sfx(sound[0], at=spin_time, gain=sound[1])
        self.play_spin(self.view, self.wheel, self.pointers, self.rise, space, seat,
                       *also, spin_time=spin_time, settle=settle, peak=SPIN_PEAK,
                       rise_share=RISE_SHARE, in_place=in_place, turns=turns)

    def _bankrupt_loss(self, seat, spin_time, settle):
        """`seat`'s box counting down to $0 as the wheel lands on BANKRUPT (with the
        landing's dim, landing_rate), to pass to _spin_lose; call end_count() after."""
        count = self.view.boxes.box(seat).count_anim(0).build()
        count.rate_func = landing_rate(spin_time, spin_time + settle)
        return count

    def _pass(self, seat, *also, run_time):
        """The turn passes to `seat`, staying in the wheel view: its box and pointer come
        up, the others' dim; `also`: e.g. a bankrupt box counting down."""
        self.play(pass_turn(self.view.boxes, seat), pass_pointers(self.pointers, seat),
                  wheel_undim(self.wheel), *also, run_time=run_time)

    def _return(self, value, run_time):
        """The wheel down, the board back, and the landed wedge to the corner."""
        wedge, move = take_wedge(self.view, self.wheel, LANDINGS[value])
        self.play_return(self.view, self.wheel, self.pointers, self.rise, move,
                         run_time=run_time)
        self.view.set_wedge(wedge)

    def _guess(self, letter, *also, run_time, grow_time=None):
        """The player calls `letter` (a letter or a whole solve): its bubble grows over `grow_time` (default: all of
        `run_time`), with anything in `also`."""
        self.bubble = guess_bubble(self.view, letter)
        self.play_bubble(self.bubble, *also, run_time=run_time, grow_time=grow_time)

    def _score(self, letter, value=None, run_time=None, *, travel_time=None,
               count_time=None, seat=SPINNER):
        """`letter`'s tiles light and show, the bubble fading as the first lights; for a
        consonant, the wedge's `value` flies from each tile to `seat`'s box (travel_time and
        count_time: each flight's, and each count's as it lands). `run_time` (default: the
        board's own timetable) scales the whole thing."""
        tail = 0.0 if value is None else flight_tail(travel_time, count_time, REVEAL_DELAY)
        reveal = self.view.board.reveal(letter, run_time, tail=tail)
        for t in reveal.light_times:
            self.sfx(GLOCK[0], at=t, gain=GLOCK[1])
        for t in reveal.show_times:
            self.sfx("thud", at=t, gain=-18)
        money = [] if value is None else [
            money_flights(reveal, self.view.boxes.box(seat), value,
                          travel_time=travel_time, count_time=count_time)]
        self.play(reveal,
                  bubble_out(self.bubble, reveal.light_times[0], 0.5, reveal.run_time),
                  *money, run_time=reveal.run_time)
        self.bubble = None

    def _wedge_leaving(self, run_time, total):
        """The current wedge out of the view, and its move off the left over the first
        `run_time` of a play `total` long."""
        self.leaving = self.view.drop_wedge()
        return wedge_out(self.leaving, run_time, total)

    def _wedge_gone(self):
        self.remove(self.leaving)       # off the frame now: gone for good
        self.leaving = None

    # ── the beats ───────────────────────────────────────────────────────────────

    # a : the $0 boxes come down from the top, one at a time
    @subscene
    def boxes(self):
        self._setup_boxes()
        self._drop("red", 0.5)
        self._drop("yellow", 0.5)
        self._drop("blue", 0.5)

    def _setup_spin(self):
        self.wheel = Wheel()
        self.pointers = Pointers(self.wheel)
        self.wheel.show_at_top(0)
        self.rise = place_wheel(self.wheel, self.pointers)

    # b : shrink up as the wheel rises spinning; it lands on the $500 under red
    @subscene
    def spin(self):
        self._setup_spin()
        self._spin(500, spin_time=2.5, settle=0.8)

    # c : the wheel down and the board back, the wedge to the bottom-left corner
    @subscene
    def wedge(self):
        self._return(500, run_time=1.0)

    # d : red calls F
    @subscene
    def guess_f(self):
        self._guess("F", run_time=0.3)

    # e : the Fs show; the bubble goes as the first lights; $500 flies to red's box
    @subscene
    def score_f(self):
        self._score("F", 500, travel_time=0.8, count_time=0.3)

    # f : the $500 wedge out as red spins to $700; the $700 wedge in
    @subscene
    def spin_700(self):
        self._spin(700, self._wedge_leaving(0.7, 2.0), spin_time=2.0, settle=0.0)
        self._wedge_gone()
        self._return(700, run_time=1.0)

    # g : red calls T
    @subscene
    def guess_t(self):
        self._guess("T", run_time=0.3)

    # h : the T shows; $700 flies to red's box
    @subscene
    def score_t(self):
        self._score("T", 700, travel_time=0.8, count_time=0.3)

    # i : red buys E: the bubble as the wedge leaves; then −$250 out of red's box
    @subscene
    def guess_e(self):
        self._guess("E", self._wedge_leaving(0.7, 0.7), run_time=0.7, grow_time=0.3)
        self._wedge_gone()
        self.play_cost(self.view.boxes.box(SPINNER), VOWEL_COST, run_time=1.2)

    # j : the Es show; the bubble goes as the first lights
    @subscene
    def score_e(self):
        self._score("E")

    # k : red spins to $600; the $600 wedge in
    @subscene
    def spin_600(self):
        self._spin(600, spin_time=1.0, settle=0.0)
        self._return(600, run_time=1.0)

    # l : red calls S
    @subscene
    def guess_s(self):
        self._guess("S", run_time=0.3)

    # m : no S: the S box rises into the bottom-right corner; the turn passes to yellow
    @subscene
    def score_s(self):
        self.play_miss(self.view, "S", NEXT, bubble_out(self.bubble, 0, 0.5, 0.7),
                       self._wedge_leaving(0.7, 0.7), run_time=0.7)
        self._wedge_gone()
        self.bubble = None

    # n : yellow spins LOSE A TURN
    @subscene
    def spin_lose_turn(self):
        self._spin_lose(LOSE_TURN_SPACE, NEXT, LOSE_A_TURN, spin_time=2.5, settle=0.8)

    # o : the turn passes to blue: yellow off, blue on, the wheel back to full
    @subscene
    def pass_blue(self):
        self._pass("blue", run_time=0.7)

    # p : blue spins BANKRUPT from the wheel view, with nothing to lose
    @subscene
    def spin_bankrupt(self):
        self._spin_lose(BANKRUPT_P, "blue", BANKRUPT, spin_time=2.3, settle=0.8,
                        in_place=True, turns=0)

    # q : the turn passes to red; the wheel back to full
    @subscene
    def pass_red(self):
        self._pass(SPINNER, run_time=0.7)

    # r : red spins BANKRUPT; red's box counts down to $0 as it lands
    @subscene
    def spin_bankrupt_red(self):
        self._spin_lose(BANKRUPT_R, SPINNER, BANKRUPT,
                        self._bankrupt_loss(SPINNER, spin_time=2.2, settle=0.8),
                        spin_time=2.2, settle=0.8, in_place=True, turns=0)
        self.view.boxes.box(SPINNER).end_count()

    # s : the turn passes to yellow; the wheel back to full
    @subscene
    def pass_yellow(self):
        self._pass(NEXT, run_time=0.7)

    # t : the board back; yellow's H, a quick fill as in (w): the box counts up by $800
    @subscene
    def quick_h(self):
        self.play_return(self.view, self.wheel, self.pointers, self.rise, run_time=1.0)
        self._quick("H", 800, step=0.35, seat=NEXT)

    # u : yellow tries to solve: CHEER OF FOOTAGE
    @subscene
    def guess_solve(self):
        self._guess(WRONG_SOLVE, run_time=0.3)

    # v : wrong: the wrong sound; the bubble goes; the turn passes to blue
    @subscene
    def wrong_solve(self):
        self.sfx(WRONG[0], gain=WRONG[1])
        self.play(bubble_out(self.bubble, 0, 0.5, 0.7), pass_turn(self.view.boxes, SOLVER),
                  run_time=0.7)
        self.bubble = None

    def _quick(self, letter, value, step, seat=SOLVER):
        """A QUICK FILL: `seat`'s `letter` (blue's by default) showing as in 01b (no spin,
        no wedge, no bubble, no sound), lit to
        shown `step` seconds, its box counting up by `value` for each tile."""
        reveal = self.view.board.reveal(letter, step=step, delay=step)  # no sound (the user)
        box = self.view.boxes.box(seat)
        to = box.counter.tracker.get_value() + value * len(reveal.cells)
        self.play(reveal, box.count_anim(to), run_time=reveal.total)
        box.end_count()

    # w : blue's R, N and L, quickly, at the script's $600, $950 and $500
    @subscene
    def quick_fill(self):
        self._quick("R", 600, step=0.35)       # 01b's step
        self._quick("N", 950, step=0.35)
        self._quick("L", 500, step=0.35)

    # x : blue solves: WHEEL OF FORTUNE
    @subscene
    def guess_wheel(self):
        self._guess(PHRASE, run_time=0.3)

    # y : the rest of the letters show, with the solve's sound; the bubble goes
    @subscene
    def solve(self):
        self.play_solve(self.view.board, step=0.1,
                        also=[turn_undim(self.view.boxes, SOLVER), FadeOut(self.bubble)])
        self.bubble = None

    def _setup_totals(self):
        self.big = total_boxes({s: 0 for s in SEATS})

    # z : all but the boxes off left, the TOTALs ($0) in; the boxes bump into them
    @subscene
    def totals(self):
        self._setup_totals()
        view = self.view
        leaving = VGroup(view.board, view.category, *view.misses)
        self.play_send(leaving, self.big, run_time=1.5)
        # off the frame for good, with the wheel below it
        self.remove(leaving, *leaving, self.wheel, self.pointers)
        boxes = view.boxes
        final = {s: boxes.box(s).counter.tracker.get_value() if s == SOLVER else 0
                 for s in SEATS}
        self.play_bump(view, self.big, SOLVER, final, bump_time=0.7, count_time=0.8)

    # za : the totals off the top
    @subscene
    def totals_off(self):
        rise = config.frame_y_radius - self.big.get_bottom()[1] + 0.1
        self.sfx(WHOOSH_SFX, at=max(0, 1.0 / 2 - WHOOSH_PEAK), gain=WHOOSH_GAIN)
        self.play(self.big.animate.shift(UP * rise), run_time=1.0)
        self.remove(self.big)
        self.big = None

    def _setup_rounds(self):
        _, y, _ = _montage()
        self.rounds = [Wheel(round=r) for r in (1, 2, 3, 4)]
        start = np.array([-config.frame_x_radius - WHEEL_D / 2 - 0.1, y, 0])
        for i, (w, x) in enumerate(zip(self.rounds, ROUNDS_X)):
            w.scale(WHEEL_D / w.ring.width, about_point=w.ring.get_center(),
                    scale_stroke=True)
            w.shift(start - w.ring.get_center())
            w.rise = np.array([x, y, 0]) - start
            w.set_z_index(len(self.rounds) - i)     # over the next, which comes from under it
            # turning about as far as it would rolling there: whole turns, at least one,
            # shared out over its hops by distance (_roll), so it ends upright
            w.turns = max(1, round(np.linalg.norm(w.rise) / (PI * WHEEL_D)))
            w.dist = np.linalg.norm(w.rise)

    def _roll(self, k, run_time):
        """Hop k of zb: the wheels still stacked (k and those under it) roll right, from
        round k-1's place (off the left for k=0) to round k's, under the quick whoosh."""
        x0 = self.rounds[0].get_x() if k == 0 else ROUNDS_X[k - 1]
        dx = ROUNDS_X[k] - x0
        anims = []
        for w in self.rounds[k:]:
            v = (w.turned - w.turns * TAU * dx / w.dist) / w.step   # where it stops
            end = round(v)
            anims.append(w.spin(end, run_time=run_time, land=v - end, turns=0,
                                rise=RIGHT * dx, rise_share=1.0))
        self.sfx(QUICK_WHOOSH_SFX, at=max(0, run_time / 2 - QUICK_WHOOSH_PEAK),
                 gain=QUICK_WHOOSH_GAIN)
        self.play(*anims, run_time=run_time)

    # zb : four hops, each under its own quick whoosh: R1 rolls in from off the left with
    #      the rest stacked under it; then R2 rolls out from under R1, R3 from under R2,
    #      R4 from under R3 (the user, 2026-11-12)
    @subscene
    def round_wheels(self):
        self._setup_rounds()
        self.add(*self.rounds)
        self._roll(0, 0.6)
        self._roll(1, 0.5)
        self._roll(2, 0.5)
        self._roll(3, 0.5)

    def _setup_speed_boards(self):
        y, _, _ = _montage()
        self.speed = []
        for phrase, x in SPEED_BOARDS:
            b = Board()
            b.show_puzzle(phrase)
            for g in b.letters.values():
                g.set_opacity(1)            # solved: every letter shown
            b.scale(SPEED_BOARD_W / b.frame.width, scale_stroke=True)
            b.move_to([x, y, 0])
            b.drop = config.frame_y_radius - b.get_bottom()[1]
            b.shift(UP * b.drop)
            self.speed.append(b)

    def _drop_board(self, i, run_time):
        b = self.speed[i]
        self.sfx(QUICK_WHOOSH_SFX, at=max(0, run_time / 2 - QUICK_WHOOSH_PEAK),
                 gain=QUICK_WHOOSH_GAIN)
        self.play(b.animate.shift(DOWN * b.drop), run_time=run_time)

    # zc : FORTUNE FRENZY down from the top, over R1; TRIPLE TOSS-UP over R4
    @subscene
    def speed_boards(self):
        self._setup_speed_boards()
        self._drop_board(0, 0.6)
        self._drop_board(1, 0.6)

    def _setup_bonus(self):
        _, _, y = _montage()
        self.bonus = BonusWheel()
        w = self.bonus
        w.scale(WHEEL_D / w.ring.width, about_point=w.ring.get_center(), scale_stroke=True)
        start = np.array([0, -config.frame_y_radius - WHEEL_D / 2 - 0.1, 0])
        w.shift(start - w.ring.get_center())
        w.rise = UP * (y - start[1])

    # zd : the bonus wheel spins up from the bottom to its place under the row
    @subscene
    def bonus_wheel(self):
        self._setup_bonus()
        self.add(self.bonus)
        self.sfx(QUICK_WHOOSH_SFX, at=max(0, 1.5 / 2 - QUICK_WHOOSH_PEAK),
                 gain=QUICK_WHOOSH_GAIN)
        self.play(self.bonus.spin(0, run_time=1.5, turns=1, rise=self.bonus.rise,
                                  rise_share=1.0),
                  run_time=1.5)
