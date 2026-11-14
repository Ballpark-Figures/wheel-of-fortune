"""Scene 18: what the Million Dollar Wedge is really worth. The million as a green rectangle,
cut down step by step to what a pickup is worth; then against an $800 first spin.

MONEY IS GREEN AREA: the 18d rectangle is $1,000,000, and every piece after it is worth its
area against that. The pieces live in WORLD coordinates (18d's frame: the rectangle is
x -7..7, y -4..3); a CAMERA (zoom Z, offset) puts the world on screen, and each step zooms
in a little (the script: "we should have been zooming in a little with each step"), the
shapes scaling and the text staying its size (the user, 2026-11-10: like 03's _zoom, no
manim camera).

  a wheel_view     — 17's last frame (rebuilt live from 17's builders) off the top as the
                     wheel view comes up from the bottom (the user): IF I HAD A / MILLION /
                     DOLLARS, SONG LYRICS, all but F D H O showing, the Round 1 wheel landed
                     on the MDW under yellow's pointer
  b mdw_take       — 17a's take: the wheel down, the board back, the whole MDW/BANKRUPT
                     space off the wheel (its pink $500 left), flipping on the way (10g's
                     flip) to the full MDW face, to the HELD spot by the board's top-left
                     corner (a and b: one beat, split by the user)
  c bonus_in       — the board off the top, the MDW staying; the bonus wheel up from the
                     bottom, the envelope line of its top space (the A of AMERICA'S) missing
  d mdw_in         — the MDW turned on its side: half a flip over, so edge-on it is a thin
                     silver bar, moving into the gap and becoming the missing line
  e million_in     — the bonus wheel and the MDW off the top; the green rectangle,
                     $1,000,000 at top, up from the bottom
  f annuity        — the million split into 20 bars, gaps between (j's split, the user)
  g discount       — the bars lowered, BAR_DOWN (the user): payment k to 1/1.05^k (the
                     notebook's discount, the user's call over the script's .95^k);
                     $1,000,000 counts to $654,266 (f and g: one play until the user's split)
  h even_out       — the bars to equal heights, the same area, and together again, in one play
  i envelope       — the $100,000 it replaces, off the right; $554,266; a footnote,
                     *$100,000 prize, not $1,000 (the user: correcting the VO), out with j's split
  j one_in_24      — a 4 x 6 grid; then all but one cell (second row from the bottom, third
                     from the left: the user) off the frame every way, with a
                     bigger zoom; $23,094
  k bonus_win      — the chance of losing the bonus round off the right; $9,020
  l game_win       — the chance the picker does not win the game off the top; $3,431
  m kept           — off the right, to the chance they keep it given they win; $1,770
  n by_round       — the $1,770 bar to top middle as its copies go down, resized for Rounds
                     1-3 (no pickup in round 4, the user's call), centred, in one play
  o first_spin     — a copy off Round 1's for the First Spin, on the row's left, the rounds
                     moving right to keep the row centred (the user)
  p zoom_out       — back to 18d's size, everything but the first spin bar off the right; the
                     million's outline, $1,000,000 riding just over it (the user)
  q mdw_beside     — zoom back in, the first spin bar on the left, First Spin up to the top as
                     the title (17's) with Wedge Values under it (15/17's subtitle), the
                     Million Dollar Wedge coming in beside it, all in one play: a full MDW,
                     from the Celebrity Wheel mockup (95h; the user)
  r spin_800       — on the right, the $800 wedge and an $800 bar, its height labelled,
                     together; the wedges' and the wheel's centres level with the left bar's
  s copies         — x 2.115 copies: $1,692
  t no_bankrupt    — x the chance it is banked: $895
  u vowels         — plus access to vowels: $909
  v bonus          — plus the bonus round EV: $1,341
  w average        — the $800 wedge off the bottom, a mini wheel up; the bar to the average
                     over the wheel's cash spaces, $1,246; the quick whoosh (the user)

FLAGGED (a-e, 2026-11-11): the seats' money, red $1,850, yellow $0, blue $3,400, is a
stand-in (the user asked for figures other than 17's); yellow's turn, as 17. The script's 18b "send board and wheel off top":
after 17a's take the wheel is already below the frame, so only the board leaves. 18c: "on its
side" is half of the flip, ending edge-on as the line (the user, 2026-11-11).

REUSE MAP
  - a's wheel view: 17's setup_scene (17wild_card.py:221-238): ScoreboardView, Wheel(round=1),
    Pointers, place_wheel, to_wheel_view applied at once (09's _done), spin_dims applied at
    once; up from the bottom with 17's frame off the top as 18's send (OFF, whoosh_sfx)
  - a's take: 17a's play_return with the move (17wild_card.py:309-315); the pink $500 slipped
    under from Wheel(round=1, mdw=False) as 17's _setup_take (17:274-288); take_wedge's turn
    and growth (scoreboard.py:302-319) ending at 09's HELD spot (09prize_wedge.py:300-316);
    10g's flip (10mystery.py:490-501, narrowing about its vertical axis to the face) during
    the flight; the face Wheel(celebrity_mdw=True)'s first CELEBRITY_MDW_POS, as n's
  - c's bonus wheel: assets/wheel.py BonusWheel (14c's), with no flapper (the script names
    none); the missing line its top space's envelope line (`labels[0][1]`), hidden
  - d's move: move_sfx
  - base: WheelOfFortuneScene (config.py); whoosh_sfx for a big send or zoom, quick_whoosh_sfx
    for one piece leaving or coming, move_sfx for a move with no sound of its own, bars_up_sfx
    for a bar growing (config.py:94-113)
  - the counter: CrispCounter (bpkfigures/style.py:184), centred (align=ORIGIN), _dollars
    (07's / 08's str-method format, 08finish_game.py:189), count_anim(v, flash="none") in the
    play that changes the shape (08finish_game.py:509-527)
  - green: LIGHT_GREEN, the MDW's own green (assets/wheel.py:34), fill and the 18n border
  - send in from the bottom: OFF = 9.5 and the play of 07vowel_cost.py:806-818 / 15's 15a
  - the zoom: 03first_guess.py:372's idea, done here as a world-to-screen map (_cam_on, _screen)
  - wedges: assets/wheel.py's Wheel (S44 Round 1), Wheel.space(j) copied and turned upright as
    scoreboard.take_wedge does (scoreboard.py:302-319), at its WEDGE_SCALE; the MDW is a full
    one, Wheel(celebrity_mdw=True)'s first CELEBRITY_MDW_POS (95wheel_test.py:82-83)
  - the mini wheel: Wheel(round=1) scaled by its ring as 02rules.py:501-522, up from the
    bottom as 02rules.py:550-570
  - the $800 bar's entrance: bar_graph.grow_bars (bpkfigures)
  - text: crisp_text; the counter 44 bold (03j/15's title size); Round N / First Spin 34 white
    (11win_prob.py:107's table names), values 34 bold
  - the 20 bars, the grid and the chops are plain Rectangles: shapes, not a chart, so there is
    no chart helper for them (get_stacked_column cannot split widths)

Every number from assets/million_data.py's cache (wedges.ipynb, regular.ipynb).

Render:  render 18a --very-fast
"""
import importlib.util
from pathlib import Path
from types import SimpleNamespace
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from bpkfigures.bar_graph import grow_bars
from assets.tiles import fits
from assets.wheel import (Wheel, BonusWheel, Pointers, CELEBRITY_MDW_POS, LAYOUT, MDW_POS,
                          ENVELOPE)
from assets.scoreboard import (WEDGE_SCALE, WEDGE_Z, ScoreboardView, place_wheel,
                               to_wheel_view, spin_dims, SEATS, WHEEL_DIM)
from assets.million_data import load



def _module(name, file):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).resolve().parent / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


P17 = _module("wild_card_17", "17wild_card.py")   # its last frame
P15 = _module("bonus_letters_15", "15bonus_letters.py")   # the subtitle's size and gap
P09 = P17.P09                                             # its _done and looks helpers

# a: the puzzle (the user's)
PHRASE = "IF I HAD A MILLION DOLLARS"
BOARD_LINES = "IF I HAD A\nMILLION\nDOLLARS"   # three lines (the user)
CATEGORY = "SONG LYRICS"
HIDDEN = "FDHO"                                 # everything else showing (the user)
SHOWN = "".join(sorted(set(PHRASE) - set(HIDDEN) - {" "}))
SEAT = P17.SEAT                                 # yellow's turn, as 17
START = {"red": 1850, "yellow": 0, "blue": 3400}   # FLAGGED: stand-ins (the user: not 17's)
assert set(HIDDEN) <= set(PHRASE)

# c-e: the bonus wheel, centred, its height (ring to ring)
BONUS_H = 8.3
GAP_SPACE = 0                                   # its top space, the A (the user)

DATA = load()
MDW = DATA["mdw"]
SPIN = DATA["spin"]
AVERAGE = DATA["average"]

OFF = 9.5                                # 05's: a shift that takes a thing off the frame
GREEN = LIGHT_GREEN                      # the MDW's green (the script: bright green)
COUNTER_Y, COUNTER_SIZE = 3.75, 44
LABEL_SIZE, LABEL_GAP = 34, 0.2
GAP = 0.06                               # between split pieces, on screen
BORDER = 6                               # 18n's outline

# the world: 18d's rectangle, $1,000,000
W0, H0 = 14.0, 7.0
X0, Y0 = -7.0, -4.0                      # its bottom left
PRIZE = MDW["prize"]

# each step's box (x0, y0, x1, y1), in the world: every cut keeps the bottom left
_pv = MDW["pv"] / PRIZE
BOX_C = (X0, Y0, X0 + W0, Y0 + H0 * _pv)                         # d: the bars evened out
_w = W0 * MDW["gain"] / MDW["pv"]
BOX_D = (X0, Y0, X0 + _w, BOX_C[3])                              # e: less the envelope
COLS, ROWS = 6, 4                                                # f: 1 in 24
KEEP_COL, KEEP_ROW = 2, 1                       # j: the cell kept, third from the left, second from the bottom (the user)
SPREAD = OFF                             # f: each column's and row's step apart: the nearest leave the frame
BOX_E = (X0, Y0, X0 + _w / COLS, Y0 + (BOX_C[3] - Y0) / ROWS)
BOX_F = (X0, Y0, X0 + (BOX_E[2] - X0) * MDW["p_bonus"], BOX_E[3])  # h: the bonus round won
# g off the top, h off the right (the user, 2026-11-10)
BOX_G = (X0, Y0, BOX_F[2], Y0 + (BOX_F[3] - Y0) * MDW["p_game"])   # i: the game won
_kept = MDW["ev_exact"]["all"] / MDW["holder"]
BOX_H = (X0, Y0, X0 + (BOX_G[2] - X0) * _kept, BOX_G[3])         # j: kept, given won
BAR_W = BOX_H[2] - X0                                            # a value bar's width
UNIT_H = (BOX_H[3] - Y0) / MDW["ev_exact"]["all"]                # its height per dollar

# each step's zoom, and where the kept piece's centre goes on screen
PIECE_AT = (0.0, -0.45)
ZOOM = {"a": 1.0, "b": 1.03, "c": 1.07, "d": 1.22, "e": 2.3, "f": 2.9, "g": 3.4, "h": 3.7}

# k-n: the bars by round, at this zoom: the $1,770 bar top middle, the copies in a row
ROW_Z = 3.8
TOP_BAR_TOP = 3.2
ROW_BOTTOM = -3.25
ROW_X3 = (-3.0, 0.0, 3.0)                # k: Round 1, 2, 3, centred (the user)
ROW_X = (-4.5, -1.5, 1.5, 4.5)           # l: First Spin (on the left, the user), Round 1, 2, 3
NAME_Y = 0.25                            # the names on one line, over the tallest copy
COPIES = [("Round 1", "1"), ("Round 2", "2"), ("Round 3", "3")]

# n-v: the two bars side by side, at this zoom
SIDE_Z = 8.0
SIDE_BOTTOM = -2.9
LEFT_BAR_X, MDW_X = -4.9, -1.8
RIGHT_BAR_X, WEDGE_X = 4.9, 1.6
# the wedges' and the mini wheel's centres, level with the first spin bar's (the user)
WEDGE_Y = SIDE_BOTTOM + MDW["first_spin"] * UNIT_H * SIDE_Z / 2
MINI_D = 3.0                             # t's wheel: its ring's diameter
MINI_X = WEDGE_X - 0.35                  # its centre, left of the $800 wedge's: farther from the bar (the user)
STEP_POS = LAYOUT.index("$800")

_dollars = "${:,.0f}".format


def _rect(x, y, w, h, **kw):
    r = Rectangle(width=w, height=h, stroke_width=0, fill_color=GREEN, fill_opacity=1, **kw)
    return r.move_to([x, y, 0])


# A camera, world to screen: (z, ox, oy), screen = z * world + (ox, oy). A plain tuple, so
# it pickles into a snapshot (a class of this path-loaded module would not).
def _cam_on(box, z, at=PIECE_AT):
    """The camera at zoom z that puts box's centre at `at`."""
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    return (z, at[0] - z * cx, at[1] - z * cy)


def _screen(cam, box, inset=0.0):
    """(centre x, centre y, width, height) of a world box on screen under `cam`, `inset` off
    each side (a split piece's gap)."""
    z, ox, oy = cam
    x0, y0 = z * box[0] + ox + inset, z * box[1] + oy + inset
    x1, y1 = z * box[2] + ox - inset, z * box[3] + oy - inset
    return (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0


def _point(cam, x, y):
    z, ox, oy = cam
    return np.array([z * x + ox, z * y + oy, 0])


def _piece(cam, box, inset=0.0):
    x, y, w, h = _screen(cam, box, inset)
    return _rect(x, y, w, h)


def _to(mob, cam, box, inset=0.0, shift=ORIGIN):
    """`mob` (a Rectangle) to world `box` under `cam`, then `shift` (an animation)."""
    x, y, w, h = _screen(cam, box, inset)
    return mob.animate.stretch_to_fit_width(w).stretch_to_fit_height(h).move_to(
        np.array([x, y, 0]) + shift)


def _label(text, weight=NORMAL):
    return crisp_text(text, font_size=LABEL_SIZE, color=WHITE, weight=weight)


def _upright(wheel, i, part=None):
    """Wheel space i (or its `part`th third) on its own, turned upright, rim at the top, at
    take_wedge's WEDGE_SCALE."""
    if part is None:
        wedge = wheel.space(i).copy()
    else:
        wedge = VGroup(wheel._space_fills[i][part], wheel.labels[i][part]).copy()
    wedge.rotate(PI / 2 - wheel.space_angle(i), about_point=wheel.ring.get_center())
    return wedge.scale(WEDGE_SCALE, scale_stroke=True)


class Million(WheelOfFortuneScene):
    def setup_scene(self):
        # 17's last frame (17m), rebuilt from 17's own builders and constants (as 15 opens on
        # 14): When to Use Wild, Round 1 to 4, and the wedges k-m leave in each row
        S, ns = P17.WildCard, SimpleNamespace()
        S._setup_when(ns)
        ns.coming.shift(P17.OFF_LEFT)           # its setup leaves it off the right
        rows = {1: P17.WHEN[1], 2: P17.WHEN[2][:1], 3: P17.WHEN[3], 4: P17.WHEN[4][:1]}
        wedges = [P17._wedge(n, v).move_to(at) for n, values in rows.items()
                  for v, at in zip(values, S._slots(ns, n, len(values)))]
        self.prev = VGroup(ns.w_title, *ns.rounds, *wedges)
        self.add(self.prev)

    # ---- helpers -------------------------------------------------------------------------

    def _count(self, value):
        return self.counter.count_anim(value, flash="none")

    def _chop(self, box_keep, box_cut, z, away):
        """The piece cut in two (instantly: the kept part and the cut part, tiling it), then
        the cut part off the frame by `away` as the kept part zooms to `z`, the counter
        counting to the kept part's worth (`value` set by the caller)."""
        cam = self.cam
        keep, cut = _piece(cam, box_keep), _piece(cam, box_cut)
        self.remove(self.piece)
        self.add(keep, cut)
        self.piece = keep
        new = _cam_on(box_keep, z)
        return cut, [_to(keep, new, box_keep), _to(cut, new, box_cut, shift=away)], new

    # a : 17's frame off the top, the wheel view (landed on the MDW) up from the bottom
    def _setup_mdw_take(self):
        # 17's setup_scene, landed on the MDW
        v = self.view = ScoreboardView(BOARD_LINES, CATEGORY)
        v.board.show_letters(SHOWN)
        for s in SEATS:
            v.boxes.box(s).set_value(START[s])
            if s != SEAT:
                v.boxes.box(s).set_opacity(WHEEL_DIM)
        w = self.wheel = Wheel(round=1)
        self.pointers = Pointers(w)
        w.show_at_top(w.top_for(MDW_POS, SEAT))
        self.rise = place_wheel(w, self.pointers)
        VGroup(w, self.pointers).shift(self.rise)
        P09._done(to_wheel_view(v))
        for anim in spin_dims(w, self.pointers, MDW_POS, SEAT, 1.0, 1.0, boxes=v.boxes):
            anim.begin()
            anim.finish()
        self.coming = Group(v, w, self.pointers)
        self.coming.shift(DOWN * OFF)

    def _setup_take(self):
        """17's _setup_take for the whole MDW/BANKRUPT space: the pink $500 from a wheel at
        the same pose without it, slipped in under its fills."""
        w = self.wheel
        bare = Wheel(round=1, mdw=False)
        c, _, turn = w.pose()
        c0 = bare.ring.get_center()
        bare.rotate(turn, about_point=c0)
        bare.scale(w.ring.width / bare.ring.width, about_point=c0, scale_stroke=True)
        bare.shift(c - c0)
        first = min(w.fills.submobjects.index(f) for f in w._space_fills[MDW_POS])
        under = bare.space(MDW_POS).set_opacity(WHEEL_DIM)   # the wheel is dimmed
        for m in reversed(list(under)):
            w.fills.submobjects.insert(first, m)
        self.mdw_space = w.space(MDW_POS)
        return self._take_flip()

    def _take_flip(self):
        """(wedge, animation): a copy of the MDW space, and take_wedge's move for it, turning
        upright and growing WEDGE_SCALE times, to the HELD spot by the board's top-left
        corner (09's), flipping on the way to the full MDW face (10g's flip: narrowing about
        its vertical axis, the face widening back)."""
        v, w = self.view, self.wheel
        wedge = w.space(MDW_POS).copy().set_z_index(WEDGE_Z)
        _, _, turn = w.pose()
        angle = (PI / 2 - w.space_angle(MDW_POS) - turn + PI) % TAU - PI
        front = wedge.copy().rotate(angle).scale(WEDGE_SCALE, scale_stroke=True)
        face = _upright(Wheel(celebrity_mdw=True), CELEBRITY_MDW_POS[0])
        face.scale(front.height / face.height, scale_stroke=True).set_z_index(WEDGE_Z)
        corner = v.wedge_spot(front.width, front.height)
        held = np.array([corner[0], v.full_board_top - front.height / 2, 0])
        front.move_to(ORIGIN)
        face.move_to(ORIGIN)
        c0 = wedge.get_center()

        def step(m, a):
            c = np.cos(PI * a)
            m.become(front if c > 0 else face)
            m.stretch(max(abs(c), 1e-3), dim=0)
            m.scale(interpolate(1 / WEDGE_SCALE, 1, a), scale_stroke=True)
            m.rotate(-angle * (1 - a))
            m.move_to(interpolate(c0, held, a))
        return wedge, UpdateFromAlphaFunc(wedge, step)

    @subscene
    def wheel_view(self):
        self._setup_mdw_take()
        self.add(self.coming)
        self.whoosh_sfx(1.5)
        self.play(self.prev.animate.shift(UP * OFF), self.coming.animate.shift(UP * OFF),
                  run_time=1.5)
        self.remove(self.prev, self.coming)
        self.add(self.view, self.wheel, self.pointers)
        self.prev = self.coming = None

    # b : 17a's take: the wheel down, the board back, the MDW flipping to the held spot
    @subscene
    def mdw_take(self):
        wedge, move = self._setup_take()
        P09._set_looks(self.mdw_space, P09._looks(self.mdw_space), 0)  # off as its copy lifts
        self.play_return(self.view, self.wheel, self.pointers, self.rise, move, run_time=1.2)
        self.held = wedge
        self.remove(self.wheel, self.pointers)   # below the frame: gone for good
        self.wheel = self.pointers = self.rise = self.mdw_space = None

    # c : the board off the top, the MDW staying; the bonus wheel up from the bottom, its
    # top space's envelope line missing
    def _setup_bonus_in(self):
        # not `self.bonus`: that is v's subscene method
        b = self.bonus_wheel = BonusWheel()
        b.scale(BONUS_H / b.ring.height, scale_stroke=True).move_to(ORIGIN)
        self.gap_line = b.labels[GAP_SPACE][1]
        self.gap_line.set_stroke(opacity=0)
        fits(VGroup(b, self.held), "c's wheel and the held MDW")
        b.shift(DOWN * OFF)

    @subscene
    def bonus_in(self):
        self._setup_bonus_in()
        self.add(self.bonus_wheel)
        self.whoosh_sfx(1.5)
        self.play(self.view.animate.shift(UP * OFF), self.bonus_wheel.animate.shift(UP * OFF),
                  run_time=1.5)
        self.remove(self.view)
        self.view = None

    # d : the MDW turned on its side into the missing line's place: HALF of a flip over (the
    # user, 2026-11-11). The card itself turns edge-on about its vertical axis as it moves
    # into the gap, its length to the line's; edge-on it is a thin silver bar, the line's
    # width and colour, so it BECOMES the missing line. Nothing else fades in: at the end the
    # bar is swapped for the wheel's own line, identical on screen.
    @subscene
    def mdw_in(self):
        line = self.gap_line
        length = np.linalg.norm(line.get_end() - line.get_start())
        thick = line.get_stroke_width() * 0.01   # a stroke's width in frame units (manim's
                                                 # cairo_line_width_multiple)
        start, c0 = self.held.copy(), self.held.get_center()
        k, c1 = length / self.held.height, line.get_center()
        edge = thick / (self.held.width * k)     # the width left when it is edge-on
        silver = ManimColor(ENVELOPE[0])

        def half_flip(m, a):
            turn = 1 - np.cos(PI / 2 * a)        # 0 face-on, 1 edge-on
            m.become(start)
            m.scale(interpolate(1, k, a), scale_stroke=True)
            m.stretch(interpolate(1, edge, turn), dim=0)
            m.move_to(interpolate(c0, c1, a))
            for p in m.family_members_with_points():   # its edge is silver
                fill, stroke = p.get_fill_color(), p.get_stroke_color()
                back = p.get_stroke_color(background=True)
                if fill is not None:
                    p.set_fill(interpolate_color(fill, silver, turn))
                if stroke is not None:
                    p.set_stroke(interpolate_color(stroke, silver, turn))
                if back is not None:
                    p.set_stroke(interpolate_color(back, silver, turn), background=True)

        self.quick_whoosh_sfx(1.2)               # 10g's flip sound
        self.play(UpdateFromAlphaFunc(self.held, half_flip), run_time=1.2)
        self.remove(self.held)
        line.set_stroke(opacity=1)
        self.held = self.gap_line = None

    # e : the bonus wheel and the MDW off the top; the green rectangle, $1,000,000 at top, up
    # from the bottom
    def _setup_million_in(self):
        self.cam = (ZOOM["a"], 0.0, 0.0)
        self.piece = _piece(self.cam, (X0, Y0, X0 + W0, Y0 + H0))
        self.counter = CrispCounter("", ValueTracker(PRIZE), left=0, y=COUNTER_Y,
                                    font_size=COUNTER_SIZE, color=WHITE, weight=BOLD,
                                    fmt=_dollars, align=ORIGIN)
        self.top = VGroup(self.piece, self.counter.mob)
        fits(self.top, "e's rectangle")
        self.top.shift(DOWN * OFF)

    @subscene
    def million_in(self):
        self._setup_million_in()
        self.whoosh_sfx(1.5)
        self.play(self.bonus_wheel.animate.shift(UP * OFF), self.top.animate.shift(UP * OFF),
                  run_time=1.5)
        self.remove(self.bonus_wheel)
        self.bonus_wheel = None
        # its parts on their own, so each can be removed or moved apart later
        self.remove(self.top)
        self.add(self.piece, self.counter.mob)
        self.top = None

    # f : the million split into 20 bars
    def _setup_annuity(self):
        n = len(MDW["payments"])
        w = W0 / n
        self.bar_boxes = [(X0 + k * w, Y0, X0 + (k + 1) * w, Y0 + H0) for k in range(n)]
        self.bars = [_piece(self.cam, b) for b in self.bar_boxes]
        self.shrunk = [(b[0], Y0, b[2], Y0 + H0 * d)
                       for b, d in zip(self.bar_boxes, MDW["payments"])]

    @subscene
    def annuity(self):
        self._setup_annuity()
        self.remove(self.piece)
        self.add(*self.bars)
        # split here, lowered in g (the user, 2026-11-14; was one play): j's split
        self.move_sfx(0.6)
        self.play(*[_to(m, self.cam, b, inset=GAP / 2) for m, b in zip(self.bars, self.bar_boxes)],
                  run_time=0.6)

    # g : the bars lowered, payment k to 1/1.05^k; the counter to the present value
    @subscene
    def discount(self):
        new = _cam_on((X0, Y0, X0 + W0, Y0 + H0), ZOOM["b"])
        # BAR_DOWN (the user), its length the play's, as every bar sound here
        self.sfx(BAR_DOWN[0], gain=BAR_DOWN[1])
        self.play(*[_to(m, new, b, inset=GAP / 2) for m, b in zip(self.bars, self.shrunk)],
                  self._count(MDW["pv"]), run_time=0.85)
        self.counter.end_count()
        self.cam = new

    # h : the bars to equal heights, the same area; together again
    @subscene
    def even_out(self):
        even = [(b[0], Y0, b[2], BOX_C[3]) for b in self.bar_boxes]
        new = _cam_on(BOX_C, ZOOM["c"])
        # evened out and together again in one play (the user, 2026-11-10)
        self.move_sfx(1.5)
        self.play(*[_to(m, new, b) for m, b in zip(self.bars, even)], run_time=1.5)
        self.cam = new
        self.piece = _piece(self.cam, BOX_C)
        self.remove(*self.bars)
        self.add(self.piece)
        self.bars = self.bar_boxes = self.shrunk = None

    # i : the $100,000 envelope it replaces, off the right; a footnote correcting the VO
    #     (the user, 2026-11-14), in for i and out with j
    def _setup_note(self, new):
        """The shared footnote (style.py; wordle 09's), centred in the space under the
        rectangle where it ends (`new`, the camera i ends on)."""
        self.note = footnote("$100,000 prize, not $1,000")
        x, y, w, h = _screen(new, BOX_D)
        self.note.move_to([0, (y - h / 2 - config.frame_y_radius) / 2, 0])
        fits(self.note, "i's footnote")

    @subscene
    def envelope(self):
        cut, moves, new = self._chop(BOX_D, (BOX_D[2], Y0, BOX_C[2], BOX_C[3]), ZOOM["d"],
                                     RIGHT * OFF)
        self._setup_note(new)
        self.quick_whoosh_sfx(1.5)
        self.play(*moves, self._count(MDW["gain"]), FadeIn(self.note), run_time=1.5)
        self.counter.end_count()
        self.remove(cut)
        self.cam = new

    # j : a 4 x 6 grid; all but one cell (third from the left, second from the bottom) off the frame every way
    def _setup_one_in_24(self):
        cw, ch = (BOX_D[2] - X0) / COLS, (BOX_D[3] - Y0) / ROWS
        self.cell_boxes = [(X0 + i * cw, Y0 + j * ch, X0 + (i + 1) * cw, Y0 + (j + 1) * ch)
                           for j in range(ROWS) for i in range(COLS)]
        self.cells = [_piece(self.cam, b) for b in self.cell_boxes]

    @subscene
    def one_in_24(self):
        self._setup_one_in_24()
        self.remove(self.piece)
        self.add(*self.cells)
        # split, then sent off and zoomed (two plays, the user's second thought); i's
        # footnote out with the split
        self.move_sfx(0.6)
        self.play(*[_to(m, self.cam, b, inset=GAP / 2) for m, b in zip(self.cells, self.cell_boxes)],
                  FadeOut(self.note), run_time=0.6)
        self.remove(self.note)
        self.note = None
        self.wait(0.3)
        new = _cam_on(BOX_E, ZOOM["e"])
        # the KEPT cell (KEEP_COL, KEEP_ROW) ends where the bottom-left cell used to, on
        # BOX_E, which the later beats build from: the whole grid is moved by `d` to put it
        # there, so the camera closes in on it as the others fly off every way (the user)
        k = KEEP_ROW * COLS + KEEP_COL
        kb = self.cell_boxes[k]
        d = (BOX_E[0] - kb[0], BOX_E[1] - kb[1])
        keep = self.cells[k]
        rest = [(i, m) for i, m in enumerate(self.cells) if i != k]
        moves = [_to(keep, new, BOX_E)]
        # each cell moves by its column and row from the kept one times one step, so every
        # gap between neighbours stays the same as they separate (the user)
        for i, m in rest:
            b = self.cell_boxes[i]
            col, row = i % COLS - KEEP_COL, i // COLS - KEEP_ROW
            moves.append(_to(m, new, (b[0] + d[0], b[1] + d[1], b[2] + d[0], b[3] + d[1]),
                             inset=GAP / 2, shift=np.array([col, row, 0]) * SPREAD))
        rest = [m for _i, m in rest]
        for m in rest:      # under the counter as they leave past it (lower what leaves)
            m.set_z_index(-1)
        self.whoosh_sfx(1.8)
        self.play(*moves, self._count(MDW["per_spin"]), run_time=1.8)
        self.counter.end_count()
        self.remove(*rest)
        self.piece, self.cam = keep, new
        self.cells = self.cell_boxes = None

    # k : the chance of losing the bonus round off the right
    @subscene
    def bonus_win(self):
        cut, moves, new = self._chop(BOX_F, (BOX_F[2], Y0, BOX_E[2], BOX_E[3]), ZOOM["f"],
                                     RIGHT * OFF)
        self.quick_whoosh_sfx(1.5)
        self.play(*moves, self._count(MDW["if_held"]), run_time=1.5)
        self.counter.end_count()
        self.remove(cut)
        self.cam = new

    # l : the chance the picker does not win the game off the right
    @subscene
    def game_win(self):
        cut, moves, new = self._chop(BOX_G, (X0, BOX_G[3], BOX_F[2], BOX_F[3]), ZOOM["g"],
                                     UP * OFF)
        self.quick_whoosh_sfx(1.5)
        self.play(*moves, self._count(MDW["holder"]), run_time=1.5)
        self.counter.end_count()
        self.remove(cut)
        self.cam = new

    # m : off the top, to the chance they keep it given they win
    @subscene
    def kept(self):
        cut, moves, new = self._chop(BOX_H, (BOX_H[2], Y0, BOX_G[2], BOX_G[3]), ZOOM["h"],
                                     RIGHT * OFF)
        self.quick_whoosh_sfx(1.5)
        self.play(*moves, self._count(MDW["ev_exact"]["all"]), run_time=1.5)
        self.counter.end_count()
        self.remove(cut)
        self.cam = new

    # n : the $1,770 bar to top middle; copies down for Rounds 1-3, resized, labelled
    def _bar_box(self, x, bottom, value, z):
        """(world box, camera) for a value bar at zoom z, centred on screen x, its bottom on
        screen y `bottom`: the world box is BOX_H's width and value x UNIT_H tall."""
        box = (X0, Y0, X0 + BAR_W, Y0 + value * UNIT_H)
        cam = (z, x - z * (X0 + BAR_W / 2), bottom - z * Y0)
        return box, cam

    def _setup_by_round(self):
        h = MDW["ev_exact"]["all"] * UNIT_H * ROW_Z
        self.top_box, self.top_cam = self._bar_box(0.0, TOP_BAR_TOP - h, MDW["ev_exact"]["all"], ROW_Z)
        self.round_bars, self.names, self.values = [], [], []
        for (name, key), x in zip(COPIES, ROW_X3):
            value = MDW["ev_exact"][key]
            box, cam = self._bar_box(x, ROW_BOTTOM, value, ROW_Z)
            self.round_bars.append((box, cam))
            self.names.append(_label(name).move_to([x, NAME_Y, 0]))
            self.values.append(_label(_dollars(MDW["ev"][key]), BOLD).next_to(
                [x, ROW_BOTTOM, 0], DOWN, buff=LABEL_GAP))
        fits(VGroup(*self.names, *self.values), "k's labels")

    @subscene
    def by_round(self):
        self._setup_by_round()
        # the bar to the top and its copies down in one play (the user, 2026-11-11)
        mobs = [self.piece.copy() for _ in self.round_bars]
        self.add(*mobs)
        self.move_sfx(1.5)
        self.play(_to(self.piece, self.top_cam, self.top_box),
                  *[_to(m, cam, box) for m, (box, cam) in zip(mobs, self.round_bars)],
                  *[FadeIn(m) for m in self.names + self.values], run_time=1.5)
        self.copy_bars = mobs

    # o : a copy off Round 1's for the First Spin, on the left; the rounds move right to
    # keep the row centred (the user)
    def _setup_first_spin(self):
        value = MDW["first_spin"]
        self.fs_box, self.fs_cam = self._bar_box(ROW_X[0], ROW_BOTTOM, value, ROW_Z)
        self.fs_name = _label("First Spin").move_to([ROW_X[0], NAME_Y, 0])
        self.fs_value = _label(_dollars(value), BOLD).next_to([ROW_X[0], ROW_BOTTOM, 0], DOWN,
                                                              buff=LABEL_GAP)
        fits(VGroup(self.fs_name, self.fs_value), "l's labels")

    @subscene
    def first_spin(self):
        self._setup_first_spin()
        self.fs_bar = self.copy_bars[0].copy()
        self.add(self.fs_bar)
        shift = RIGHT * (ROW_X[1] - ROW_X3[0])
        self.move_sfx(1.2)
        self.play(_to(self.fs_bar, self.fs_cam, self.fs_box), FadeIn(self.fs_name),
                  FadeIn(self.fs_value),
                  *[m.animate.shift(shift) for m in self.copy_bars + self.names + self.values],
                  run_time=1.2)

    # p : back to 18d's size, everything but the first spin bar fading; the million's outline
    def _fs_labels_at(self, cam, beside=False):
        """The first spin bar's name and value, placed by the bar under `cam` (copies): over
        and under it, or `beside` it on the right, name over value (18n: at its true size
        the bar sits in the corner, with no room over or under it)."""
        x, y, w, h = _screen(cam, self.fs_box)
        name, value = self.fs_name.copy(), self.fs_value.copy()
        if beside:
            name.next_to([x + w / 2, y + h / 2, 0], RIGHT, buff=LABEL_GAP).align_to(
                [0, y + h / 2 + 0.6, 0], DOWN)
            value.next_to(name, DOWN, buff=LABEL_GAP, aligned_edge=LEFT)
            return name, value
        return (name.next_to([x, y + h / 2, 0], UP, buff=LABEL_GAP),
                value.next_to([x, y - h / 2, 0], DOWN, buff=LABEL_GAP))

    def _setup_zoom_out(self):
        # the zoom that takes the bar to its true size in the outline's bottom left corner
        f = 1 / self.fs_cam[0]
        p = _point(self.fs_cam, X0, Y0)
        t = np.array([X0, Y0, 0])
        self.zoom_q = (t - f * p) / (1 - f)
        self.outline = Rectangle(width=W0, height=H0, stroke_color=GREEN, stroke_width=BORDER,
                                 fill_opacity=0).move_to([X0 + W0 / 2, Y0 + H0 / 2, 0])
        self.outline.scale(1 / f, about_point=self.zoom_q).set_stroke(opacity=0)
        # the million sits just over the outline, where 18d's label was once it is home (the
        # user: as if sitting on the border, not fixed on the screen)
        self.million = crisp_text(_dollars(PRIZE), font_size=COUNTER_SIZE, color=WHITE,
                                  weight=BOLD)
        self.million_buff = COUNTER_Y - self.million.height / 2 - (Y0 + H0)
        self.million.next_to(self.outline, UP, buff=self.million_buff)
        self.true_cam = (1.0, 0.0, 0.0)
        self.fs_name_to, self.fs_value_to = self._fs_labels_at(self.true_cam, beside=True)
        fits(VGroup(self.fs_name_to, self.fs_value_to), "m's labels")

    @subscene
    def zoom_out(self):
        self._setup_zoom_out()
        self.add(self.outline, self.million)
        f = 1 / self.fs_cam[0]
        # everything else off the right (the user, over fading)
        leaving = [self.piece, *self.copy_bars, *self.names, *self.values, self.counter.mob]
        self.million.add_updater(
            lambda m: m.next_to(self.outline, UP, buff=self.million_buff))
        self.whoosh_sfx(2.5)
        self.play(self.fs_bar.animate.scale(f, about_point=self.zoom_q),
                  self.outline.animate.scale(f, about_point=self.zoom_q).set_stroke(opacity=1),
                  self.fs_name.animate.move_to(self.fs_name_to),
                  self.fs_value.animate.move_to(self.fs_value_to),
                  *[m.animate.shift(RIGHT * 2 * OFF) for m in leaving], run_time=2.5)
        self.million.clear_updaters()
        self.remove(*leaving)
        self.fs_cam = self.true_cam
        self.piece = self.copy_bars = self.names = self.values = None
        self.counter = None

    # q : zoom back in, the first spin bar on the left, the Million Dollar Wedge beside it
    def _side_box(self, x, value):
        return self._bar_box(x, SIDE_BOTTOM, value, SIDE_Z)

    def _setup_mdw_beside(self):
        self.side_box, self.side_cam = self._side_box(LEFT_BAR_X, MDW["first_spin"])
        # the zoom that takes the bar there, for the outline to ride
        f = SIDE_Z / self.fs_cam[0]
        p, t = _point(self.fs_cam, X0, Y0), _point(self.side_cam, X0, Y0)
        self.zoom_q = (t - f * p) / (1 - f)
        self.zoom_f = f
        self.fs_name_to, self.fs_value_to = self._fs_labels_at(self.side_cam)
        # First Spin up to the top as the title (17's), not fading (the user, 2026-11-10)
        self.fs_title = P17._title("First Spin")
        # Wedge Values under it, at 15's subtitle size (17g's), in the same play (the user)
        self.subtitle = crisp_text("Wedge Values", font_size=P15.SUBTITLE_SIZE, color=WHITE) \
            .next_to(self.fs_title, DOWN, buff=P15.SUBTITLE_GAP)
        self.wheel = Wheel(round=1)
        # a full Million Dollar Wedge, from the Celebrity Wheel mockup (95h; the user, 2026-11-10)
        self.mdw = _upright(Wheel(celebrity_mdw=True), CELEBRITY_MDW_POS[0]).move_to(
            [MDW_X, WEDGE_Y, 0])
        self.mdw_home = self.mdw.get_center()
        fits(VGroup(self.mdw, self.fs_name_to, self.fs_value_to, self.subtitle),
             "l's wedge and labels")
        # just under the frame's bottom, so it shows from the start (as o's)
        self.mdw.shift(DOWN * (self.mdw.get_top()[1] + config.frame_y_radius))

    @subscene
    def mdw_beside(self):
        self._setup_mdw_beside()
        # the million rides the outline away; the wedge comes in and First Spin goes up to be
        # the title, in the same play (the user, 2026-11-10)
        self.million.add_updater(
            lambda m: m.next_to(self.outline, UP, buff=self.million_buff))
        self.whoosh_sfx(2.0)
        self.play(_to(self.fs_bar, self.side_cam, self.side_box),
                  self.outline.animate.scale(self.zoom_f, about_point=self.zoom_q).set_stroke(opacity=0),
                  FadeOut(self.million), Transform(self.fs_name, self.fs_title),
                  # under First Spin all the way up, fading in (the user, 2026-11-11)
                  UpdateFromAlphaFunc(self.subtitle, lambda m, a: m.next_to(
                      self.fs_name, DOWN, buff=P15.SUBTITLE_GAP).set_opacity(a)),
                  self.fs_value.animate.move_to(self.fs_value_to),
                  self.mdw.animate.move_to(self.mdw_home), run_time=2.0)
        self.million.clear_updaters()
        self.remove(self.outline, self.million)
        self.outline = self.million = self.fs_title = None
        self.fs_box, self.fs_cam = self.side_box, self.side_cam

    # r : on the right, the $800 wedge and an $800 bar, its height labelled
    def _setup_spin_800(self):
        self.wedge = _upright(self.wheel, STEP_POS).move_to([WEDGE_X, WEDGE_Y, 0])
        self.wedge_home = self.wedge.get_center()
        self.step_box, self.step_cam = self._side_box(RIGHT_BAR_X, SPIN["value"])
        self.step_bar = _piece(self.step_cam, self.step_box)
        self.step = CrispCounter("", ValueTracker(SPIN["value"]), left=RIGHT_BAR_X,
                                 y=SIDE_BOTTOM - LABEL_GAP - 0.17, font_size=LABEL_SIZE,
                                 color=WHITE, weight=BOLD, fmt=_dollars, align=ORIGIN)
        # the height to its baseline: the first spin's value sits the same
        self.step.place(y=self.fs_value.get_y())
        fits(VGroup(self.wedge, self.step_bar, self.step.mob), "o's wedge and bar")
        # just under the frame's bottom, so it shows from the start (17's wedges, the user)
        self.wedge.shift(DOWN * (self.wedge.get_top()[1] + config.frame_y_radius))

    @subscene
    def spin_800(self):
        self._setup_spin_800()
        # the wedge and the bar together (the user, 2026-11-10)
        self.quick_whoosh_sfx(0.85)
        self.bars_up_sfx()
        grow_bars(self, [self.step_bar], 0.85,
                  extra=[FadeIn(self.step.mob), self.wedge.animate.move_to(self.wedge_home)])

    def _step_to(self, value, run_time):
        """The $800 bar to `value`, its bottom fixed, the label counting along."""
        box = (X0, Y0, X0 + BAR_W, Y0 + value * UNIT_H)
        self.play(_to(self.step_bar, self.step_cam, box),
                  self.step.count_anim(value, flash="none"), run_time=run_time)
        self.step.end_count()

    # s : x the average copies
    @subscene
    def copies(self):
        self.bars_up_sfx(1)
        self._step_to(SPIN["copies"], 0.76)

    # t : x the chance it is banked
    @subscene
    def no_bankrupt(self):
        self.sfx(BAR_DOWN[0], gain=BAR_DOWN[1])
        self._step_to(SPIN["a"], 0.85)

    # u : plus access to vowels
    @subscene
    def vowels(self):
        self.bars_up_sfx()
        self._step_to(SPIN["cash"], 0.85)

    # v : plus the bonus round EV
    @subscene
    def bonus(self):
        self.bars_up_sfx(1)
        self._step_to(SPIN["total"], 0.76)

    # w : the $800 wedge off the bottom, a mini wheel up; the bar to the wedge average
    def _setup_average(self):
        w = self.wheel
        w.scale(MINI_D / w.ring.width, about_point=w.ring.get_center(), scale_stroke=True)
        w.shift([MINI_X, WEDGE_Y, 0] - w.ring.get_center())
        fits(w, "t's wheel")
        # just under the frame's bottom, so it shows from the start (as o's wedge)
        self.wheel_rise = w.get_top()[1] + config.frame_y_radius
        w.shift(DOWN * self.wheel_rise)

    @subscene
    def average(self):
        self._setup_average()
        box = (X0, Y0, X0 + BAR_W, Y0 + AVERAGE * UNIT_H)
        self.quick_whoosh_sfx(1.5)               # the quick one (the user, 2026-11-11)
        # the wedge just clear of the frame's bottom, as the wheel comes from just under it
        drop = self.wedge.get_top()[1] + config.frame_y_radius
        self.play(self.wedge.animate.shift(DOWN * drop),
                  self.wheel.animate.shift(UP * self.wheel_rise),
                  _to(self.step_bar, self.step_cam, box),
                  self.step.count_anim(AVERAGE, flash="none"), run_time=1.5)
        self.step.end_count()
        self.remove(self.wedge)
        self.wedge = None
