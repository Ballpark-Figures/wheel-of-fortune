"""Scene 07: what a vowel cost in 1983, and how that changed.

  a wheel     — the 1983 Round 1 wheel up from the bottom (STATIC STAND-IN: 06 is not
                built, so nothing of 06's is sent off yet; the user's call, 2026-11-06)
  b pie       — in one move, the wheel's words fly out, turning white, to become a pie
                chart's labels, as the spaces become its wedges; "Season 1 (1983-84)" in
                from the top
  c histogram — each money wedge becomes a rectangle as it turns and moves into its bar;
                the other rounds' parts grow, the non-money wedges go off, the axes come
                in; then, in place, the blocks take the bars' colour
  d vowel     — a line at $250, labelled Vowel
  e to_1996   — season by season to 1996 (Season 14): the Vowel line splits into a gold
                line (real inflation) and an orange one (wheel inflation), its word gone
                as the move starts; at the end, both labelled
  f to_1999   — on to 1999 (Season 17), the labels gone during the move, back at its end
  g to_2014   — on to 2014 (Season 32), likewise
  h to_present— on to the present (Season 44), likewise
  i vowel_2026— a white line at $250, Vowel (2026)

Follows into talking head THE, so it ends with the chart up.

The pie is the wheel itself: one wedge per space, where it sits on the wheel, each with
its own label (the user, 2026-11-06); no regrouping by value.

NUMBERS: all from assets/vowel_cost_cache.json (assets/vowel_cost_data.py): the wheel
from math/data/shared/wheel_layouts/spaces.csv (S1 Round 1); each season's bars from
wheel_values_cache.json (Rounds 1-4, $50 buckets below $1,000, one $1,000+ bar), and
Round 1's part of Season 1's bars by the same bucketing; the vowel's $250; the gold line
($250 x October CPI / October 1983's, math/data/shared/cpi/) and the orange line ($250 x
the season's average wheel value / Season 1's), as that module defines them.

REUSE MAP
  wheel        — assets/wheel.py `Wheel` with `spaces_layout` (95j / scene 01's route),
                 no pointers
  wheel in (a) — up from DOWN * OFF with WHOOSH, as 05's sends (05tier_list.py:362)
  pie (b)      — bpkfigures.pie_chart `get_pie_chart`, callout labels (two columns with
                 leader lines: 24 labels round the rim collided), white, no wedge borders
                 (the user); each space a true annular sector closing to the pie
                 (`_space_to_wedge`), each word Transforming into its label; ring, pegs
                 and hub fade; MOVE sound (sounds.py), loudest mid-move
  title (b)    — 03j's look (crisp_text TITLE_SIZE bold white at TITLE_Y), as a
                 bpkfigures.style `CrispCounter` (counted in e-h, as 93's season counter);
                 in from the top (the script's "coming in from the top")
  histogram (c)— bpkfigures.bar_graph `get_bar_chart` with 93's layout (93wheel_values_test
                 .py: centre, size, y_max 24, ticks); each wedge morphs into its block by
                 matched outline points while it turns and moves (`_wedge_to_block`), the
                 rest grows from them (GrowFromEdge), axes and ticks fade in; bars_up_sfx
  evolve (e-h) — `morph_bar_chart` and the title's `count_anim`, one season a step, as
                 93's evolve (93wheel_values_test.py:89)
  lines (d-i)  — Lines from the axis; a value's x is its bar's middle for a value at the
                 bar's lower end ($250 the middle of the $250 bar: the user), $50 a slot;
                 labels crisp_text beside their line's top (`_place_labels`)

FLAGGED (choices the script and the user did not settle):
  - bar colour LIGHT_TEAL (config.py: LIGHT_BLUE is the board's own blue)
  - the Vowel line and the 2026 line are white; gold ACCENT_GOLD, orange ACCENT_ORANGE
  - CPI: Season 43 has no October (BLS never published October 2025) and Season 44's is
    not out yet, so both take September (vowel_cost_data `_cpi`); the module prints it
  - no sounds for the lines, the colour switch, or the season-by-season evolution
  - the non-money wedges leave off the bottom
  - the white Vowel line is gone once it splits (07i's "Add line for Vowel (2026)" reads
    as a new line at $250)

Render:  render 07a --fast
"""
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from bpkfigures.bar_graph import get_bar_chart, morph_bar_chart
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
SEASONS = {s["season"]: s for s in DATA["seasons"]}
BUCKET = 50                            # wheel_values_data's: every bar below $1,000 is $50
# where each evolve ends: the season starting in each year the script names
TO_1996, TO_1999, TO_2014 = (next(s for s in SEASONS.values() if s["first_year"] == y)
                             ["season"] for y in (1996, 1999, 2014))
PRESENT = max(SEASONS)

OFF = 9.5                              # 05's: a shift that takes a thing off the frame
TITLE_Y, TITLE_SIZE = 3.5, 44          # 03j's title
TITLE_DROP = 1.5                       # how far above its place the title starts

PIE_CENTER = np.array([0, -0.45, 0])
PIE_RADIUS = 2.5
PIE_LABEL_SIZE = 22
PIE_LABEL_BUFF = 0.2

# 93's histogram layout
CHART_CENTER = np.array([0.3, -0.6, 0])       # 93's, 0.15 lower: room for the line labels
CHART_WIDTH = 14.4
CHART_HEIGHT = 5.6
Y_MAX = 24
Y_TICKS = [0, 6, 12, 18, 24]
LABEL_SIZE = 16
TICK_SIZE = 22
BAR_COLOR = LIGHT_TEAL
BASE_Y = CHART_CENTER[1] - CHART_HEIGHT / 2

# the vowel lines: (colour, width, top y). Tops differ so the labels beside them never meet
LINE_WIDTH = 4
VOWEL_TOP = BASE_Y + CHART_HEIGHT + 0.3
REAL_LINE = (ACCENT_GOLD, BASE_Y + CHART_HEIGHT + 0.35)
WHEEL_LINE = (ACCENT_ORANGE, BASE_Y + CHART_HEIGHT + 0.85)
NOW_TOP = 1.7                          # the 2026 line: short, in the empty low-value bars
LINE_LABEL_SIZE = 24
LINE_LABEL_GAP = 0.12
REAL_LABEL = "Vowel (Real Inflation Adjusted)"
WHEEL_LABEL = "Vowel (Wheel Inflation Adjusted)"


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
    moves and resizes to the pie. A point-by-point Transform squeezed the spaces into
    thin strips on the way."""
    c0, r0, h0 = wheel.ring.get_center(), wheel.radius, wheel.hub_radius
    color = fill.get_fill_color()
    start_angle = wheel._edge_angle(i) - wheel.step

    def grow(m, a):
        m.become(AnnularSector(
            inner_radius=h0 * (1 - a), outer_radius=interpolate(r0, pie.radius, a),
            start_angle=start_angle, angle=wheel.step,
            arc_center=interpolate(c0, pie.pie_center, a), fill_color=color,
            fill_opacity=1, stroke_width=0))

    return UpdateFromAlphaFunc(fill, grow, rate_func=smooth)


ARC_POINTS = 24                        # outline samples along a wedge's arc / block's top
SIDE_POINTS = 8                        # ... along each other side


def _wedge_to_block(sector, mid, radius, block):
    """A pie wedge (pointing out along angle `mid`) into its bar's block: it turns
    upright and moves to the block while its outline morphs into the block's, point
    for point (arc to top edge, each straight side to a side, the tip widening into the
    bottom), so it is a rectangle when it lands. Its colour stays; the switch is after."""
    return _WedgeToBlock(sector, mid, radius, block)


class _WedgeToBlock(Animation):
    """_wedge_to_block's animation. The outlines are built in the wedge's own frame,
    upright (tip at the bottom), centred on the middle of its axis."""

    def __init__(self, sector, mid, radius, block, **kwargs):
        self.mid, self.radius, self.block = mid, radius, block
        super().__init__(sector, rate_func=smooth, **kwargs)

    def begin(self):
        m, r = self.mobject, self.radius
        half = PI / len(SPACES)                         # half a wedge's angle
        tip = np.array([0, -r / 2, 0])
        th = np.linspace(PI / 2 + half, PI / 2 - half, ARC_POINTS)
        top_left, top_right = tip + r * np.array([np.cos(th[0]), np.sin(th[0]), 0]), \
            tip + r * np.array([np.cos(th[-1]), np.sin(th[-1]), 0])
        s = np.linspace(0, 1, SIDE_POINTS + 1)[1:]
        wedge = ([tip + r * np.array([np.cos(t), np.sin(t), 0]) for t in th]
                 + [top_right + (tip - top_right) * u for u in s]
                 + [tip for _ in s]
                 + [tip + (top_left - tip) * u for u in s])
        w, h = self.block.width / 2, self.block.height / 2
        ul, ur, dr, dl = (np.array(p) for p in ([-w, h, 0], [w, h, 0], [w, -h, 0],
                                                 [-w, -h, 0]))
        rect = ([ul + (ur - ul) * u for u in np.linspace(0, 1, ARC_POINTS)]
                + [ur + (dr - ur) * u for u in s]
                + [dr + (dl - dr) * u for u in s]
                + [dl + (ul - dl) * u for u in s])
        self.wedge, self.rect = np.array(wedge), np.array(rect)
        self.turn = (self.mid - PI / 2 + PI) % TAU - PI    # upright to where it points
        out = np.array([np.cos(self.mid), np.sin(self.mid), 0])
        self.start = m.get_arc_center() + out * r / 2
        self.end = self.block.get_center()
        super().begin()

    def interpolate_mobject(self, alpha):
        pts = interpolate(self.wedge, self.rect, alpha)
        a = self.turn * (1 - alpha)
        rot = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
        pts = pts @ rot.T + interpolate(self.start, self.end, alpha)
        self.mobject.set_points_as_corners([*pts, pts[0]])


def _value_x(chart, value):
    """A dollar value's x on the chart: a bar's middle is the value at its lower end
    ($250 the middle of the $250 bar), $BUCKET a slot."""
    bars = chart.bars
    slot = bars[1].get_x() - bars[0].get_x()
    low = int(LABELS[0].lstrip("$").replace(",", ""))
    return bars[0].get_x() + (value - low) / BUCKET * slot


def _line(x, top, color):
    return Line([x, BASE_Y, 0], [x, top, 0], color=color, stroke_width=LINE_WIDTH)


class VowelCost(WheelOfFortuneScene):
    """BEAT MAP
    wheel      — the 1983 wheel up from the bottom (stand-in for 06's send-off)
    pie        — the words become the pie's labels, white, in one move; the title in
    histogram  — the wedges become the bars' Round 1 blocks, the rest grows, axes in; the
                 blocks take the bars' colour
    vowel      — the Vowel line at $250
    to_1996    — to Season 14, the line splitting gold and orange; both labelled
    to_1999    — to Season 17
    to_2014    — to Season 32
    to_present — to Season 44
    vowel_2026 — the Vowel (2026) line at $250
    """

    def setup_scene(self):
        pass

    def _only(self, *mobs):
        """Clear the frame to exactly `mobs` (seamless: they are already where they end).
        A hard clear, since removing a transformed piece from its group leaves it on
        screen or restructures the group."""
        for m in list(self.mobjects):
            self.remove(m)
        self.add(*mobs)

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
            stroke_width=0, show_percent=False, label_color=WHITE,
            label_font_size=PIE_LABEL_SIZE, label_buff=PIE_LABEL_BUFF,
            label_mode="callout", leader_color=WHITE)
        self.season = ValueTracker(DATA["season"])
        self.title = CrispCounter("Season ", self.season, left=0, y=TITLE_Y,
                                  font_size=TITLE_SIZE, color=WHITE, weight=BOLD,
                                  fmt=season_title, align=ORIGIN)
        self.title.mob.shift(UP * TITLE_DROP)

    @subscene
    def pie(self):
        self._setup_pie()
        w, pie = self.wheel, self.pie
        fills = [w._space_fills[i][0] for i in range(len(SPACES))]
        backing = [m for m in w.fills if all(m is not f for f in fills)]
        for label in w.labels:                  # outlines off, so they turn white whole
            label.set_stroke(width=0, background=True)
        # one move: the spaces close into wedges, the words fly out to be the labels
        # (a callout label is VGroup(leader, text): the word becomes the text, the leader
        # fades in), ring, pegs and hub go, the title comes in
        self.move_sfx(1.8)
        self.play(*[_space_to_wedge(w, i, f, pie) for i, f in enumerate(fills)],
                  *[Transform(l, p[1]) for l, p in zip(w.labels, pie.labels)],
                  *[FadeIn(p[0]) for p in pie.labels],
                  *[FadeOut(b) for b in backing],
                  FadeOut(w.ring), FadeOut(w.pegs), FadeOut(w.hub),
                  self.title.mob.animate.shift(DOWN * TITLE_DROP), run_time=1.8)
        self._only(self.title.mob, pie)
        self.wheel = None

    # c : the pie's wedges become the bars; the rest of each bar grows; the axes come in
    def _setup_histogram(self):
        self.chart = self._chart(DATA["season"])
        unit = CHART_HEIGHT / Y_MAX
        # each Round 1 cash space's block, stacked in its bar in wheel order
        self.blocks, filled = {}, [0] * len(LABELS)
        for i, (value, kind, _) in enumerate(SPACES):
            if kind != "cash":
                continue
            k = _bucket(value)
            bar = self.chart.bars[k]
            self.blocks[i] = Rectangle(width=bar.width, height=unit, stroke_width=0) \
                .move_to([bar.get_x(), BASE_Y + (filled[k] + 0.5) * unit, 0])
            filled[k] += 1
        assert filled == R1_COUNTS
        # the other rounds' part of each bar, on top of Round 1's
        self.rest = VGroup(*[
            Rectangle(width=self.chart.bars[k].width, height=(c - r) * unit,
                      stroke_width=0, fill_color=BAR_COLOR, fill_opacity=1)
            .move_to([self.chart.bars[k].get_x(), BASE_Y + (r + (c - r) / 2) * unit, 0])
            for k, (c, r) in enumerate(zip(COUNTS, R1_COUNTS)) if c > r])

    def _chart(self, season):
        text = lambda s: crisp_text(str(s), font_size=LABEL_SIZE, color=WHITE)
        tick = lambda s: crisp_text(str(s), font_size=TICK_SIZE, color=WHITE)
        return get_bar_chart(
            list(zip(LABELS, SEASONS[season]["counts"])), center=CHART_CENTER,
            width=CHART_WIDTH, height=CHART_HEIGHT, y_max=Y_MAX, bar_color=BAR_COLOR,
            ink_color=WHITE, label_factory=text, x_axis=True, y_axis=True,
            y_ticks=Y_TICKS, y_tick_factory=tick)

    @subscene
    def histogram(self):
        self._setup_histogram()
        pie, chart = self.pie, self.chart
        anims, used, moved = [], set(), []
        for i, (value, kind, _) in enumerate(SPACES):
            sector, label = pie.sectors[i], pie.labels[i]
            if kind != "cash":
                anims += [sector.animate.shift(DOWN * OFF), label.animate.shift(DOWN * OFF)]
                continue
            k = _bucket(value)
            anims += [_wedge_to_block(sector, pie.start[i] - pie.arc[i] / 2, pie.radius,
                                      self.blocks[i]),
                      Transform(label[1], chart.labels[k].copy()), FadeOut(label[0])]
            used.add(k)
            moved.append(sector)
        new_labels = [chart.labels[k] for k in range(len(LABELS)) if k not in used]
        grow = squish_rate_func(smooth, 0.55, 1)     # once the blocks are nearly in
        self.bars_up_sfx()
        self.play(*anims,
                  *[GrowFromEdge(r, DOWN, rate_func=grow) for r in self.rest],
                  *[FadeIn(m) for m in new_labels],
                  FadeIn(chart.x_axis), FadeIn(chart.y_axis), FadeIn(chart.yticks),
                  run_time=2.0)
        # in place, the blocks take the bars' colour
        self.play(*[m.animate.set_fill(BAR_COLOR) for m in moved], run_time=0.6)
        # the same picture as one chart, for the evolution
        self._only(self.title.mob, chart)
        self.pie = self.blocks = self.rest = None

    # d : the Vowel line at $250
    def _setup_vowel(self):
        x = _value_x(self.chart, VOWEL_COST)
        self.vowel_line = _line(x, VOWEL_TOP, WHITE)
        self.vowel_label = crisp_text("Vowel", font_size=LINE_LABEL_SIZE, color=WHITE)
        self.vowel_label.next_to(self.vowel_line, UP, buff=LINE_LABEL_GAP)

    @subscene
    def vowel(self):
        self._setup_vowel()
        self.play(Create(self.vowel_line), run_time=0.8)
        self.play(FadeIn(self.vowel_label), run_time=0.5)

    # ── the evolution, season by season (e-h) ───────────────────────────────────────

    def _line_x(self, season, which):
        return _value_x(self.chart, SEASONS[season][which])

    def _place_labels(self, season):
        """The gold and orange lines' labels for `season`, beside their lines' tops. The
        orange line stands taller and is the LEFT one wherever labels show (Seasons 14,
        17, 32, 44), so its label goes to its right, passing above the gold line's top;
        the gold one goes to its line's right if that fits the frame, else its left,
        where it must not cross the orange line. Each case is asserted."""
        right_edge = config.frame_x_radius - 0.15
        xr, xw = self._line_x(season, "real"), self._line_x(season, "wheel")
        assert xw < xr, f"the orange line is not the left one in Season {season}"
        real = crisp_text(REAL_LABEL, font_size=LINE_LABEL_SIZE, color=ACCENT_GOLD)
        wheel = crisp_text(WHEEL_LABEL, font_size=LINE_LABEL_SIZE, color=ACCENT_ORANGE)
        wheel.move_to([xw + LINE_LABEL_GAP + wheel.width / 2,
                       WHEEL_LINE[1] - wheel.height / 2, 0])
        y = REAL_LINE[1] - real.height / 2
        if xr + LINE_LABEL_GAP + real.width <= right_edge:
            real.move_to([xr + LINE_LABEL_GAP + real.width / 2, y, 0])
        else:
            real.move_to([xr - LINE_LABEL_GAP - real.width / 2, y, 0])
            assert real.get_left()[0] > xw, \
                f"the gold label crosses the orange line in Season {season}"
        assert wheel.get_bottom()[1] > REAL_LINE[1], "the orange label meets the gold line"
        assert real.get_bottom()[1] > BASE_Y + CHART_HEIGHT, "the gold label meets a bar"
        assert wheel.get_top()[1] < self.title.mob.get_bottom()[1], \
            "the orange label meets the title"
        for m in (real, wheel):
            assert abs(m.get_x()) + m.width / 2 <= right_edge, \
                f"a line label runs off the frame in Season {season}"
        return real, wheel

    def _evolve(self, to, run_time, leaving):
        """The chart, title and gold/orange lines, a season a step to Season `to`, each
        step `run_time` seconds; `leaving` (labels) fade as the move starts."""
        start = int(round(self.season.get_value()))
        fade = lambda t: smooth(min(1.0, 2 * t))       # gone in the first half-step
        for s in range(start + 1, to + 1):
            new = self._chart(s)
            extra = [FadeOut(m, rate_func=fade) for m in leaving] if s == start + 1 else []
            # each line to its x and height, in its colour (the first step of e takes
            # them from the white Vowel line)
            self.play(*morph_bar_chart(self.chart, new),
                      self.title.count_anim(s, flash="none"),
                      self.real_line.animate.put_start_and_end_on(
                          [self._line_x(s, "real"), BASE_Y, 0],
                          [self._line_x(s, "real"), REAL_LINE[1], 0])
                      .set_stroke(REAL_LINE[0]),
                      self.wheel_line.animate.put_start_and_end_on(
                          [self._line_x(s, "wheel"), BASE_Y, 0],
                          [self._line_x(s, "wheel"), WHEEL_LINE[1], 0])
                      .set_stroke(WHEEL_LINE[0]),
                      *extra, run_time=run_time)
            self.title.end_count()
            self.chart = new

    def _label_lines(self, run_time):
        self.real_label, self.wheel_label = self._place_labels(
            int(round(self.season.get_value())))
        self.play(FadeIn(self.real_label), FadeIn(self.wheel_label), run_time=run_time)

    # e : to 1996, the Vowel line splitting into gold and orange; both labelled at the end
    def _setup_to_1996(self):
        # the two lines start as the Vowel line, white, at its height; the first step
        # takes them to their colours and heights
        self.real_line = self.vowel_line.copy()
        self.wheel_line = self.vowel_line.copy()

    @subscene
    def to_1996(self):
        self._setup_to_1996()
        self.remove(self.vowel_line)
        self.add(self.real_line, self.wheel_line)
        step = 0.5      # every season the same length: one lockstep loop
        self._evolve(TO_1996, step, [self.vowel_label])
        self.vowel_line = self.vowel_label = None
        self._label_lines(0.5)

    # f : to 1999
    @subscene
    def to_1999(self):
        self._evolve(TO_1999, 0.5, [self.real_label, self.wheel_label])
        self._label_lines(0.5)

    # g : to 2014
    @subscene
    def to_2014(self):
        self._evolve(TO_2014, 0.4, [self.real_label, self.wheel_label])
        self._label_lines(0.5)

    # h : to the present
    @subscene
    def to_present(self):
        self._evolve(PRESENT, 0.4, [self.real_label, self.wheel_label])
        self._label_lines(0.5)

    # i : the Vowel (2026) line at $250
    def _setup_vowel_2026(self):
        self.now_line = _line(_value_x(self.chart, VOWEL_COST), NOW_TOP, WHITE)
        self.now_label = crisp_text("Vowel (2026)", font_size=LINE_LABEL_SIZE, color=WHITE)
        self.now_label.next_to(self.now_line, UP, buff=LINE_LABEL_GAP)

    @subscene
    def vowel_2026(self):
        self._setup_vowel_2026()
        self.play(Create(self.now_line), run_time=0.8)
        self.play(FadeIn(self.now_label), run_time=0.5)
