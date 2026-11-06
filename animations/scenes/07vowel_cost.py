"""Scene 07: what a vowel cost in 1983, and how that changed.

  a wheel     — 06's last frame off the top as the 1983 Round 1 wheel, already at the
                pie's size and place, comes up from the bottom with "Season 1 (1983-84)"
                (the user moved the title here from b, 2026-11-06, and has it come up
                with the wheel, so nothing changes size in b)
  b pie       — in one move, the wheel's words fly out, turning white, to become a pie
                chart's labels, as the spaces become its wedges
  c histogram — each money wedge becomes a rectangle as it turns and moves into its bar;
                the other rounds' parts grow, the non-money wedges go off, the axes come
                in; then, in place, the blocks take the bars' colour
  d vowel     — a gold line at $250, labelled Vowel
  e to_1996   — continuously to 1996 (Season 14): the Vowel line splits into the gold
                line (real inflation) and an orange one (wheel inflation), its word gone
                as the move starts and both lines' labels (four lines each) in at once,
                riding their lines from then on
  f to_1999   — on to 1999 (Season 17)
  g to_2014   — on to 2014 (Season 32)
  h to_present— on to the present (Season 44)
  i vowel_2026— a white line at $250, Vowel (2026)

Follows 06 directly and ends into talking head THE, so it ends with the chart up.

06'S LAST FRAME IS A STILL, assets/vowel_cost_06_end.png: 06 is a 3D scene whose end is
seen through its camera (overhead, zoomed), which this 2D scene cannot rebuild, so it opens
on a picture of that frame, full-frame, and sends it off the top. IT GOES STALE WHEN 06x
CHANGES. Refresh it from a 1080p render of 06x (from animations/scenes/):
    render 06x --frames "-0.02" --extract
    cp media/videos/06vowels_consonants/1080p60/frames/06x_numbers_end0.02.png ../assets/vowel_cost_06_end.png
then render 07 with --recompute (the snapshot cache does not see a changed .png).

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
  06 off, wheel in (a) — 06's still off the top as the wheel comes up from DOWN * OFF,
                 with WHOOSH, as 05's sends (05tier_list.py:362)
  title (a)    — 03j's look (crisp_text TITLE_SIZE bold white at TITLE_Y), as a
                 bpkfigures.style `CrispCounter` (counted in e-h, as 93's season counter);
                 up with the wheel (the user, over the script's "coming in from the top")
  pie (b)      — bpkfigures.pie_chart `get_pie_chart`, callout labels (two columns with
                 leader lines, evenly spaced, `callout_even`: 24 labels round the rim
                 collided), white, no wedge borders
                 (the user); each space a true annular sector growing in over the hub
                 (`_space_to_wedge`); each CHARACTER of each word moving, turning upright
                 and going white on its own (`_glyph_move`); the rim and pegs shrinking
                 from the outside in (`_rim_shrinks`); MOVE sound (sounds.py), mid-move
  histogram (c)— bpkfigures.bar_graph `get_bar_chart` with 93's layout and colour
                 (93wheel_values_test.py: centre, size, y_max 24, ticks, LIGHT_BLUE); each
                 wedge morphs into its block by matched outline points while it turns and
                 moves (`_wedge_to_block`), the block as tall as the rounds whose wheel
                 has it too (vowel_cost_data `round1_weights`); what no Round 1 space
                 accounts for grows from them (GrowFromEdge), axes and ticks fade in;
                 MOVE sound (the user, over the bar sound)
  evolve (e-h) — one continuous play a beat: the title's `count_anim` drives the season,
                 and updaters set each bar's height and each line's x from it, between
                 the two seasons either side (the user: continuous, not a stop a year)
  lines (d-i)  — Lines from the axis, all one height; a value's x is its bar's middle for
                 a value at the bar's lower end ($250 the middle of the $250 bar: the
                 user), $50 a slot; labels crisp_paragraph beside their line's top, real
                 on its right and wheel on its left, in from the start of e and riding the
                 lines (the user); checked clear of the bars at every season

FLAGGED (choices the script and the user did not settle):
  - the 2026 line is white
  - CPI: Season 43 has no October (BLS never published October 2025) and Season 44's is
    not out yet, so both take September (vowel_cost_data `_cpi`); the module prints it
  - no sounds for the colour switch or the evolution; both lines drawn in (d, i) take
    06's straight-line sound, LINE50_DRAW, over its length (the user's call)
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
from assets.wheel import Wheel, spaces_layout, RING_WIDTH
from assets.vowel_cost_data import load, season_title

END_06 = Path(__file__).resolve().parent.parent / "assets" / "vowel_cost_06_end.png"

DATA = load()
SPACES = DATA["spaces"]
LABELS = DATA["labels"]
COUNTS = DATA["counts"]
R1_COUNTS = DATA["round1_counts"]
R1_WEIGHTS = DATA["round1_weights"]   # how many rounds each Round 1 space counts for
REST_COUNTS = DATA["rest_counts"]     # what no Round 1 space accounts for, per bar
VOWEL_COST = DATA["vowel_cost"]
SEASONS = {s["season"]: s for s in DATA["seasons"]}
BUCKET = 50                            # wheel_values_data's: every bar below $1,000 is $50
# where each evolve ends: the season starting in each year the script names
TO_1996, TO_1999, TO_2014 = (next(s for s in SEASONS.values() if s["first_year"] == y)
                             ["season"] for y in (1996, 1999, 2014))
PRESENT = max(SEASONS)

OFF = 9.5                              # 05's: a shift that takes a thing off the frame
TITLE_Y, TITLE_SIZE = 3.5, 44          # 03j's title

# The wheel is built at the pie's size and place, under the title from a on, so nothing
# changes size when it becomes the pie (the user, 2026-11-06)
PIE_CENTER = np.array([0, -0.45, 0])
PIE_RADIUS = 2.8                       # the spaces' outer radius, wheel and pie alike
PIE_LABEL_SIZE = 22
PIE_LABEL_BUFF = 0.2

# 93's histogram layout
# 93's layout, but 0.6 shorter with the same base (-3.4): room above the tallest bar (24)
# for the line labels, which ride the lines over any bar
CHART_CENTER = np.array([0.3, -0.9, 0])
CHART_WIDTH = 14.4
CHART_HEIGHT = 5.0
Y_MAX = 24
Y_TICKS = [0, 6, 12, 18, 24]
LABEL_SIZE = 16
TICK_SIZE = 22
BAR_COLOR = LIGHT_BLUE                 # 93's (the user: charts stay light blue)
BASE_Y = CHART_CENTER[1] - CHART_HEIGHT / 2

# the vowel lines, all one height (the user)
LINE_WIDTH = 4
LINE_TOP = BASE_Y + CHART_HEIGHT + 1.35  # a four-line label hangs from it, above every bar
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
    """A space's pie label: "$1000" for a value, as the wheel prints it, no comma (the
    user); the words as they are otherwise."""
    return f"${int(value)}" if value.isdigit() else value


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


def _glyphs(mob):
    """A label's characters, in reading order: its leaf shapes, less the invisible
    spacers a stacked label puts between words."""
    return [m for m in mob.family_members_with_points()
            if not (isinstance(m, Rectangle) and m.get_fill_opacity() == 0)]


def _glyph_move(src, tgt, turn):
    """One character of a wheel label to its place in the pie label, on its own: it
    moves, turns upright (by `turn`, the short way) and takes the target's size and
    shape (a widened letter narrows, and loses the outline the wheel gives a narrowed
    one to keep its strokes thick), going white on the way. Both shapes are taken about
    their own centres, so the first frame is exactly where the character sat."""
    c0, c1 = src.get_center(), tgt.get_center()
    upright = src.copy().rotate(-turn, about_point=c0).shift(-c0)
    target = tgt.copy().shift(-c1)
    upright.align_points(target)
    a_pts, b_pts = upright.points.copy(), target.points.copy()
    col0 = src.get_fill_color()
    w0, w1 = src.get_stroke_width(), tgt.get_stroke_width()

    def move(m, a):
        m.set_points(interpolate(a_pts, b_pts, a))
        m.rotate(turn * (1 - a), about_point=ORIGIN)
        m.shift(interpolate(c0, c1, a))
        color = interpolate_color(col0, WHITE, a)
        m.set_fill(color, opacity=1)
        m.set_stroke(color, width=interpolate(w0, w1, a))

    return UpdateFromAlphaFunc(src, move, rate_func=smooth)


class VowelCost(WheelOfFortuneScene):
    """BEAT MAP
    wheel      — the 1983 wheel up from the bottom at the pie's size, the title with it
    pie        — the wedges fill the centre, the rim shrinks away, each character of each
                 word moves on its own to be the pie's labels, white
    histogram  — each wedge becomes its bar's block for every round it is on; the rest
                 grows, axes in; the blocks take the bars' colour
    vowel      — the gold Vowel line at $250
    to_1996    — to Season 14, the line splitting gold and orange, each labelled at once
    to_1999    — to Season 17
    to_2014    — to Season 32
    to_present — to Season 44
    vowel_2026 — the Vowel (2026) line at $250
    """

    def setup_scene(self):
        # 06's last frame, on screen from the first frame (06 is a 3D scene, so its end
        # is carried over as a still: see the docstring)
        self.end_06 = ImageMobject(str(END_06))
        self.end_06.set_resampling_algorithm(RESAMPLING_ALGORITHMS["linear"])
        self.end_06.scale_to_fit_width(2 * config.frame_x_radius).move_to(ORIGIN)
        self.add(self.end_06)

    def _only(self, *mobs):
        """Clear the frame to exactly `mobs` (seamless: they are already where they end).
        A hard clear, since removing a transformed piece from its group leaves it on
        screen or restructures the group."""
        for m in list(self.mobjects):
            self.remove(m)
        self.add(*mobs)

    # a : the 1983 Round 1 wheel and the title, up from the bottom together
    def _setup_wheel(self):
        layout, colors, td = spaces_layout(SPACES)
        self.wheel = Wheel(layout=layout, colors=colors, top_dollar_pos=td)
        self.wheel.scale(PIE_RADIUS / self.wheel.radius, about_point=ORIGIN)
        self.wheel.shift(PIE_CENTER + DOWN * OFF)
        self.season = ValueTracker(DATA["season"])
        self.title = CrispCounter("Season ", self.season, left=0, y=TITLE_Y,
                                  font_size=TITLE_SIZE, color=WHITE, weight=BOLD,
                                  fmt=season_title, align=ORIGIN)
        self.title.mob.shift(DOWN * OFF)

    @subscene
    def wheel(self):
        self._setup_wheel()
        self.whoosh_sfx(1.5)
        self.play(self.end_06.animate.shift(UP * OFF),
                  self.wheel.animate.shift(UP * OFF),
                  self.title.mob.animate.shift(UP * OFF), run_time=1.5)
        self.remove(self.end_06)
        self.end_06 = None

    # b : the wheel becomes a pie chart, its words the labels
    def _setup_pie(self):
        w = self.wheel
        colors = [w._space_fills[i][0].get_fill_color() for i in range(len(SPACES))]
        self.pie = get_pie_chart(
            [1] * len(SPACES), colors=colors, labels=[_pie_label(s[0]) for s in SPACES],
            radius=PIE_RADIUS, center=PIE_CENTER, rotation=-w.step / 2,
            stroke_width=0, show_percent=False, label_color=WHITE,
            label_font_size=PIE_LABEL_SIZE, label_buff=PIE_LABEL_BUFF,
            label_mode="callout", leader_color=WHITE, callout_even=True)

    def _word_moves(self, i):
        """Space i's label, character by character, into its pie label; a comma the
        wheel never printed would fade in (none now: the labels print no commas)."""
        w, text = self.wheel, self.pie.labels[i][1]
        src = _glyphs(w.labels[i])
        tgt = _glyphs(text)
        chars = _pie_label(SPACES[i][0]).replace(" ", "")
        assert len(chars) == len(tgt), f"space {i}: {len(tgt)} glyphs for {chars!r}"
        keep = [g for g, ch in zip(tgt, chars) if ch != ","]
        assert len(src) == len(keep), \
            f"space {i}: {len(src)} wheel characters for {len(keep)} in {chars!r}"
        turn = (w.space_angle(i) - PI / 2 + PI) % TAU - PI   # the short way upright
        return ([_glyph_move(s, t, turn) for s, t in zip(src, keep)]
                + [FadeIn(g.copy()) for g, ch in zip(tgt, chars) if ch == ","])

    def _rim_shrinks(self):
        """The silver rim and its pegs, shrinking from the outside in onto the wedges."""
        w = self.wheel
        c, k, _ = w.pose()
        r, width = w.radius * k, RING_WIDTH * k
        pegs = [(p, p.get_center(), p.width) for p in w.pegs]

        def shrink(m, a):
            m.become(Annulus(inner_radius=r, outer_radius=r + width * (1 - a) + 1e-4,
                             fill_color=RING_SILVER, fill_opacity=1, stroke_width=0)
                     .move_to(c))

        def pegs_in(m, a):
            for p, p0, d in pegs:
                out = p0 - c
                p.set_width(max(d * (1 - a), 1e-4))
                p.move_to(c + out / np.linalg.norm(out) * (r + width * (1 - a) / 2))

        return [UpdateFromAlphaFunc(w.ring, shrink, rate_func=smooth),
                UpdateFromAlphaFunc(w.pegs, pegs_in, rate_func=smooth)]

    @subscene
    def pie(self):
        self._setup_pie()
        w, pie = self.wheel, self.pie
        fills = [w._space_fills[i][0] for i in range(len(SPACES))]
        backing = [m for m in w.fills if all(m is not f for f in fills)]
        # the hub stays, under the wedges, which grow in over it
        w.remove(w.hub)
        w.add_to_back(w.hub)
        for label in w.labels:                  # outlines off, so they turn white whole
            label.set_stroke(width=0, background=True)
        # one move: the wedges fill the centre, the rim shrinks onto them, each word's
        # characters fly out on their own to be its label, the leaders fade in
        self.move_sfx(1.8)
        self.play(*[_space_to_wedge(w, i, f, pie) for i, f in enumerate(fills)],
                  *[a for i in range(len(SPACES)) for a in self._word_moves(i)],
                  *[FadeIn(p[0]) for p in pie.labels],
                  *[FadeOut(b) for b in backing],
                  *self._rim_shrinks(), run_time=1.8)
        self._only(self.title.mob, pie)
        self.wheel = None

    # c : each wedge becomes its bar's block for every round it is on; the rest grows
    def _setup_histogram(self):
        self.chart = self._chart(DATA["season"])
        unit = CHART_HEIGHT / Y_MAX
        # each Round 1 cash space's block, as tall as the rounds it counts for, stacked in
        # its bar in wheel order
        self.blocks, filled = {}, [0] * len(LABELS)
        for i, (value, kind, _) in enumerate(SPACES):
            if kind != "cash":
                continue
            k, n = _bucket(value), R1_WEIGHTS[i]
            bar = self.chart.bars[k]
            self.blocks[i] = Rectangle(width=bar.width, height=n * unit, stroke_width=0) \
                .move_to([bar.get_x(), BASE_Y + (filled[k] + n / 2) * unit, 0])
            filled[k] += n
        assert [f + r for f, r in zip(filled, REST_COUNTS)] == COUNTS
        # what no Round 1 space accounts for, on top
        self.rest = VGroup(*[
            Rectangle(width=self.chart.bars[k].width, height=r * unit,
                      stroke_width=0, fill_color=BAR_COLOR, fill_opacity=1)
            .move_to([self.chart.bars[k].get_x(), BASE_Y + (f + r / 2) * unit, 0])
            for k, (f, r) in enumerate(zip(filled, REST_COUNTS)) if r > 0])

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
        # beside the line's top, on its right, where the gold label will sit
        self.vowel_label.next_to(self.vowel_line.get_end(), RIGHT, buff=LINE_LABEL_GAP)
        self.vowel_label.align_to(self.vowel_line.get_end(), UP)

    @subscene
    def vowel(self):
        self._setup_vowel()
        self.sfx(LINE50_DRAW[0], gain=LINE50_DRAW[1])    # 06's straight-line sound (06v)
        self.play(Create(self.vowel_line), run_time=0.24)    # LINE50_DRAW's length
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

    def _place_labels(self, xr, xw):
        """The two lines' labels beside their tops: real (gold) on its line's right,
        wheel (orange) on its line's left (the user)."""
        r, w = self.real_label, self.wheel_label
        r.move_to([xr + LINE_LABEL_GAP + r.width / 2, LINE_TOP - r.height / 2, 0])
        w.move_to([xw - LINE_LABEL_GAP - w.width / 2, LINE_TOP - w.height / 2, 0])

    def _set_frame(self):
        """Every bar's height, both lines' x and their labels for the season the title
        shows now."""
        v = self.season.get_value()
        unit = CHART_HEIGHT / Y_MAX
        for bar, c in zip(self.chart.bars, self._at(v, "counts")):
            h = max(c * unit, 1e-3)
            bar.stretch_to_fit_height(h).move_to([bar.get_x(), BASE_Y + h / 2, 0])
        xr = _value_x(self.chart, self._at(v, "real"))
        xw = _value_x(self.chart, self._at(v, "wheel"))
        self.real_line.put_start_and_end_on([xr, BASE_Y, 0], [xr, LINE_TOP, 0])
        self.wheel_line.put_start_and_end_on([xw, BASE_Y, 0], [xw, LINE_TOP, 0])
        self._place_labels(xr, xw)

    def _evolve(self, to, run_time, also=()):
        """One continuous move, chart, title, lines and their labels, to Season `to`: the
        title's count drives the season, and each frame sets the rest from it. `also`:
        animations alongside (e's split)."""
        updater = lambda m: self._set_frame()
        self.chart.add_updater(updater)
        self.play(self.title.count_anim(to, flash="none"), *also, run_time=run_time)
        self.title.end_count()
        self.chart.remove_updater(updater)
        self._set_frame()                                # exactly on the season

    def _check_labels(self, labels):
        """Every line label inside the frame, under the title, and clear of every bar
        and of each other, at every season from 1 to the present (they ride the lines
        between): a placement that fails stops the render. Leaves the frame at the
        season it found it."""
        edge = config.frame_x_radius - 0.15
        meet = lambda p, q: p[0] < q[1] and q[0] < p[1] and p[2] < q[3] and q[2] < p[3]
        box = lambda m: (m.get_left()[0], m.get_right()[0], m.get_bottom()[1],
                         m.get_top()[1])
        now = self.season.get_value()
        for s in range(DATA["season"], PRESENT + 1):
            self.season.set_value(s)
            self._set_frame()
            boxes = [box(m) for m in labels]
            bars = [box(b) for b in self.chart.bars]
            for k, b in enumerate(boxes):
                assert -edge <= b[0] and b[1] <= edge, f"a label off the frame, S{s}"
                assert b[3] < self.title.mob.get_bottom()[1], f"a label meets the title, S{s}"
                assert not any(meet(b, q) for q in bars), f"a label meets a bar, S{s}"
        self.season.set_value(now)
        self._set_frame()

    # e : to 1996, the Vowel line splitting into gold and orange, each labelled at once
    def _setup_to_1996(self):
        # the gold line goes on from the Vowel line; the orange one starts on top of it,
        # gold, and takes its colour as the move starts
        self.real_line = self.vowel_line
        self.wheel_line = self.vowel_line.copy()
        self.real_label = _line_label(REAL_LABEL, REAL_COLOR, "left")
        self.wheel_label = _line_label(WHEEL_LABEL, WHEEL_COLOR, "right")
        self._check_labels([self.real_label, self.wheel_label])

    @subscene
    def to_1996(self):
        self._setup_to_1996()
        self.add(self.wheel_line)
        quick = squish_rate_func(smooth, 0, 0.1)         # as the move starts
        c0 = self.wheel_line.get_stroke_color()
        self._evolve(TO_1996, 5.0, also=[
            FadeOut(self.vowel_label, rate_func=quick),
            FadeIn(self.real_label, rate_func=quick),
            FadeIn(self.wheel_label, rate_func=quick),
            # colour only (an .animate would also tween the points the updater sets)
            UpdateFromAlphaFunc(self.wheel_line, lambda m, a: m.set_stroke(
                interpolate_color(c0, WHEEL_COLOR, quick(a))))])
        self.vowel_line = self.vowel_label = None

    # f : to 1999
    @subscene
    def to_1999(self):
        self._evolve(TO_1999, 2.0)

    # g : to 2014
    @subscene
    def to_2014(self):
        self._evolve(TO_2014, 5.0)

    # h : to the present
    @subscene
    def to_present(self):
        self._evolve(PRESENT, 4.0)

    # i : the Vowel (2026) line at $250, its label to its left
    def _setup_vowel_2026(self):
        x = _value_x(self.chart, VOWEL_COST)
        self.now_line = _line(x, NOW_COLOR)
        self.now_label = _line_label(NOW_LABEL, NOW_COLOR, "right")
        self.now_label.move_to([x - LINE_LABEL_GAP - self.now_label.width / 2,
                                LINE_TOP - self.now_label.height / 2, 0])
        boxes = [(m.get_left()[0], m.get_right()[0]) for m in
                 (self.now_label, self.wheel_label)]
        assert boxes[0][1] < boxes[1][0], "Vowel (2026) meets the wheel line's label"

    @subscene
    def vowel_2026(self):
        self._setup_vowel_2026()
        self.sfx(LINE50_DRAW[0], gain=LINE50_DRAW[1])    # 06's straight-line sound (06v)
        self.play(Create(self.now_line), run_time=0.24)    # LINE50_DRAW's length
        self.play(FadeIn(self.now_label), run_time=0.5)
