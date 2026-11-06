"""SCRATCH: a technical spike for scene 06's 3D beats (06t-06x). Does a 3D chart work in our
Cairo + subscene/snapshot pipeline, and how bad is the bars-meeting-surface depth sorting?

  a bars     — the camera tilts from straight overhead (a 2D-looking frame) into 3D while
               the grid of bars grows up from the floor; a title pinned to the screen
  b surface  — the fitted surface fades in, through the bars
  c line     — the 50% line drawn on the surface
  d dim      — the bars dim to 0.25 (a fallback, if the sorting in b/c is bad)
  e flatten  — everything but the line fades out; the camera returns overhead and the line
               drops onto the floor
  f triangle — the right triangle along the line: over -1, up 1.5

!!! EVERY NUMBER HERE IS FAKE. !!! The bar heights and the surface are a made-up logistic
(FAKE_A, FAKE_BC, FAKE_BV, rate 1.5) with a deterministic wobble, chosen only to look like the
real shape. Nothing here is from the pipeline; scene 06 will read a committed cache.

Axes: x = share filled in with CONSONANTS, y = share filled in with VOWELS (so the 50% line
falls 1.5 vowel points per consonant point), z = success rate. One unit per 10 points on x
and y, so the slope on screen is the true slope.

WHAT IT TESTS
  - ThreeDScene under BpkScene: `Spike3DScene` saves the 3D camera (angles, centre, the
    pinned-to-screen and face-the-camera sets) into the snapshot as `_cam3d`, so `render 92d`
    starting from c's snapshot starts at c's camera. If this works it gets promoted (config.py
    or bpkfigures/scene.py; ask first).
  - crisp_text pinned to the screen (title) and placed in 3D facing the camera (axis labels).
  - Depth sorting: Cairo sorts each face by its centre's depth, so where a bar crosses the
    surface one of them is drawn wholly in front.

Render:  render 92a --fast   (then 92b, 92c, ... each from the snapshot before it)
"""
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from bpkfigures.style import LIGHT_BLUE

# Fake model: P = logistic(A + BC*c + BV*v), c and v in percentage points.
FAKE_A, FAKE_BC, FAKE_BV = -4.0, 0.06, 0.04

C_MAX, V_MAX = 80, 40               # axis extents, percentage points
UNIT = 0.1                          # scene units per percentage point, x and y alike
Z_LEN = 3.0                         # scene units for success rate 0..1
AX_ORIGIN = np.array([-C_MAX * UNIT / 2, -V_MAX * UNIT / 2, 0.0])
BAND = 5                            # bar width, percentage points
BAR_FILL = 0.84                     # share of a band the bar covers (the rest is gap)
TILT_PHI = 65 * DEGREES
TILT_THETA = -60 * DEGREES
TILT_CENTER = np.array([0.0, 0.0, 1.2])
FLAT_ZOOM = 1.6
LABEL_SIZE = 24
TITLE_SIZE = 40
LINE_COLOR = WHITE


def _p(c, v):
    return 1 / (1 + np.exp(-(FAKE_A + FAKE_BC * c + FAKE_BV * v)))


def _pt(c, v, z):
    """A point in the chart: c, v in percentage points, z a success rate."""
    return AX_ORIGIN + np.array([c * UNIT, v * UNIT, z * Z_LEN])


def _surface_point(c, v):          # module level so the Surface pickles into a snapshot
    return _pt(c, v, _p(c, v))


def _fake_cells():
    """(c band start, v band start, rate) for a plausible, sparse grid: vowels never above
    35%, and the two together at most 95%. FAKE."""
    cells = []
    for c in range(0, C_MAX, BAND):
        for v in range(0, V_MAX, BAND):
            if c + v > 95:
                continue
            mid_c, mid_v = c + BAND / 2, v + BAND / 2
            wobble = 0.06 * np.sin(1.7 * c + 2.3 * v)
            cells.append((c, v, float(np.clip(_p(mid_c, mid_v) + wobble, 0.02, 0.98))))
    return cells


def _line_v(c):
    """The fake model's 50% line: vowel share at consonant share c."""
    return -(FAKE_A + FAKE_BC * c) / FAKE_BV


def picklable(mob):
    """Drop what keeps a 3D mobject out of a snapshot, in place, and return it. ThreeDAxes
    gives every axis piece instance-level lambdas (a sheen gradient and a unit normal), and a
    Surface keeps the function it was built from; neither is used after construction."""
    for m in mob.get_family():
        for k, v in list(vars(m).items()):
            qual = getattr(v, "__qualname__", "") if callable(v) else ""
            if "<locals>" in qual or "<lambda>" in qual:
                delattr(m, k)
        if isinstance(m, Surface):
            m._func = None
    return mob


class Spike3DScene(WheelOfFortuneScene, ThreeDScene):
    """A ThreeDScene whose snapshots carry the 3D camera. The camera is a baseline attribute,
    so BpkScene saves only its background (and a 2D frame); this stores the rest as a scene
    attribute, pickled in the same dump as the mobjects so the pinned sets keep identity."""

    def _save_snapshot(self, idx, names):
        cam = self.camera
        self._cam3d = {
            "angles": [t.get_value() for t in cam.get_value_trackers()],
            "center": np.array(cam.frame_center),
            "fixed_in_frame": list(cam.fixed_in_frame_mobjects),
            "fixed_orientation": dict(cam.fixed_orientation_mobjects),
        }
        super()._save_snapshot(idx, names)

    def _load_snapshot(self, idx, names):
        if not super()._load_snapshot(idx, names):
            return False
        c3 = getattr(self, "_cam3d", None)
        if c3 is not None:
            cam = self.camera
            for t, v in zip(cam.get_value_trackers(), c3["angles"]):
                t.set_value(v)
            cam.frame_center = c3["center"]
            cam.fixed_in_frame_mobjects = set(c3["fixed_in_frame"])
            cam.fixed_orientation_mobjects = dict(c3["fixed_orientation"])
        return True


class ThreeDTest(Spike3DScene):
    """BEAT MAP
    bars     — tilt into 3D while the bars grow; pinned title
    surface  — the fitted surface fades in through the bars
    line     — the 50% line on the surface
    dim      — the bars dim (fallback for bad sorting)
    flatten  — all but the line out; camera back overhead; line onto the floor
    triangle — the right triangle along the line
    """

    def setup_scene(self):
        pass

    def _setup_bars(self):
        self.axes = ThreeDAxes(x_range=[0, C_MAX, 10], y_range=[0, V_MAX, 10], z_range=[0, 1, 0.25],
                               x_length=C_MAX * UNIT, y_length=V_MAX * UNIT, z_length=Z_LEN,
                               axis_config={"color": WHITE, "include_tip": False})
        self.axes.shift(AX_ORIGIN - self.axes.c2p(0, 0, 0))
        picklable(self.axes)
        self.labels = VGroup(
            crisp_text("Consonants filled in", font_size=LABEL_SIZE, color=WHITE)
            .move_to(_pt(C_MAX / 2, -9, 0)),
            crisp_text("Vowels filled in", font_size=LABEL_SIZE, color=WHITE)
            .move_to(_pt(C_MAX + 12, V_MAX / 2, 0)),
            crisp_text("Success", font_size=LABEL_SIZE, color=WHITE)
            .move_to(_pt(0, 0, 1.12)),
        )
        self.title = crisp_text("Chances of Getting Answer", font_size=TITLE_SIZE, color=WHITE) \
            .to_edge(UP, buff=0.4)
        side = BAND * UNIT * BAR_FILL
        self.bars = VGroup()
        for c, v, rate in _fake_cells():
            bar = Prism(dimensions=[side, side, rate * Z_LEN], fill_color=LIGHT_BLUE,
                        fill_opacity=1, stroke_color=BG_COLOR, stroke_width=0.5)
            bar.move_to(_pt(c + BAND / 2, v + BAND / 2, rate / 2))
            bar.save_state()
            bar.stretch(0.01, 2, about_edge=IN)
            self.bars.add(bar)

    # a : tilt into 3D while the bars grow; pinned title
    @subscene
    def bars(self):
        self._setup_bars()
        self.camera.add_fixed_in_frame_mobjects(self.title)
        self.camera.add_fixed_orientation_mobjects(*self.labels)
        self.play(FadeIn(self.title), FadeIn(self.axes), FadeIn(self.labels), run_time=1.0)
        self.add(self.bars)
        self.move_camera(phi=TILT_PHI, theta=TILT_THETA, frame_center=TILT_CENTER,
                         added_anims=[LaggedStart(*[Restore(b) for b in self.bars], lag_ratio=0.02)],
                         run_time=3.0)

    def _setup_surface(self):
        self.surface = Surface(_surface_point, u_range=[0, C_MAX], v_range=[0, V_MAX],
                               resolution=(16, 8), fill_opacity=1,
                               checkerboard_colors=[ACCENT_GOLD, ACCENT_GOLD],
                               stroke_color=BG_COLOR, stroke_width=0.5)
        picklable(self.surface)

    # b : the fitted surface fades in through the bars
    @subscene
    def surface(self):
        self._setup_surface()
        self.play(FadeIn(self.surface), run_time=1.5)

    def _setup_line(self):
        c0 = -FAKE_A / FAKE_BC - FAKE_BV / FAKE_BC * V_MAX     # where the line leaves v = V_MAX
        c1 = -FAKE_A / FAKE_BC                                 # where it meets v = 0
        self.line = Line(_pt(c0, _line_v(c0), 0.5), _pt(c1, _line_v(c1), 0.5),
                         color=LINE_COLOR, stroke_width=6)

    # c : the 50% line on the surface
    @subscene
    def line(self):
        self._setup_line()
        self.play(Create(self.line), run_time=1.5)

    # d : the bars dim (fallback for bad sorting)
    @subscene
    def dim(self):
        self.play(self.bars.animate.set_fill(opacity=0.25).set_stroke(opacity=0.25), run_time=1.0)

    # e : all but the line out; camera back overhead; line onto the floor
    @subscene
    def flatten(self):
        self.move_camera(phi=0, theta=-90 * DEGREES, zoom=FLAT_ZOOM, frame_center=ORIGIN,
                         added_anims=[FadeOut(VGroup(self.bars, self.surface, self.axes, self.labels,
                                                     self.title)),
                                      self.line.animate.shift(IN * 0.5 * Z_LEN)],
                         run_time=2.5)

    def _setup_triangle(self):
        c_p = 54                                   # a point on the line, consonant share
        p = _pt(c_p, _line_v(c_p), 0)
        q = _pt(c_p - 10, _line_v(c_p), 0)         # over -1 (ten points)
        r = _pt(c_p - 10, _line_v(c_p - 10), 0)    # up 1.5 (fifteen points), back on the line
        self.over = Line(p, q, color=ACCENT_GOLD, stroke_width=5)
        self.up = Line(q, r, color=ACCENT_GOLD, stroke_width=5)

    # f : the right triangle along the line
    @subscene
    def triangle(self):
        self._setup_triangle()
        self.play(Create(self.over), run_time=0.8)
        self.play(Create(self.up), run_time=0.8)
