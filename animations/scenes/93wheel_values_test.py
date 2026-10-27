"""SCRATCH: the wheel's default values, as a histogram evolving from Season 1 to Season 44.

  a show   — Season 1's histogram grows up from the axis, with its season label
  b evolve — the bars morph season by season to Season 44, the label ticking with them

Each bar counts the spaces carrying that default value (the value UNDERNEATH any special
wedge) over Rounds 1-4 together; every value of $1,000 or more is one bar. Spaces with no
value (BANKRUPT, LOSE A TURN, Free Spin / Free Play spaces) are not counted.

NUMBERS: all from assets/wheel_values_cache.json, written by assets/wheel_values_data.py
from math/data/shared/wheel_layouts/spaces.csv (see its README for sources and gaps;
S18-S19 Rounds 1-2 are the known-shaky seasons).

REUSE MAP
  bars, labels, y-ticks — bpkfigures.bar_graph `get_bar_chart` (fixed y_max so every
                          season shares one scale)
  bars in               — `grow_bars` with the labels and ticks faded in alongside
  season to season      — `morph_bar_chart`
  season label          — bpkfigures.style `CrispCounter`, its count run inside the morph
                          via `count_anim`
  colours               — LIGHT_BLUE bars, WHITE ink on the navy BG_COLOR (this video has
                          no chart yet to copy; a placeholder choice)

Render:  render 93a --fast
"""
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from bpkfigures.bar_graph import get_bar_chart, morph_bar_chart, grow_bars
from bpkfigures.style import CrispCounter, LIGHT_BLUE
from assets.wheel_values_data import load, season_text

DATA = load()
LABELS = DATA["labels"]
SEASONS = DATA["seasons"]
Y_MAX = 24
Y_TICKS = [0, 6, 12, 18, 24]
CHART_CENTER = np.array([0.3, -0.45, 0])
CHART_WIDTH = 14.4
CHART_HEIGHT = 5.6
LABEL_SIZE = 16     # at 18, "$1,000+" (0.93 wide) meets "$900" in a 0.76 slot
TICK_SIZE = 22
COUNTER_SIZE = 40
COUNTER_LEFT = -7.3
COUNTER_Y = 3.7


class WheelValuesTest(WheelOfFortuneScene):
    """BEAT MAP
    show   — Season 1's histogram grows in
    evolve — morph season by season to Season 44
    """

    def setup_scene(self):
        pass

    def _chart(self, k):
        """The histogram for SEASONS[k]."""
        items = list(zip(LABELS, SEASONS[k]["counts"]))
        text = lambda s: crisp_text(str(s), font_size=LABEL_SIZE, color=WHITE)
        tick = lambda s: crisp_text(str(s), font_size=TICK_SIZE, color=WHITE)
        return get_bar_chart(items, center=CHART_CENTER, width=CHART_WIDTH,
                             height=CHART_HEIGHT, y_max=Y_MAX, bar_color=LIGHT_BLUE,
                             ink_color=WHITE, label_factory=text, x_axis=True,
                             y_axis=True, y_ticks=Y_TICKS, y_tick_factory=tick)

    def _setup_show(self):
        self.chart = self._chart(0)
        self.season = ValueTracker(SEASONS[0]["season"])
        self.counter = CrispCounter("Season ", self.season, left=COUNTER_LEFT,
                                    y=COUNTER_Y, font_size=COUNTER_SIZE, color=WHITE,
                                    fmt=season_text)

    # a : Season 1's histogram grows in
    @subscene
    def show(self):
        self._setup_show()
        c = self.chart
        grow_bars(self, c.bars, 1.2, lag=0.04,
                  extra=[FadeIn(c.labels), FadeIn(c.x_axis), FadeIn(c.y_axis),
                         FadeIn(c.yticks), FadeIn(self.counter.mob)])

    # b : season by season to Season 44
    @subscene
    def evolve(self):
        step = 0.5     # every season the same length: one lockstep loop
        for k in range(1, len(SEASONS)):
            new = self._chart(k)
            self.play(*morph_bar_chart(self.chart, new),
                      self.counter.count_anim(SEASONS[k]["season"], flash="none"),
                      run_time=step)
            self.counter.end_count()
            self.chart = new
