"""Scene 02: the rules, played out on the board for WHEEL OF FORTUNE: the score boxes come
in; red spins $500 and calls F, spins $700 and calls T, buys E, then spins $600 and calls
S, which is not in the puzzle, so the turn passes to yellow.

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
  s pass_yellow — the turn passes to yellow, as (o); the scene ends in the wheel view.
               In (r) red's box counts down to $0 as the wheel lands (the user's call).
               WHO spins in p and r is the agent's reading of the script's two "Spin
               Bankrupt" beats, flagged for the user

NUMBERS: none from the pipeline. The phrase, category and calls are the script's; the
$500, $700 and $600 are labels of the S44 Round 1 wheel (wheel.LAYOUT), and WHICH of
each (LANDINGS) is the agent's pick, flagged for the user. Red's money is each value per
letter on the board; a vowel costs VOWEL_COST, the script's $250.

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

Render:  render 02a --fast
"""
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from assets.scoreboard import (ScoreboardView, place_wheel, take_wedge, guess_bubble,
                               bubble_out, money_flights, flight_tail, wedge_out,
                               pass_turn, pass_pointers, wheel_undim,
                               landing_rate)
from assets.wheel import Wheel, Pointers, LAYOUT
from assets.board import REVEAL_DELAY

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
# the whole BANKRUPT spaces each spin lands on: the nearest to its pointer, so the
# spins from the wheel view stay short (from LOSE A TURN at the top, the $500 left of
# blue's pointer is 8 spaces from BANKRUPT 14; then red's is 6 from BANKRUPT 0)
BANKRUPT_P, BANKRUPT_R = 14, 0
assert LAYOUT[BANKRUPT_P] == LAYOUT[BANKRUPT_R] == "BANKRUPT"
VOWEL_COST = 250            # the script: a vowel costs $250
SPIN_PEAK = 2.0             # as 01intro.py: revs a second at top speed
RISE_SHARE = 1.0            # as 01intro.py: the wheel stops as the move up ends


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

    def _spin(self, value, *also, spin_time, settle):
        """Red's spin, landing on the LANDINGS space worth `value`."""
        self.play_spin(self.view, self.wheel, self.pointers, self.rise, LANDINGS[value],
                       SPINNER, *also, spin_time=spin_time, settle=settle, peak=SPIN_PEAK,
                       rise_share=RISE_SHARE)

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
        """Red calls `letter`: its bubble grows over `grow_time` (default: all of
        `run_time`), with anything in `also`."""
        self.bubble = guess_bubble(self.view, letter)
        self.play_bubble(self.bubble, *also, run_time=run_time, grow_time=grow_time)

    def _score(self, letter, value=None, run_time=None, *, travel_time=None,
               count_time=None):
        """`letter`'s tiles light and show, the bubble fading as the first lights; for a
        consonant, the wedge's `value` flies from each tile to red's box (travel_time and
        count_time: each flight's, and each count's as it lands). `run_time` (default: the
        board's own timetable) scales the whole thing."""
        tail = 0.0 if value is None else flight_tail(travel_time, count_time, REVEAL_DELAY)
        reveal = self.view.board.reveal(letter, run_time, tail=tail)
        for t in reveal.light_times:
            self.sfx("glock", at=t, gain=-10)
        for t in reveal.show_times:
            self.sfx("thud", at=t, gain=-18)
        money = [] if value is None else [
            money_flights(reveal, self.view.boxes.box(SPINNER), value,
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
        self._spin(700, self._wedge_leaving(0.7, 2.5 + 0.8), spin_time=2.5, settle=0.8)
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
        self._spin(600, spin_time=2.5, settle=0.8)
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
        self._spin_lose(BANKRUPT_P, "blue", BANKRUPT, spin_time=2.8, settle=0.8,
                        in_place=True, turns=1)

    # q : the turn passes to red; the wheel back to full
    @subscene
    def pass_red(self):
        self._pass(SPINNER, run_time=0.7)

    # r : red spins BANKRUPT; red's box counts down to $0 as it lands
    @subscene
    def spin_bankrupt_red(self):
        self._spin_lose(BANKRUPT_R, SPINNER, BANKRUPT,
                        self._bankrupt_loss(SPINNER, spin_time=2.8, settle=0.8),
                        spin_time=2.8, settle=0.8, in_place=True, turns=1)
        self.view.boxes.box(SPINNER).end_count()

    # s : the turn passes to yellow; the wheel back to full
    @subscene
    def pass_yellow(self):
        self._pass(NEXT, run_time=0.7)
