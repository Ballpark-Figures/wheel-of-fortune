"""Scene 07: what a vowel cost in 1983, and how that changed.

  a wheel     — the 1983 Round 1 wheel up from the bottom, already at the pie's size and
                place, and "Season 1 (1983-84)" in from the top with it (the user moved
                the title here from b, 2026-11-06, so nothing changes size in b).
                STATIC STAND-IN: 06's last frame is not sent off yet (the user's call)
  b pie       — in one move, the wheel's words fly out, turning white, to become a pie
                chart's labels, as the spaces become its wedges
  c histogram — each money wedge becomes a rectangle as it turns and moves into its bar;
                the other rounds' parts grow, the non-money wedges go off, the axes come
                in; then, in place, the blocks take the bars' colour
  d vowel     — a gold line at $250, labelled Vowel
  e to_1996   — continuously to 1996 (Season 14): the Vowel line splits into the gold
                line (real inflation) and an orange one (wheel inflation), its word gone
                as the move starts; at the end, both labelled, each across four lines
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
  title (a)    — 03j's look (crisp_text TITLE_SIZE bold white at TITLE_Y), as a
                 bpkfigures.style `CrispCounter` (counted in e-h, as 93's season counter);
                 in from the top (the script's "coming in from the top")
  pie (b)      — bpkfigures.pie_chart `get_pie_chart`, callout labels (two columns with
                 leader lines: 24 labels round the rim collided), white, no wedge borders
                 (the user); each space a true annular sector closing to the pie
                 (`_space_to_wedge`), each word Transforming into its label; ring, pegs
                 and hub fade; MOVE sound (sounds.py), loudest mid-move
  histogram (c)— bpkfigures.bar_graph `get_bar_chart` with 93's layout and colour
                 (93wheel_values_test.py: centre, size, y_max 24, ticks, LIGHT_BLUE); each
                 wedge morphs into its block by matched outline points while it turns and
                 moves (`_wedge_to_block`), the rest grows from them (GrowFromEdge), axes
                 and ticks fade in; MOVE sound (the user, over the bar sound)
  evolve (e-h) — one continuous play a beat: the title's `count_anim` drives the season,
                 and updaters set each bar's height and each line's x from it, between
                 the two seasons either side (the user: continuous, not a stop a year)
  lines (d-i)  — Lines from the axis, all one height; a value's x is its bar's middle for
                 a value at the bar's lower end ($250 the middle of the $250 bar: the
                 user), $50 a slot; labels crisp_paragraph beside their line's top, the
                 left line's to its left and the right one's to its right (`_place_labels`)

FLAGGED (choices the script and the user did not settle):
  - the 2026 line is white
  - CPI: Season 43 has no October (BLS never published October 2025) and Season 44's is
    not out yet, so both take September (vowel_cost_data `_cpi`); the module prints it
  - no sounds for the lines, the colour switch, or the evolution
  - the non-money wedges leave off the bottom
  - once it splits, the Vowel line goes on as the gold line (07i's "Add line for Vowel
    (2026)" reads as a new line at $250)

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
SEASONS = {s["season"]: s for s in DATA["seasons"]}
BUCKET = 50                            # wheel_values_data's: every bar below $1,000 is $50
# where each evolve ends: the season starting in each year the script names
TO_1996, TO_1999, TO_2014 = (next(s for s in SEASONS.values() if s["first_year"] == y)
                             ["season"] for y in (1996, 1999, 2014))
PRESENT = max(SEASONS)

OFF = 9.5                              # 05's: a shift that takes a thing off the frame
TITLE_Y, TITLE_SIZE = 3.5, 44          # 03j's title
TITLE_DROP = 1.5                       # how far above its place the title starts

# The wheel is built at the pie's size and place, under the title from a on, so nothing
# changes size when it becomes the pie (the user, 2026-11-06)
PIE_CENTER = np.array([0, -0.45, 0])
PIE_RADIUS = 2.8                       # the spaces' outer radius, wheel and pie alike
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
BAR_COLOR = LIGHT_BLUE                 # 93's (the user: charts stay light blue)
BASE_Y = CHART_CENTER[1] - CHART_HEIGHT / 2

# the vowel lines, all one height (the user)
LINE_WIDTH = 4
LINE_TOP = BASE_Y + CHART_HEIGHT + 0.5
VOWEL_COLOR = ACCENT_GOLD              # the first line (the user), and the real one after
REAL_COLOR = ACCENT_GOLD
WHEEL_COLOR = ACCENT_ORANGE
NOW_COLOR = WHITE                      # 07i's Vowel (2026)
LINE_LABEL_SIZE = 22
LINE_LABEL_GAP = 0.12
# each across 4 lines (the user)
REAL_LABEL = ("Vowel", "(Real", "Inflation", "Adjusted)")
WHEEL_LABEL = ("Vowel", "(Wheel", "Inflation", "Adjusted)")
NOW_LABEL = ("Vowel", "(2026)")


def _pie_label(value):
    """A space's pie label: "$1,000" for a value, the words as they are otherwise."""
    return f"${int(value):,}" if value.isdigit() else value


def _bucket(value):
    """The histogram bar a cash value falls in (wheel_values_data's bucketing)."""
    v = int(value)
    return len(LABELS) - 1 if v >= 1000 else LABELS.index(f"${v // BUCKET * BUCKET:,}")


def _space_to_wedge(wheel, i, fill, pie):
    """Wheel space i's fill into pie wedge i (the same angles, centre and radius: the pie
    is the wheel), as a true annular sector all the way: its inner edge closes in to the
    centre. (A point-by-point Transform squeezed the spaces into thin strips.)"""
    c0, k, _ = wheel.pose()
    r0, h0 = wheel.radius * k, wheel.hub_radius * k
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
    """A pie wedge (pointing out along angle `mid`) into its bar's block: it turns to
    lie flat and moves to the block while its outline morphs into the block's, point for
    point: the arc into one SHORT side, the tip widening into the other, the two straight
    sides into the long top and bottom (the user, 2026-11-06). So it is a rectangle when
    it lands. It turns whichever way is shorter, to point right or left; its colour
    stays (the switch is after)."""
    return _WedgeToBlock(sector, mid, radius, block)


class _WedgeToBlock(Animation):
    """_wedge_to_block's animation. The outlines are built in the wedge's own frame,
    pointing right (tip at the left), centred on the middle of its axis; both run
    clockwise from the same corner."""

    def __init__(self, sector, mid, radius, block, **kwargs):
        self.mid, self.radius, self.block = mid, radius, block
        super().__init__(sector, rate_func=smooth, **kwargs)

    def begin(self):
        m, r = self.mobject, self.radius
        half = PI / len(SPACES)                         # half a wedge's angle
        tip = np.array([-r / 2, 0, 0])
        ray = lambda t: tip + r * np.array([np.cos(t), np.sin(t), 0])
        th = np.linspace(half, -half, ARC_POINTS)       # the arc, top to bottom
        arc_top, arc_bottom = ray(th[0]), ray(th[-1])
        s = np.linspace(0, 1, SIDE_POINTS + 1)[1:]
        wedge = ([ray(t) for t in th]
                 + [arc_bottom + (tip - arc_bottom) * u for u in s]
                 + [tip for _ in s]
                 + [tip + (arc_top - tip) * u for u in s])
        w, h = self.block.width / 2, self.block.height / 2
        ul, ur, dr, dl = (np.array(p) for p in ([-w, h, 0], [w, h, 0], [w, -h, 0],
                                                 [-w, -h, 0]))
        rect = ([ur + (dr - ur) * u for u in np.linspace(0, 1, ARC_POINTS)]
                + [dr + (dl - dr) * u for u in s]
                + [dl + (ul - dl) * u for u in s]
                + [ul + (ur - ul) * u for u in s])
        self.wedge, self.rect = np.array(wedge), np.array(rect)
        # lying flat: pointing right (0) or left (PI), whichever is nearer
        self.flat = 0.0 if np.cos(self.mid) >= 0 else PI
        self.turn = (self.mid - self.flat + PI) % TAU - PI
        out = np.array([np.cos(self.mid), np.sin(self.mid), 0])
        self.start = m.get_arc_center() + out * r / 2
        self.end = self.block.get_center()
        super().begin()

    def interpolate_mobject(self, alpha):
        pts = interpolate(self.wedge, self.rect, alpha)
        a = self.flat + self.turn * (1 - alpha)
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


def _line(x, color):
    return Line([x, BASE_Y, 0], [x, LINE_TOP, 0], color=color, stroke_width=LINE_WIDTH)


def _line_label(lines, color, align):
    return crisp_paragraph(*lines, font_size=LINE_LABEL_SIZE, color=color,
                           alignment=align)


class VowelCost(WheelOfFortuneScene):
    """BEAT MAP
    wheel      — the 1983 wheel up from the bottom at the pie's size, the title in with it
    pie        — the words become the pie's labels, white, in one move
    histogram  — the wedges become the bars' Round 1 blocks, the rest grows, axes in; the
                 blocks take the bars' colour
    vowel      — the gold Vowel line at $250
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

    # a : the 1983 Round 1 wheel up from the bottom, the title in from the top
    def _setup_wheel(self):
        layout, colors, td = spaces_layout(SPACES)
        self.wheel = Wheel(layout=layout, colors=colors, top_dollar_pos=td)
        self.wheel.scale(PIE_RADIUS / self.wheel.radius, about_point=ORIGIN)
        self.wheel.shift(PIE_CENTER + DOWN * OFF)
        self.season = ValueTracker(DATA["season"])
        self.title = CrispCounter("Season ", self.season, left=0, y=TITLE_Y,
                                  font_size=TITLE_SIZE, color=WHITE, weight=BOLD,
                                  fmt=season_title, align=ORIGIN)
        self.title.mob.shift(UP * TITLE_DROP)

    @subscene
    def wheel(self):
        self._setup_wheel()
        self.whoosh_sfx(1.5)
        self.play(self.wheel.animate.shift(UP * OFF),
                  self.title.mob.animate.shift(DOWN * TITLE_DROP), run_time=1.5)

    # b : the wheel becomes a pie chart, its words the labels
    def _setup_pie(self):
        w = self.wheel
        colors = [w._space_fills[i][0].get_fill_color() for i in range(len(SPACES))]
        self.pie = get_pie_chart(
            [1] * len(SPACES), colors=colors, labels=[_pie_label(s[0]) for s in SPACES],
            radius=PIE_RADIUS, center=PIE_CENTER, rotation=-w.step / 2,
            stroke_width=0, show_percent=False, label_color=WHITE,
            label_font_size=PIE_LABEL_SIZE, label_buff=PIE_LABEL_BUFF,
            label_mode="callout", leader_color=WHITE)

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
        # fades in), ring, pegs and hub go
        self.move_sfx(1.8)
        self.play(*[_space_to_wedge(w, i, f, pie) for i, f in enumerate(fills)],
                  *[Transform(l, p[1]) for l, p in zip(w.labels, pie.labels)],
                  *[FadeIn(p[0]) for p in pie.labels],
                  *[FadeOut(b) for b in backing],
                  FadeOut(w.ring), FadeOut(w.pegs), FadeOut(w.hub), run_time=1.8)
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
        self.move_sfx(2.0)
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

    # d : the gold Vowel line at $250
    def _setup_vowel(self):
        self.vowel_line = _line(_value_x(self.chart, VOWEL_COST), VOWEL_COLOR)
        self.vowel_label = crisp_text("Vowel", font_size=LINE_LABEL_SIZE,
                                      color=VOWEL_COLOR)
        self.vowel_label.next_to(self.vowel_line, UP, buff=LINE_LABEL_GAP)

    @subscene
    def vowel(self):
        self._setup_vowel()
        self.play(Create(self.vowel_line), run_time=0.8)
        self.play(FadeIn(self.vowel_label), run_time=0.5)

    # ── the evolution (e-h) ─────────────────────────────────────────────────────────

    def _at(self, v, key):
        """Season v (fractional) of a per-season quantity, between the seasons either
        side of it."""
        lo = int(np.floor(v))
        hi = min(lo + 1, PRESENT)
        f = v - lo
        a, b = SEASONS[lo][key], SEASONS[hi][key]
        if isinstance(a, list):
            return [interpolate(p, q, f) for p, q in zip(a, b)]
        return interpolate(a, b, f)

    def _set_frame(self, chart, real, wheel):
        """Every bar's height and both lines' x for the season the title shows now."""
        v = self.season.get_value()
        unit = CHART_HEIGHT / Y_MAX
        for bar, c in zip(chart.bars, self._at(v, "counts")):
            h = max(c * unit, 1e-3)
            bar.stretch_to_fit_height(h).move_to([bar.get_x(), BASE_Y + h / 2, 0])
        for line, key in ((real, "real"), (wheel, "wheel")):
            x = _value_x(chart, self._at(v, key))
            line.put_start_and_end_on([x, BASE_Y, 0], [x, LINE_TOP, 0])

    def _evolve(self, to, run_time, leaving, recolor=()):
        """One continuous move, chart, title and lines, to Season `to`: the title's count
        drives the season, and each frame sets the bars and lines from it. `leaving`
        (labels) fade as the move starts; `recolor`: (line, colour) pairs to colour
        alongside (e's split)."""
        chart, real, wheel = self.chart, self.real_line, self.wheel_line
        fade = squish_rate_func(smooth, 0, 0.1)          # gone as the move starts
        updater = lambda m: self._set_frame(chart, real, wheel)
        chart.add_updater(updater)
        self.play(self.title.count_anim(to, flash="none"),
                  *[FadeOut(m, rate_func=fade) for m in leaving],
                  # colour only (an .animate would also tween the points the updater sets)
                  *[UpdateFromAlphaFunc(
                      line, lambda m, a, c0=line.get_stroke_color(), c=c:
                      m.set_stroke(interpolate_color(c0, c, fade(a))))
                    for line, c in recolor],
                  run_time=run_time)
        self.title.end_count()
        chart.remove_updater(updater)
        self._set_frame(chart, real, wheel)              # exactly on the season

    def _place_labels(self, season):
        """The gold and orange lines' labels for `season`, beside their lines' tops: the
        left line's label to its left, the right one's to its right, so neither crosses
        the other line; each must keep clear of the bars, the title and the frame."""
        xr, xw = self._line_x(season, "real"), self._line_x(season, "wheel")
        left_is_real = xr < xw
        real = _line_label(REAL_LABEL, REAL_COLOR, "right" if left_is_real else "left")
        wheel = _line_label(WHEEL_LABEL, WHEEL_COLOR, "left" if left_is_real else "right")
        for label, x, side in ((real, xr, -1 if left_is_real else 1),
                               (wheel, xw, 1 if left_is_real else -1)):
            label.move_to([x + side * (LINE_LABEL_GAP + label.width / 2),
                           LINE_TOP - label.height / 2, 0])
        self._check_labels([real, wheel], season)
        return real, wheel

    def _line_x(self, season, which):
        return _value_x(self.chart, SEASONS[season][which])

    def _check_labels(self, labels, season):
        """Every line label inside the frame, under the title, and clear of every bar
        and of each other: a placement that fails stops the render."""
        edge = config.frame_x_radius - 0.15
        boxes = [(m.get_left()[0], m.get_right()[0], m.get_bottom()[1], m.get_top()[1])
                 for m in labels]
        bars = [(b.get_left()[0], b.get_right()[0], b.get_bottom()[1], b.get_top()[1])
                for b in self.chart.bars]
        meet = lambda p, q: p[0] < q[1] and q[0] < p[1] and p[2] < q[3] and q[2] < p[3]
        for k, (box, m) in enumerate(zip(boxes, labels)):
            assert -edge <= box[0] and box[1] <= edge, f"a label off the frame, S{season}"
            assert box[3] < self.title.mob.get_bottom()[1], f"a label meets the title, S{season}"
            assert not any(meet(box, b) for b in bars), f"a label meets a bar, S{season}"
            assert not any(meet(box, o) for o in boxes[k + 1:]), \
                f"two labels meet, S{season}"

    def _label_lines(self, run_time):
        self.real_label, self.wheel_label = self._place_labels(
            int(round(self.season.get_value())))
        self.play(FadeIn(self.real_label), FadeIn(self.wheel_label), run_time=run_time)

    # e : to 1996, the Vowel line splitting into gold and orange; both labelled at the end
    def _setup_to_1996(self):
        # the gold line goes on from the Vowel line; the orange one starts on top of it,
        # gold, and takes its colour as the move starts
        self.real_line = self.vowel_line
        self.wheel_line = self.vowel_line.copy()

    @subscene
    def to_1996(self):
        self._setup_to_1996()
        self.add(self.wheel_line)
        self._evolve(TO_1996, 5.0, [self.vowel_label],
                     recolor=[(self.wheel_line, WHEEL_COLOR)])
        self.vowel_line = self.vowel_label = None
        self._label_lines(0.5)

    # f : to 1999
    @subscene
    def to_1999(self):
        self._evolve(TO_1999, 2.0, [self.real_label, self.wheel_label])
        self._label_lines(0.5)

    # g : to 2014
    @subscene
    def to_2014(self):
        self._evolve(TO_2014, 5.0, [self.real_label, self.wheel_label])
        self._label_lines(0.5)

    # h : to the present
    @subscene
    def to_present(self):
        self._evolve(PRESENT, 4.0, [self.real_label, self.wheel_label])
        self._label_lines(0.5)

    # i : the Vowel (2026) line at $250, its label on the side away from the others
    def _setup_vowel_2026(self):
        x = _value_x(self.chart, VOWEL_COST)
        self.now_line = _line(x, NOW_COLOR)
        self.now_label = _line_label(NOW_LABEL, NOW_COLOR, "right")
        self.now_label.move_to([x - LINE_LABEL_GAP - self.now_label.width / 2,
                                LINE_TOP - self.now_label.height / 2, 0])
        self._check_labels([self.now_label, self.real_label, self.wheel_label], PRESENT)

    @subscene
    def vowel_2026(self):
        self._setup_vowel_2026()
        self.play(Create(self.now_line), run_time=0.8)
        self.play(FadeIn(self.now_label), run_time=0.5)
