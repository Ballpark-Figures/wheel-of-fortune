"""SCRATCH: spinning the wheel.

  a spin — the Round 1 wheel spins clockwise from one space to another

REUSE MAP
  wheel — assets/wheel.py `Wheel`; `show_at_top` / `spin` (speed profile: spin_rate)
  wheel in — plain FadeIn (no sibling scene yet)

Render:  render 94a --fast
"""
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from assets.wheel import Wheel, LAYOUT


class WheelSpin(WheelOfFortuneScene):
    """Beat map:
    spin — the wheel appears with the $2,500 at the top, then spins to LOSE A TURN
    """

    def _setup_spin(self):
        self.wheel = Wheel().show_at_top(LAYOUT.index("$2,500"))

    # a : one spin, start space to end space
    @subscene
    def spin(self):
        self._setup_spin()
        self.play(FadeIn(self.wheel), run_time=0.8)
        self.play(self.wheel.spin(LAYOUT.index("LOSE A TURN"), run_time=7))
