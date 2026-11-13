"""Scene 13: the final spin. THE FINAL COUNTDOWN in the Round 4 wheel view; how many puzzles
a game plays, popping out and back; yellow spins $600, which becomes 1600 and goes to the
corner as the board takes the screen; then a letter a turn: T, a free E, the model's
consonants until only L is left, and L before the answer.

  a open        — the wheel view, on screen from the first frame: the Round 4 wheel, the
                  board empty, SONG LYRICS, every box $0, yellow's turn
  b rounds_in   — low on the left, the bars of Rounds per game grow up
  c rounds_out  — and straight back (b and c: one script beat, split by the user)
  d spin        — yellow spins to the $600: a quarter turn, 1.0 s (the user: shorter)
  e relabel     — the $600 turns into 1600 (01d's way, its own beat: the user); the wheel
                  down and the board back to full screen, the 1600 to the corner (02c's)
  f call_t      — yellow's T: two Ts, the box counting $1,600 each
  g call_e      — the turn to blue; blue's E: one E, the box unchanged (vowels are free)
  h consonants  — red H, yellow S (a miss), blue C, red R (a miss), yellow D, blue N, red
                  W, yellow F, each passing the turn; L the one consonant left
  i solve       — blue's L, then blue's answer

THE PUZZLE ON TWO LINES (the user): THE FINAL / COUNTDOWN, fixed with a "\n" (board.layout).

Follows talking head THH and ends into talking head THI, so it starts with the view on
screen and ends on the solved board.

NUMBERS: all from assets/final_spin_cache.json (assets/final_spin_data.py):
  b's bars    — final_spin.ipynb's "Main-game puzzles per game" (games.main_puzzles over
                games.keep), S18 on: 3 or fewer 1, 4 3,877, 5 1,082, 6 or more 106 of 5,066
                (asserted against the 2026-11-09 chat's count); named 2-3 / 4 / 5 / 6+ (the
                user's): no S18-on game plays fewer than 3 (that count's S18-on row)
  the calls   — the likeliest consonant each time (the likeliest vowel in f) under 05/07/09/
                12's pattern rates (next_letter.PatternRates, hangman's fallback); hits and
                misses asserted against the answer; L the one consonant left (asserted)
  $1,600      — the script's $600 + the final spin's $1,000; vowels free

REUSE MAP
  view, wheel (a) — ScoreboardView + place_wheel + to_wheel_view at once (12's
                    `_setup_board_in`, 12express.py:255-277; 09's `_done`), Wheel(round=4);
                    the others' boxes WHEEL_DIM and pointers POINTER_DIM (12a's)
  chart (b-c)     — bpkfigures.bar_graph `get_bar_chart`, standing bars (the user: both
                    corner charts vertical, as 12c's), LIGHT_BLUE (the video's chart
                    colour), its % at 24, below 12's 28 (the user); in: `grow_bars` with
                    bars_up_sfx, the text fading in, the %s late (12's `_bar`); out:
                    `shrink_bars` with 03's BAR_DOWN (03first_guess.py:556-561), the text fading out
  spin (d)        — config `play_spin(in_place=True, turns=0)` (12express.py `spin`), a
                    quarter turn (the user's: SPIN_SPACES from the landing), 01's SPIN_PEAK
  1600 (e)        — `relabel_anim` with 01's LABEL_LENGTH (01intro.py:160-169), played on
                    its own; `take_wedge` + `play_return` + `set_wedge`
                    (02rules.py:265-270)
  bubbles (f-i)   — scoreboard `guess_bubble` + config `play_bubble` (12express.py `_guess`),
                    the turn passing alongside (`pass_turn`, 09prize_wedge.py:428)
  letters (f-i)   — 12's `_score` (12express.py:408-420): the reveal's glocks and thuds,
                    `bubble_out`, the box counting (no money flying: the video's default)
  misses (h)      — config `play_miss` with the bubble's `bubble_out` (02rules.py:388)
  solve (i)       — config `play_solve` with `turn_undim` and the bubble's FadeOut
                    (12express.py `solve`)

SETTLED (the user, 2026-11-10): Rounds per game is the 2026-11-09 count, S18 on, binned 3 or
fewer / 4 / 5 / 6 or more, with a title, the bar names and %s; the bars grow and retract
from the left; g keeps the model's misses, as full calls; f's box stays unchanged. Later:
the grow and the retract two beats, the chart lower, the bars 2-3 / 4 / 5 / 6+, the puzzle
on two lines; then the chart vertical, as 12c's (the user, 2026-11-10).
The agent's picks, in the plan: the blue $600 (space 5); the turn order yellow, blue, red.

Render:  render 13a --very-fast
"""
from pathlib import Path
import importlib.util
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from bpkfigures.bar_graph import get_bar_chart, grow_bars, shrink_bars
from assets.scoreboard import (bubble_fade, ScoreboardView, guess_bubble, bubble_out, place_wheel,
                               to_wheel_view, take_wedge, landing_rate, pass_turn,
                               turn_undim, SEATS, WHEEL_DIM, POINTER_DIM, WEDGE_Z)
from assets.tiles import fits
from assets.wheel import Wheel, Pointers
from assets.final_spin_data import load


def _module(name, file):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).resolve().parent / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


P01 = _module("intro_01", "01intro.py")             # its relabel's length and spin peak
P09 = _module("prize_wedge_09", "09prize_wedge.py")  # `_done`

DATA = load()
PHRASE = DATA["puzzle"]                  # the script's THE FINAL COUNTDOWN
CATEGORY = DATA["category"]              # SONG LYRICS
ANSWER = "THE FINAL\nCOUNTDOWN"       # the answer's bubble, and the board's two lines
CALLS = DATA["calls"]                    # T; E; H S C R D N W F; L
VALUE = DATA["value"]                    # $1,600 a consonant copy
SPINNER = CALLS[0]["seat"]               # yellow
VOWELS = "AEIOU"                         # Y a consonant (the video's rule)
LANDING_POS = 5                          # the blue $600 (the agent's pick of the three)
SPIN_SPACES = 6                          # d's spin: a quarter of the 24 spaces (the user: shorter; was 18)

# b: the chart, on the left beside the wheel view
ROUNDS_TITLE = "Rounds per game"         # the script's
ROUNDS_NAMES = {"3 or fewer": "2-3", "4": "4", "5": "5", "6 or more": "6+"}   # the user's
ROUNDS_BARS = [(ROUNDS_NAMES[b["label"]], b["pct"]) for b in DATA["rounds"]["bins"]]
ROUNDS_WIDTH, ROUNDS_HEIGHT = 3.4, 1.6   # the bars' span; the tallest bar
ROUNDS_LEFT = -7.6                       # the chart's left edge
ROUNDS_BOTTOM = -3.9                     # its bottom edge (the user: lower down)
ROUNDS_TEXT_SIZE = 22
ROUNDS_TITLE_SIZE = 28
ROUNDS_PCT_SIZE = 24                     # the %s: smaller than 12's 28 (the user)
PCT_GAP = 0.1


class FinalSpin(WheelOfFortuneScene):
    """BEAT MAP
    open        — the wheel view, the board empty, yellow's turn
    rounds_in   — Rounds per game: the bars out
    rounds_out  — and straight back
    spin        — $600, to 1600; the board back, the 1600 to the corner
    call_t      — yellow's T, $1,600 each
    call_e      — blue's E, free
    consonants  — H S C R D N W F, a turn each
    solve       — blue's L, then the answer
    """

    def setup_scene(self):
        # on screen from the first frame (it follows talking head THH): 12a's wheel view
        v = self.view = ScoreboardView(ANSWER, CATEGORY)
        for s in SEATS:
            if s != SPINNER:
                v.boxes.box(s).set_opacity(WHEEL_DIM)
        self.wheel = Wheel(round=4)
        self.pointers = Pointers(self.wheel)
        # at the top: the space SPIN_SPACES before the one d lands under yellow's pointer
        n = len(self.wheel.layout)
        self.wheel.show_at_top((self.wheel.top_for(LANDING_POS, SPINNER) + SPIN_SPACES) % n)
        self.rise = place_wheel(self.wheel, self.pointers)
        VGroup(self.wheel, self.pointers).shift(self.rise)
        for s in SEATS:
            if s != SPINNER:
                self.pointers.of(s).set_opacity(POINTER_DIM)
        P09._done(to_wheel_view(v))
        self.add(self.view, self.wheel, self.pointers)
        self.turn = SPINNER
        self.bubble = None

    # ── the beats' steps ──────────────────────────────────────────────────────────

    def _bubble(self, text, *also, run_time):
        """A bubble saying `text` (a letter or the answer) grows (02's), over the wedge in
        the corner (09's)."""
        self.bubble = guess_bubble(self.view, text).set_z_index(WEDGE_Z + 1)
        self.play_bubble(self.bubble, *also, run_time=run_time)

    def _guess(self, k, run_time):
        """Call k's bubble; if it is another seat's call, the turn passes to it meanwhile."""
        seat = CALLS[k]["seat"]
        also = [] if seat == self.turn else [pass_turn(self.view.boxes, seat)]
        self.turn = seat
        self._bubble(CALLS[k]["letter"], *also, run_time=run_time)

    def _score(self, k, run_time=None):
        """Call k's letter shows (12's `_score`): its tiles light and show with the glock
        and thud, the bubble fading as the first lights; a consonant's box counts $1,600 a
        copy, a vowel's stays (vowels are free)."""
        call = CALLS[k]
        letter = call["letter"]
        assert call["hit"] and PHRASE.count(letter) == call["copies"]
        reveal = self.view.board.reveal(letter, run_time)
        for t in reveal.light_times:
            self.sfx(GLOCK[0], at=t, gain=GLOCK[1])
        for t in reveal.show_times:
            self.sfx("thud", at=t, gain=-18)
        box = self.view.boxes.box(call["seat"])
        count = ([] if letter in VOWELS else
                 [box.count_anim(box.counter.tracker.get_value() + VALUE * call["copies"])])
        self.play(reveal,
                  bubble_out(self.bubble, reveal.light_times[0], 0.5, reveal.run_time),
                  *count, run_time=reveal.run_time)
        if count:
            box.end_count()
        self.bubble = None

    def _miss(self, k, run_time):
        """Call k's letter is not there: the wrong sound and its box in (config
        `play_miss`), the bubble going, the turn passing to the next seat."""
        call = CALLS[k]
        assert not call["hit"] and call["letter"] not in PHRASE
        nxt = SEATS[(SEATS.index(call["seat"]) + 1) % 3]
        assert nxt == CALLS[k + 1]["seat"]
        self.play_miss(self.view, call["letter"], nxt,
                       bubble_out(self.bubble, 0, 0.5, run_time), run_time=run_time)
        self.turn = nxt
        self.bubble = None

    # ── the beats ──────────────────────────────────────────────────────────────────

    # a : the wheel view, on screen from the first frame
    @subscene
    def open(self):
        pass

    # b : low on the left, Rounds per game: its bars grow up
    def _setup_rounds(self):
        txt = lambda s: crisp_text(s, font_size=ROUNDS_TEXT_SIZE, color=WHITE)
        self.chart = get_bar_chart(
            ROUNDS_BARS, width=ROUNDS_WIDTH,
            height=ROUNDS_HEIGHT, bar_color=LIGHT_BLUE, ink_color=WHITE, label_factory=txt,
            label_buff=0.2, value_labels=True, value_buff=PCT_GAP,
            value_factory=lambda v: crisp_text(f"{v:.1f}%", font_size=ROUNDS_PCT_SIZE,
                                                color=WHITE),
            title_mobject=crisp_text(ROUNDS_TITLE, font_size=ROUNDS_TITLE_SIZE, color=WHITE,
                                     weight=BOLD),
            title_buff=0.35)
        self.chart.title.set_x(VGroup(self.chart.labels, self.chart.bars,
                                      self.chart.values).get_x())
        self.chart.shift([ROUNDS_LEFT - self.chart.get_left()[0],
                          ROUNDS_BOTTOM - self.chart.get_bottom()[1], 0])
        fits(self.chart, "b's chart")
        assert self.chart.get_right()[0] < self.view.board.frame.get_left()[0] - 0.2, \
            f"the chart meets the board: {self.chart.get_right()[0]:.2f}, {self.chart.width:.2f} wide, title {self.chart.title.width:.2f}"
        assert self.chart.get_right()[0] < self.pointers.get_left()[0] - 0.2, \
            "the chart meets the pointers"
        self.chart_text = VGroup(self.chart.title, self.chart.labels)

    @subscene
    def rounds_in(self):
        self._setup_rounds()
        late = squish_rate_func(smooth, 0.4, 1)
        self.bars_up_sfx(0)
        grow_bars(self, self.chart.bars, 0.85, extra=[
            FadeIn(self.chart_text), FadeIn(self.chart.values, rate_func=late)])

    # c : and straight back down
    @subscene
    def rounds_out(self):
        self.sfx(BAR_DOWN[0], gain=BAR_DOWN[1])
        shrink_bars(self, self.chart.bars, 0.85, extra=[
            FadeOut(self.chart_text), FadeOut(self.chart.values)])
        self.remove(self.chart, *self.chart.bars)
        self.chart = self.chart_text = None

    # d : yellow spins to the $600 (a short spin, the user's)
    @subscene
    def spin(self):
        self.play_spin(self.view, self.wheel, self.pointers, self.rise, LANDING_POS,
                       SPINNER, spin_time=1.0, settle=0.8, peak=P01.SPIN_PEAK,
                       in_place=True, turns=0)

    # e : the $600 turns into 1600 (01d's relabel, on its own: the user); the wheel down
    #     and the board back, the 1600 to the corner (02c's)
    @subscene
    def relabel(self):
        self.play(self.wheel.relabel_anim(LANDING_POS, str(VALUE), P01.LABEL_LENGTH),
                  run_time=0.6)
        wedge, move = take_wedge(self.view, self.wheel, LANDING_POS)
        self.play_return(self.view, self.wheel, self.pointers, self.rise, move, run_time=1.0)
        self.view.set_wedge(wedge)
        self.remove(self.wheel, self.pointers)   # below the frame: put away for the game
        self.wheel = self.pointers = self.rise = None

    # f : yellow's T, $1,600 a copy
    @subscene
    def call_t(self):
        self._guess(0, run_time=0.3)
        self._score(0)

    # g : the turn to blue; blue's E, free
    @subscene
    def call_e(self):
        self._guess(1, run_time=0.4)
        self._score(1)

    # h : the model's consonants, a turn each, until only L is left
    @subscene
    def consonants(self):
        self._guess(2, run_time=0.3)         # red H
        self._score(2, run_time=0.6)
        self._guess(3, run_time=0.3)         # yellow S
        self._miss(3, run_time=0.6)
        self._guess(4, run_time=0.3)         # blue C
        self._score(4, run_time=0.6)
        self._guess(5, run_time=0.3)         # red R
        self._miss(5, run_time=0.6)
        self._guess(6, run_time=0.3)         # yellow D
        self._score(6, run_time=0.6)
        self._guess(7, run_time=0.3)         # blue N
        self._score(7, run_time=0.6)
        self._guess(8, run_time=0.3)         # red W
        self._score(8, run_time=0.6)
        self._guess(9, run_time=0.3)         # yellow F
        self._score(9, run_time=0.6)

    # i : blue's L, then blue's answer
    @subscene
    def solve(self):
        self._guess(10, run_time=0.3)
        self._score(10)
        self._bubble(ANSWER, run_time=0.3)
        self.play_solve(self.view.board, step=0.1,
                        also=[turn_undim(self.view.boxes, self.turn), bubble_fade(self.bubble)])
        self.bubble = None
