"""SCRATCH: the wheel, built up in stages.

  a static — the colourless S44 Round 1 wheel, outlines only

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
