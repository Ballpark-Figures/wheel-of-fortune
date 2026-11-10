"""A % coloured red to green: wordle's `win_color` (wordle assets/strategy_line.py:73), as
scene 10's tables use it (10mystery.py, copied verbatim there), shared so 11's table can call
it rather than hold a third copy.
"""
import colorsys
import math

from manim import ManimColor
from config import LIGHT_RED, LIGHT_GREEN

WIN_LOW, WIN_HIGH = LIGHT_RED, LIGHT_GREEN
TABLE_MID = 0.5


def win_color(rate, mid=TABLE_MID):
    """wordle's: a rate (0..1) on the red -> green scale, halfway at `mid`, via a power
    law in the loss rate, interpolated round the hue wheel."""
    p = math.log(0.5) / math.log(1 - mid)
    t = 1 - (1 - rate) ** p
    (h0, s0, v0), (h1, s1, v1) = (colorsys.rgb_to_hsv(*ManimColor(c).to_rgb())
                                  for c in (WIN_LOW, WIN_HIGH))
    hsv = [a + (b - a) * t for a, b in ((h0, h1), (s0, s1), (v0, v1))]
    return ManimColor.from_rgb(colorsys.hsv_to_rgb(*hsv))
