"""Scene 01: the final spin of September 20, 2018 (S36), where yellow solves WATERPROOF
WADERS without calling a consonant and loses by $100.

BEAT MAP
  a boxes   — on the blank board: the RED / YELLOW / BLUE score boxes come in, empty
  b letters — S, T, R, D, E, P, F, one at a time, each player's round money counting
  c spin    — everything moves up; the wheel rises already spinning and lands on the
              yellow $700; every other space fades, and its $ turns into a 1
  d solve   — the remaining letters fill in, left to right
  e send    — all but the score boxes leave left; larger boxes with the pre-round
              scores come in from the right
  f bump    — the small boxes bump into the large ones, which count to the final scores

NUMBERS: every one from assets/intro_cache.json, written by assets/intro_data.py (the
game summary's Speed-Up for episode 37283, the recap's seat colours, spaces.csv's S36
Round 4 wheel; see that file for each). The landing $700 is the user's choice.

REUSE MAP
  board, letter reveals   — assets/board.py `Board.show_puzzle` / `reveal` (sounds as
                            94board_test.py:52-56, quieter here) / `reveal_rest`
  score boxes, category   — assets/scoreboard.py `ScoreboardView` (`ScoreBoxes`; money
                            is a bpkfigures CrispCounter, centred)
  wheel view              — assets/scoreboard.py `to_wheel_view`, `place_wheel`
  wheel, spin, pointers   — assets/wheel.py `Wheel` from `spaces_layout`, `Wheel.spin`
                            (ramp=0, rise), `Pointers.track` / `others`, peg sounds as
                            95wheel_test.py:85-89
  space fade, $ to 1      — `Wheel.other_spaces`, `Wheel.digit_for_dollar`
  ENTRANCES / EXITS (this video has no content scene yet; the test scenes are the only
  precedent, and none has an entrance):
    boxes in (a)          — plain FadeIn (house text/element entrance)
    pointers out (c)      — `fade_to`, red and blue only, as the spin starts
    spaces out (c)        — opacity to 0
    view out, big boxes in (e) — a shift left, together
    small boxes out (f)   — move into the big box, growing to its size, fading

Render:  render 01a --fast
"""
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from assets.intro_data import load
from assets.scoreboard import (ScoreboardView, ScoreBoxes, SEATS, to_wheel_view,
                               place_wheel, fade_to)
from assets.wheel import Wheel, Pointers, spaces_layout

DATA = load()
BIG_SCALE = 1.3             # the pre-round boxes, relative to the small ones
BIG_SPACING = 5.0
BIG_Y = -0.6
OFF_LEFT = LEFT * 17        # far enough to clear the frame from anywhere on it


class Intro(WheelOfFortuneScene):
    """BEAT MAP
    boxes   — the empty score boxes come in over the blank board
    letters — S, T, R, D, E, P, F, the round money counting
    spin    — move up; the wheel rises spinning, lands on $700; $700 becomes 1700
    solve   — the rest of the letters fill in
    send    — off left; the pre-round boxes in from the right
    bump    — small boxes into large; the large count to the final scores
    """

    def setup_scene(self):
        self.view = ScoreboardView(DATA["answer"], DATA["category"])
        self.add(self.view.board, self.view.category)

    # a : the empty score boxes come in
    @subscene
    def boxes(self):
        self.play(FadeIn(self.view.boxes), run_time=0.8)

    # b : the letters, the round money counting
    @subscene
    def letters(self):
        board, boxes = self.view.board, self.view.boxes
        step = 0.8                  # every letter the same: one lockstep loop
        shown = {s: 0 for s in SEATS}
        for call in DATA["calls"]:
            reveal = board.reveal(call["letter"], run_time=step)
            for t in reveal.light_times:
                self.sfx("glock", at=t, gain=-10)
            for t in reveal.show_times:
                self.sfx("thud", at=t, gain=-18)
            box = boxes.box(call["seat"])
            if call["round_money"] != shown[call["seat"]]:
                shown[call["seat"]] = call["round_money"]
                self.play(reveal, box.count_anim(call["round_money"]), run_time=step)
                box.end_count()
            else:
                self.play(reveal, run_time=step)
            self.wait(0.15)

    def _setup_spin(self):
        layout, colors, td = spaces_layout(DATA["wheel"]["spaces"])
        self.wheel = Wheel(layout=layout, colors=colors, top_dollar_pos=td)
        self.pointers = Pointers(self.wheel)
        self.wheel.show_at_top(0)
        self.rise = place_wheel(self.wheel, self.pointers)

    # c : move up; the wheel rises spinning and lands on the $700; it becomes 1700
    @subscene
    def spin(self):
        self._setup_spin()
        self.play(to_wheel_view(self.view), run_time=1.0)
        self.add(self.wheel, self.pointers)
        self.pointers.track(self.wheel)
        self.play(self.wheel.spin(DATA["landing"], run_time=7, ramp=0, rise=self.rise,
                                  riders=[self.pointers]),
                  fade_to(self.pointers.others(), 0,
                          rate_func=squish_rate_func(smooth, 0.1, 0.35)),
                  run_time=7)
        for at in self.pointers.take_hits():
            self.sfx("peg", at=at)
        self.pointers.untrack()
        self.play(fade_to(self.wheel.other_spaces(DATA["landing"]), 0), run_time=0.8)
        dollar, one = self.wheel.digit_for_dollar(DATA["landing"], "1")
        self.play(Transform(dollar, one), run_time=0.8)

    # d : the rest of the letters fill in, left to right
    @subscene
    def solve(self):
        reveal = self.view.board.reveal_rest(run_time=1.2)
        for t in reveal.light_times:
            self.sfx("glock", at=t, gain=-10)
        for t in reveal.show_times:
            self.sfx("thud", at=t, gain=-18)
        self.play(reveal, run_time=1.2)

    def _setup_send(self):
        self.big = ScoreBoxes(scale=BIG_SCALE, spacing=BIG_SPACING).move_to(UP * BIG_Y)
        for s in SEATS:
            self.big.box(s).set_value(DATA["pre_round"][s])
        self.big.shift(-OFF_LEFT)

    # e : all but the score boxes off left; the pre-round boxes in from the right
    @subscene
    def send(self):
        self._setup_send()
        leaving = VGroup(self.view.board, self.view.category, self.wheel, self.pointers)
        self.play(leaving.animate.shift(OFF_LEFT), self.big.animate.shift(OFF_LEFT),
                  run_time=1.5)

    # f : the small boxes bump into the large ones, which count to the final scores
    @subscene
    def bump(self):
        small = self.view.boxes
        self.play(*[small.box(s).animate.move_to(self.big.box(s))
                    .scale(self.big.box(s).rect.width / small.box(s).rect.width)
                    .set_opacity(0)
                    for s in SEATS],
                  rate_func=rush_into, run_time=0.6)
        self.play(*[self.big.box(s).count_anim(DATA["final"][s]) for s in SEATS],
                  run_time=1.2)
        for s in SEATS:
            self.big.box(s).end_count()
