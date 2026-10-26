"""SCRATCH: the wheel, built up in stages.

  a static  — the S44 Round 1 wheel
  b sparkle — the same, with glitter on the Wild Card, Top Dollar and MDW
  c sheen   — the same, with a metallic sheen on them instead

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

    # b : the wheel with glitter on its sparkly spaces
    @still
    def sparkle(self):
        self.add(Wheel(sparkle=True))

    # c : the wheel with a sheen on its sparkly spaces
    @still
    def sheen(self):
        self.add(Wheel(sheen=True))
