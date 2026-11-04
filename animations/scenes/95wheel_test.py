"""SCRATCH: the wheel, built up in stages.

  a static    — the S44 Round 1 wheel (the default)
  b no_wild   — the Wild Card taken, its $500 uncovered
  c no_mdw    — the MDW and its BANKRUPTs taken, a pink $500 uncovered
  d prize     — a silver PRIZE wedge on the purple $500 after the red $800
  e round2    — Round 2's wheel: $3,500 Top Dollar, both Mystery Wedges
  f round3    — Round 3's wheel: $3,500 Top Dollar, Express
  g round4    — Round 4's wheel: $5,000 Top Dollar
  h celebrity — Celebrity Wheel's later rounds: four full Million Dollar Wedges
  i spin      — the Round 1 wheel, $2,500 at the top, spins clockwise to LOSE A TURN
  j s36_round4 — S36 Round 4's wheel (scene 01's), from spaces.csv

REUSE MAP
  wheel — assets/wheel.py `Wheel` (layout from math/RULES.md, S44 Round 1)
  spin  — `Wheel.show_at_top` / `Wheel.spin` (speed profile: spin_rate)
  pointers — assets/wheel.py `Pointers`; `track` makes the flappers react to the pegs

Render:  render 95a --fast
"""
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from assets.wheel import Wheel, Pointers, LAYOUT, spaces_layout
from assets.intro_data import load


class WheelTest(WheelOfFortuneScene):

    def setup_scene(self):
        # the wheel the spin (i) starts from, on screen from its first frame; the
        # stills ignore it (each renders from an empty frame)
        self.wheel = Wheel().show_at_top(LAYOUT.index("$2,500"))
        self.pointers = Pointers(self.wheel)
        self.add(self.wheel, self.pointers)

    def _show(self, wheel):
        """A still's wheel, with its pointers."""
        self.add(wheel, Pointers(wheel))

    # a : the colourless wheel, static
    @still
    def static(self):
        self._show(Wheel())

    # b : the Wild Card taken
    @still
    def no_wild(self):
        self._show(Wheel(wild_card=False))

    # c : the MDW taken
    @still
    def no_mdw(self):
        self._show(Wheel(mdw=False))

    # d : a prize wedge on the wheel
    @still
    def prize(self):
        self._show(Wheel(prize=True))

    # e : Round 2's wheel
    @still
    def round2(self):
        self._show(Wheel(round=2))

    # f : Round 3's wheel
    @still
    def round3(self):
        self._show(Wheel(round=3))

    # g : Round 4's wheel
    @still
    def round4(self):
        self._show(Wheel(round=4))

    # h : Celebrity Wheel's four full Million Dollar Wedges
    @still
    def celebrity(self):
        self._show(Wheel(celebrity_mdw=True))

    # i : a spin, the wheel already on screen
    @subscene
    def spin(self):
        self.pointers.track(self.wheel)
        self.play(self.wheel.spin(LAYOUT.index("LOSE A TURN"), run_time=7))
        for at in self.pointers.take_hits():     # a tap each time a peg hits a flapper
            self.sfx("peg", at=at)

    # j : S36 Round 4's wheel (scene 01's), from spaces.csv via the intro cache
    @still
    def s36_round4(self):
        layout, colors, td = spaces_layout(load()["wheel"]["spaces"])
        self._show(Wheel(layout=layout, colors=colors, top_dollar_pos=td))
