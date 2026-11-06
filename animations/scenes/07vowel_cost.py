"""Scene 07: what a vowel cost, then and now. FIRST HALF (a-d); e-i not built yet.

  a wheel     — the 1983 Round 1 wheel up from the bottom (STATIC STAND-IN: 06 is not
                built, so nothing of 06's is sent off yet; the user's call, 2026-11-06)
  b pie       — the wheel's words pop out, turn white and become a pie chart's labels;
                "Season 1 (1983-84)" comes in from the top
  c histogram — the pie's money wedges become the bottoms of Season 1's bars, the other
                rounds' parts grow on top, the non-money wedges go off, the axes come in
  d vowel     — a line at $250, labelled Vowel

The pie is the wheel itself: one wedge per space, where it sits on the wheel, each with
its own label (the user, 2026-11-06: "just want the words in the wheel to pop out of the
wheel, change color to white, and become labels for a pie chart"); no regrouping by value.

NUMBERS: all from assets/vowel_cost_cache.json (assets/vowel_cost_data.py): the wheel
from math/data/shared/wheel_layouts/spaces.csv (S1 Round 1); the histogram's counts from
wheel_values_cache.json (Rounds 1-4, $50 buckets below $1,000, one $1,000+ bar), and
Round 1's part of each bar by the same bucketing; the vowel's $250.

REUSE MAP
  wheel        — assets/wheel.py `Wheel` with `spaces_layout` (95j / scene 01's route),
                 no pointers
  wheel in (a) — up from DOWN * OFF with WHOOSH, as 05's sends (05tier_list.py:362)
  pie (b)      — bpkfigures.pie_chart `get_pie_chart`, callout labels (two columns with
                 leader lines: 24 labels round the rim collided), white; each space's
                 fill Transforms into its wedge, its label into its pie label; ring, pegs
                 and hub fade; MOVE sound (sounds.py), loudest mid-move
  title (b)    — 03j's look (crisp_text TITLE_SIZE bold white at TITLE_Y), as a
                 bpkfigures.style `CrispCounter` so e-h can count the season; in from the
                 top (the script's "coming in from the top")
  histogram (c)— bpkfigures.bar_graph `get_bar_chart` with 93's layout (93wheel_values_test
                 .py: centre, size, y_max 24, ticks); the wedges Transform into the bars'
                 Round 1 blocks, the rest grows from them (GrowFromEdge), axes and ticks
                 fade in; bars_up_sfx as they grow
  vowel (d)    — a Line from the axis at $250's x (the left edge of the $250 bucket), its
                 label crisp_text above; Create + FadeIn

FLAGGED (choices the script and the user did not settle):
  - bar colour LIGHT_TEAL (config.py: LIGHT_BLUE is the board's own blue); 93 used
    LIGHT_BLUE as a placeholder
  - the Vowel line is white, and sits at the $250 bucket's LEFT edge (the bars are $50
    buckets labelled by their lower end, so $250 is the boundary of the $200 and $250 bars)
  - no sound for the line drawing in (d)
  - the non-money wedges leave off the bottom

Render:  render 07a --fast
"""
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from bpkfigures.bar_graph import get_bar_chart
from bpkfigures.pie_chart import get_pie_chart
from bpkfigures.style import CrispCounter
from assets.wheel import Wheel, spaces_layout
from assets.vowel_cost_data import load, season_title

DATA = load()
SPACES = DATA["spaces"]
LABELS = DATA["labels"]
COUNTS = DATA["counts"]
R1_COUNTS = DATA["round1_counts"]
VOWEL_COST = DATA["vowel_cost"]
BUCKET = 50                            # wheel_values_data's: every bar below $1,000 is $50

OFF = 9.5                              # 05's: a shift that takes a thing off the frame
TITLE_Y, TITLE_SIZE = 3.5, 44          # 03j's title
TITLE_DROP = 1.5                       # how far above its place the title starts

PIE_CENTER = np.array([0, -0.45, 0])
PIE_RADIUS = 2.5
PIE_LABEL_SIZE = 24
PIE_LABEL_BUFF = 0.2
POP = 0.7                              # how far each word pops out past where it sat

# 93's histogram layout
CHART_CENTER = np.array([0.3, -0.45, 0])
CHART_WIDTH = 14.4
CHART_HEIGHT = 5.6
Y_MAX = 24
Y_TICKS = [0, 6, 12, 18, 24]
LABEL_SIZE = 16
TICK_SIZE = 22
BAR_COLOR = LIGHT_TEAL

VOWEL_LINE = (WHITE, 4)                # (colour, width)
VOWEL_OVERHANG = 0.3                   # the line runs this far above the chart's top
VOWEL_SIZE = 28


def _pie_label(value):
    """A space's pie label: "$1,000" for a value, the words as they are otherwise."""
    return f"${int(value):,}" if value.isdigit() else value


def _bucket(value):
    """The histogram bar a cash value falls in (wheel_values_data's bucketing)."""
    v = int(value)
    return len(LABELS) - 1 if v >= 1000 else LABELS.index(f"${v // BUCKET * BUCKET:,}")


def _space_to_wedge(wheel, i, fill, pie):
    """Wheel space i's fill into pie wedge i (the same angles: the pie is the wheel), as
    a true annular sector all the way: its inner edge closes in to the centre while it
    moves and resizes to the pie, and the pie's white edge comes in. A point-by-point
    Transform squeezed the spaces into thin strips on the way."""
    c0, r0, h0 = wheel.ring.get_center(), wheel.radius, wheel.hub_radius
    target = pie.sectors[i]
    color, stroke = fill.get_fill_color(), target.get_stroke_width()
    start_angle = wheel._edge_angle(i) - wheel.step

    def grow(m, a):
        m.become(AnnularSector(
            inner_radius=h0 * (1 - a), outer_radius=interpolate(r0, pie.radius, a),
            start_angle=start_angle, angle=wheel.step,
            arc_center=interpolate(c0, pie.pie_center, a), fill_color=color,
            fill_opacity=1, stroke_color=target.get_stroke_color(),
            stroke_width=stroke * a))

    return UpdateFromAlphaFunc(fill, grow, rate_func=smooth)


FLY_SHARE = 0.75                      # of a wedge's move: flying to its bar, rigid; the
                                       # rest squares it off into its block


def _wedge_to_block(sector, mid, block):
    """A pie wedge (pointing out along angle `mid`) into a bar's block, piece by piece
    rather than a point-by-point blob: it flies to the block turned upright (its rim
    at the top), stretched to the block's size and taking its colour, then squares off."""
    start = sector.copy()
    turn = (PI / 2 - mid + PI) % TAU - PI           # the short way round to upright
    target = block.get_center()

    def fly(m, a):
        m.become(start)
        m.rotate(turn * a, about_point=start.get_center())
        w = interpolate(m.width, block.width, a)
        h = interpolate(m.height, block.height, a)
        m.stretch_to_fit_width(w).stretch_to_fit_height(h)
        m.move_to(interpolate(start.get_center(), target, a))
        m.set_fill(interpolate_color(start.get_fill_color(), block.get_fill_color(), a))
        m.set_stroke(width=start.get_stroke_width() * (1 - a))

    return Succession(UpdateFromAlphaFunc(sector, fly, run_time=FLY_SHARE, rate_func=smooth),
                      Transform(sector, block, run_time=1 - FLY_SHARE))


class VowelCost(WheelOfFortuneScene):
    """BEAT MAP
    wheel     — the 1983 wheel up from the bottom (stand-in for 06's send-off)
    pie       — the words pop out and become the pie's labels; the title in from the top
    histogram — the wedges become the bars' Round 1 parts, the rest grows, axes in
    vowel     — the Vowel line at $250
    """

    def setup_scene(self):
        pass

    # a : the 1983 Round 1 wheel up from the bottom
    def _setup_wheel(self):
        layout, colors, td = spaces_layout(SPACES)
        self.wheel = Wheel(layout=layout, colors=colors, top_dollar_pos=td)
        self.wheel.shift(DOWN * OFF)

    @subscene
    def wheel(self):
        self._setup_wheel()
        self.whoosh_sfx(1.5)
        self.play(self.wheel.animate.shift(UP * OFF), run_time=1.5)

    # b : the wheel becomes a pie chart, its words the labels; the title in from the top
    def _setup_pie(self):
        w = self.wheel
        colors = [w._space_fills[i][0].get_fill_color() for i in range(len(SPACES))]
        self.pie = get_pie_chart(
            [1] * len(SPACES), colors=colors, labels=[_pie_label(s[0]) for s in SPACES],
            radius=PIE_RADIUS, center=PIE_CENTER, rotation=-w.step / 2,
            show_percent=False, label_color=WHITE, label_font_size=PIE_LABEL_SIZE,
            label_buff=PIE_LABEL_BUFF, label_mode="callout", leader_color=WHITE)
        self.season = ValueTracker(DATA["season"])
        self.title = CrispCounter("Season ", self.season, left=0, y=TITLE_Y,
                                  font_size=TITLE_SIZE, color=WHITE, weight=BOLD,
                                  fmt=season_title, align=ORIGIN)
        self.title.mob.shift(UP * TITLE_DROP)

    @subscene
    def pie(self):
        self._setup_pie()
        w, pie = self.wheel, self.pie
        # the words pop out of the wheel, white, as the ring, pegs and hub go
        pops = []
        for i, label in enumerate(w.labels):
            out = np.array([np.cos(w.space_angle(i)), np.sin(w.space_angle(i)), 0.0])
            pops.append(label.animate.shift(out * POP).set_color(WHITE)
                        .set_stroke(width=0, background=True))
        self.play(*pops, FadeOut(w.ring), FadeOut(w.pegs), FadeOut(w.hub),
                  run_time=0.8)
        # the spaces become wedges, the words their labels; the title comes in
        fills = [w._space_fills[i][0] for i in range(len(SPACES))]
        backing = [m for m in w.fills if all(m is not f for f in fills)]
        self.move_sfx(1.5)
        # (a callout label is VGroup(leader, text): the word becomes the text, the
        # leader fades in)
        self.play(*[_space_to_wedge(w, i, f, pie) for i, f in enumerate(fills)],
                  *[Transform(l, p[1]) for l, p in zip(w.labels, pie.labels)],
                  *[FadeIn(p[0]) for p in pie.labels],
                  *[FadeOut(b) for b in backing],
                  self.title.mob.animate.shift(DOWN * TITLE_DROP), run_time=1.5)
        self._only(self.title.mob, pie)
        self.wheel = None

    def _only(self, *mobs):
        """Clear the frame to exactly `mobs` (seamless: they are already where they end).
        A hard clear, since removing a transformed piece from its group leaves it on
        screen or restructures the group."""
        for m in list(self.mobjects):
            self.remove(m)
        self.add(*mobs)

    # c : the pie's wedges become the bars; the rest of each bar grows; the axes come in
    def _setup_histogram(self):
        text = lambda s: crisp_text(str(s), font_size=LABEL_SIZE, color=WHITE)
        tick = lambda s: crisp_text(str(s), font_size=TICK_SIZE, color=WHITE)
        self.chart = get_bar_chart(
            list(zip(LABELS, COUNTS)), center=CHART_CENTER, width=CHART_WIDTH,
            height=CHART_HEIGHT, y_max=Y_MAX, bar_color=BAR_COLOR, ink_color=WHITE,
            label_factory=text, x_axis=True, y_axis=True, y_ticks=Y_TICKS,
            y_tick_factory=tick)
        unit = CHART_HEIGHT / Y_MAX
        base = CHART_CENTER[1] - CHART_HEIGHT / 2
        # each Round 1 cash space's block, stacked in its bar in wheel order
        self.blocks, filled = {}, [0] * len(LABELS)
        for i, (value, kind, _) in enumerate(SPACES):
            if kind != "cash":
                continue
            k = _bucket(value)
            bar = self.chart.bars[k]
            self.blocks[i] = Rectangle(
                width=bar.width, height=unit, stroke_width=0, fill_color=BAR_COLOR,
                fill_opacity=1).move_to([bar.get_x(), base + (filled[k] + 0.5) * unit, 0])
            filled[k] += 1
        assert filled == R1_COUNTS
        # the other rounds' part of each bar, on top of Round 1's
        self.rest = VGroup(*[
            Rectangle(width=self.chart.bars[k].width, height=(c - r) * unit,
                      stroke_width=0, fill_color=BAR_COLOR, fill_opacity=1)
            .move_to([self.chart.bars[k].get_x(), base + (r + (c - r) / 2) * unit, 0])
            for k, (c, r) in enumerate(zip(COUNTS, R1_COUNTS)) if c > r])

    @subscene
    def histogram(self):
        self._setup_histogram()
        pie, chart = self.pie, self.chart
        anims, used = [], set()
        for i, (value, kind, _) in enumerate(SPACES):
            sector, label = pie.sectors[i], pie.labels[i]
            if kind != "cash":
                anims += [sector.animate.shift(DOWN * OFF), label.animate.shift(DOWN * OFF)]
                continue
            k = _bucket(value)
            anims += [_wedge_to_block(sector, pie.start[i] - pie.arc[i] / 2,
                                      self.blocks[i]),
                      Transform(label[1], chart.labels[k].copy()), FadeOut(label[0])]
            used.add(k)
        new_labels = [chart.labels[k] for k in range(len(LABELS)) if k not in used]
        grow = squish_rate_func(smooth, 0.35, 1)
        self.bars_up_sfx()
        self.play(*anims,
                  *[GrowFromEdge(r, DOWN, rate_func=grow) for r in self.rest],
                  *[FadeIn(m) for m in new_labels],
                  FadeIn(chart.x_axis), FadeIn(chart.y_axis), FadeIn(chart.yticks),
                  run_time=2.0)
        # the same picture as one chart, for e-h's morphs
        self._only(self.title.mob, chart)
        self.pie = self.blocks = self.rest = None

    # d : the Vowel line at $250
    def _setup_vowel(self):
        bars = self.chart.bars
        slot = bars[1].get_x() - bars[0].get_x()
        low = int(LABELS[0].lstrip("$").replace(",", ""))
        x = bars[0].get_x() - slot / 2 + (VOWEL_COST - low) / BUCKET * slot
        base = CHART_CENTER[1] - CHART_HEIGHT / 2
        top = base + CHART_HEIGHT + VOWEL_OVERHANG
        self.vowel_line = Line([x, base, 0], [x, top, 0], color=VOWEL_LINE[0],
                               stroke_width=VOWEL_LINE[1])
        self.vowel_label = crisp_text("Vowel", font_size=VOWEL_SIZE, color=WHITE)
        self.vowel_label.next_to(self.vowel_line, UP, buff=0.12)

    @subscene
    def vowel(self):
        self._setup_vowel()
        self.play(Create(self.vowel_line), run_time=0.8)
        self.play(FadeIn(self.vowel_label), run_time=0.5)
