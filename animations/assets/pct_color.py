"""A % coloured by its value: 0% LIGHT_RED to 100% LIGHT_GREEN, through orange and yellow.

Scene 10's tables (the user, 2026-11-10: red to green; the stops are tier_list's `_rainbow`'s),
shared so 11's table colours its percentages the same way.
"""
from manim import interpolate_color
from config import LIGHT_RED, LIGHT_ORANGE, LIGHT_YELLOW, LIGHT_GREEN

PCT_STOPS = [LIGHT_RED, LIGHT_ORANGE, LIGHT_YELLOW, LIGHT_GREEN]


def pct_color(v, lo=0.0, hi=100.0):
    """The colour for `v` percent: LIGHT_RED at `lo` and below, LIGHT_GREEN at `hi` and above."""
    seg = min(max((v - lo) / (hi - lo), 0.0), 1.0) * (len(PCT_STOPS) - 1)
    i = min(int(seg), len(PCT_STOPS) - 2)
    return interpolate_color(PCT_STOPS[i], PCT_STOPS[i + 1], seg - i)
