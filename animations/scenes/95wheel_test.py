"""SCRATCH: the wheel, built up in stages.

  a static    — the S44 Round 1 wheel
  b no_wild   — the Wild Card taken, its $500 uncovered
  c no_mdw    — the MDW and its BANKRUPTs taken, a pink $500 uncovered
  d prize     — a dark blue PRIZE wedge on the purple $500 after the red $800

REUSE MAP
  wheel — assets/wheel.py `Wheel` (layout from math/RULES.md, S44 Round 1)

Render:  render 95a --fast
"""
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from assets.wheel import Wheel


class WheelTest(WheelOfFortuneScene):

    # a : the colourless wheel, static
    @still
    def static(self):
        self.add(Wheel())

    # b : the Wild Card taken
    @still
    def no_wild(self):
        self.add(Wheel(wild_card=False))

    # c : the MDW taken
    @still
    def no_mdw(self):
        self.add(Wheel(mdw=False))

    # d : a prize wedge on the wheel
    @still
    def prize(self):
        self.add(Wheel(prize=True))
