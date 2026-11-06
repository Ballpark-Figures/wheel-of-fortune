"""SCRATCH: a technical spike for scene 06's 3D beats (06t-06x). Does a 3D chart work in our
Cairo + subscene/snapshot pipeline, and how bad is the bars-meeting-surface depth sorting?

  a bars     — the camera tilts from straight overhead (a 2D-looking frame) into 3D while
               the grid of bars grows up from the floor; a title pinned to the screen
  b surface  — the fitted surface sweeps in along the consonant axis; each bar dims to 0.25
               as the sweep reaches it, and stays dimmed
  c line     — the 50% line drawn on the surface
  d flatten  — the bars, surface, z axis and title fade out; the camera returns overhead,
               the line drops onto the floor, and the right triangle along it (over -1,
               up 1.5) draws as it goes; the x and y axes stay

!!! EVERY NUMBER HERE IS FAKE. !!! The bar heights and the surface are a made-up logistic
(FAKE_A, FAKE_BC, FAKE_BV, rate 1.5) with a deterministic wobble, chosen only to look like the
real shape. Nothing here is from the pipeline; scene 06 will read a committed cache.

Axes: x = share filled in with CONSONANTS, y = share filled in with VOWELS (so the 50% line
falls 1.5 vowel points per consonant point), z = success rate. One unit per 10 points on x
and y, so the slope on screen is the true slope.

WHAT IT TESTS
  - ThreeDScene under BpkScene: `Spike3DScene` saves the 3D camera (angles, centre, the
    pinned-to-screen and face-the-camera sets) into the snapshot as `_cam3d`, so `render 92d`
    starting from c's snapshot starts at c's camera (checked: 92e of the first version opened
    tilted, title pinned). If this works it gets promoted (config.py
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
FLAT_ZOOM = 1.3
BAR_DIM = 0.25                      # bar opacity once the surface has swept past it
SWEEP_WIDTH = 10                    # percentage points over which a surface tile fades in
TRI_C = 54                          # where the triangle starts on the line, consonant share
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


def _consonant_at(point):
    """The consonant share (percentage points) under a scene point."""
    return (point[0] - AX_ORIGIN[0]) / UNIT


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
    surface  — the surface sweeps in along the consonant axis, dimming the bars as it passes
    line     — the 50% line on the surface
    flatten  — all but the line and the x/y axes out; camera back overhead; line onto the
               floor, the triangle drawing along it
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
        self.surface.set_fill(opacity=0).set_stroke(opacity=0)

    def _sweep(self, alpha):
        """The surface's sweep front at `alpha`: a tile `SWEEP_WIDTH` points behind the front
        is fully drawn, one ahead of it is not drawn; a bar dims by the same measure."""
        front = alpha * (C_MAX + SWEEP_WIDTH)
        def drawn(mob):
            return float(np.clip((front - _consonant_at(mob.get_center())) / SWEEP_WIDTH, 0, 1))
        for tile in self.surface:
            k = drawn(tile)
            tile.set_fill(opacity=k).set_stroke(opacity=k)
        for bar in self.bars:
            o = 1 - (1 - BAR_DIM) * drawn(bar)
            bar.set_fill(opacity=o).set_stroke(opacity=o)

    # b : the surface sweeps in along the consonant axis, dimming the bars as it passes
    @subscene
    def surface(self):
        self._setup_surface()
        self.add(self.surface)
        self.play(UpdateFromAlphaFunc(VGroup(self.surface, self.bars),
                                      lambda _, a: self._sweep(a)),
                  run_time=3.0)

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

    def _setup_flatten(self):
        self.over = Line(ORIGIN, RIGHT, color=ACCENT_GOLD, stroke_width=5)
        self.up = Line(ORIGIN, UP, color=ACCENT_GOLD, stroke_width=5)
        VGroup(self.over, self.up).set_stroke(opacity=0)     # drawn by _draw_triangle

    def _draw_triangle(self, alpha):
        """The triangle at `alpha` of its drawing, at the line's current height: the leg over
        -1 (ten points) in the first half, the leg up 1.5 (fifteen points) in the second."""
        z = self.line.get_start()[2]
        p = _pt(TRI_C, _line_v(TRI_C), 0) + OUT * z
        q = _pt(TRI_C - 10, _line_v(TRI_C), 0) + OUT * z
        r = _pt(TRI_C - 10, _line_v(TRI_C - 10), 0) + OUT * z
        k1, k2 = np.clip(2 * alpha, 0, 1), np.clip(2 * alpha - 1, 0, 1)
        self.over.put_start_and_end_on(p, p + k1 * (q - p) + 1e-4 * LEFT)
        self.up.put_start_and_end_on(q, q + k2 * (r - q) + 1e-4 * UP)
        self.over.set_stroke(opacity=1 if k1 > 0 else 0)
        self.up.set_stroke(opacity=1 if k2 > 0 else 0)

    # d : all but the line and the x/y axes out; camera back overhead; line onto the floor,
    #     the triangle drawing along it
    @subscene
    def flatten(self):
        self._setup_flatten()
        self.add(self.over, self.up)
        self.move_camera(phi=0, theta=-90 * DEGREES, zoom=FLAT_ZOOM, frame_center=ORIGIN,
                         added_anims=[FadeOut(VGroup(self.bars, self.surface, self.axes.z_axis,
                                                     self.labels[2], self.title)),
                                      self.line.animate.shift(IN * 0.5 * Z_LEN),
                                      UpdateFromAlphaFunc(VGroup(self.over, self.up),
                                                          lambda _, a: self._draw_triangle(a))],
                         run_time=2.5)
