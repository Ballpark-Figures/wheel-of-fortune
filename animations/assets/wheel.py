"""The wheel: its space-by-space layout and a colourless outline builder.

LAYOUT is the S44 Round 1 wheel, transcribed by the user from the WoF History Wiki
(math/RULES.md, "The Round 1 wheel, S44"), with the user's correction of 2026-10-25: the
Wild Card is on the $500 next to the $2,500, and of 2026-10-26: the light-blue space
between the red $700 and the orange $650 is $600, not $500. 24 spaces, clockwise.
The MDW/BANKRUPT space is ONE space split into three thirds: BANKRUPT, the Million
Dollar Wedge, BANKRUPT.
"""
from manim import *
from bpkfigures.style import (crisp_text, LIGHT_YELLOW, LIGHT_PURPLE, LIGHT_ORANGE,
                              LIGHT_RED, LIGHT_BLUE, LIGHT_GREEN, ACCENT_PURPLE)
from config import (BG_COLOR, WHEEL_SILVER, RING_SILVER, PEG_GRAY, HUB_TEAL, WHEEL_PINK, TD_MAGENTA,
                    BLACK_BACKING, WHEEL_PALE_GREEN)

LAYOUT = [
    "BANKRUPT", "$2,500", "WILD CARD", "$900", "$700", "$600", "$650", "$500",
    "$700", "MDW/BANKRUPT", "$600", "$550", "$500", "$600", "BANKRUPT", "$650",
    "$850", "$700", "LOSE A TURN", "$800", "$500", "$650", "$500", "$900",
]
SPLIT_SPACES = {"MDW/BANKRUPT": ["BANKRUPT", "MDW", "BANKRUPT"]}

# (fill, text colour) for the spaces that have one; any other space is unfilled, with
# the wheel's line colour for its text.
# The Top Dollar wedge, sparkly on the real wheel, is a little lighter than the same
# colour elsewhere on this one.
SPARKLY_LIGHTEN = 0.3
MYSTERY_TOP = LIGHT_BLUE                    # the Mystery Wedge shades from blue at the rim
MYSTERY_BOTTOM = LIGHT_PURPLE               #   to purple at the hub
MYSTERY_BADGE = interpolate_color(LIGHT_BLUE, BLACK, 0.35)  # the "?" circle: darker blue
EXPRESS_BLUE = interpolate_color(LIGHT_BLUE, WHITE, 0.35)   # paler blue
SPACE_COLORS = {
    "BANKRUPT": (BLACK, WHITE),
    "MDW": (LIGHT_GREEN, BLACK),
    "LOSE A TURN": (WHITE, BLACK),
    "PRIZE": (WHEEL_SILVER, BLACK),
    "MYSTERY": ((MYSTERY_TOP, MYSTERY_BOTTOM), BLACK),
    "EXPRESS": (EXPRESS_BLUE, LIGHT_YELLOW),
    # spaces.csv's "light cyan"; the user's call (2026-11-04): Express's pale blue
    "FREE PLAY": (EXPRESS_BLUE, LIGHT_YELLOW),     # Express's text too
    "FULL MDW": (LIGHT_GREEN, BLACK),
    "FREE SPIN": (LIGHT_GREEN, BLACK),             # the 1983 wheel's (its olive)
}
# Text outlines (colour, width): drawn behind the letters, so they keep their size.
OUTLINED = {
    "EXPRESS": (BLACK, 5),
    "FREE PLAY": (BLACK, 5),
    "PRIZE": (WHITE, 3),
    "FULL MDW": (WHITE, 3),
}
TD_OUTLINE = (WHITE, 3)     # Top Dollar's, whatever its value
WILD_CARD_FILL = ACCENT_PURPLE  # the card itself, on the Wild Card space
WILD_CARD_TEXT = interpolate_color(LIGHT_GREEN, WHITE, 0.4)  # lightened
WILD_CARD_BORDER = (WHITE, 1.5)   # the card's edge (colour, width)
SPACE_BORDER = (BLACK, 3)   # the landed space's outline (colour, width at full size),
                            # forming as the rest of the wheel dims (the user, 2026-11-05;
                            # thinner than the first 8, then 5)
# Spaces that change during a game (Wheel's wild_card / mdw / prize options).
WILD_POS = LAYOUT.index("WILD CARD")
UNDER_WILD = "$500"                         # the Wild Card sits on a $500
MDW_POS = LAYOUT.index("MDW/BANKRUPT")
UNDER_MDW = ("$500", (WHEEL_PINK, BLACK))   # taking the MDW uncovers a pink $500
PRIZE_POS = 20                              # the purple $500 after the red $800
EXPRESS_POS = 4                             # the red $700 right of the yellow $900
LAT_POS = LAYOUT.index("LOSE A TURN")
MYSTERY_POS = (LAT_POS - 1,                 # 1: on LOSE A TURN's left (counter-clockwise)
               (LAT_POS - 1 + 12) % 24)     # 2: directly opposite it
# Celebrity Wheel's later rounds: four full Million Dollar Wedges, the first on LOSE A
# TURN's left, one opposite it, and one 5 spaces either side of the first (left is
# counter-clockwise).
_FIRST_MDW = LAT_POS - 1
CELEBRITY_MDW_POS = (_FIRST_MDW, (_FIRST_MDW + 12) % 24,
                     (_FIRST_MDW - 5) % 24, (_FIRST_MDW + 5) % 24)
# Top Dollar: its label and (fill, text colour) by value. It sits where LAYOUT has
# "$2,500"; the $2,500 is a little lighter than the same blue elsewhere on the wheel.
TD_POS = LAYOUT.index("$2,500")
TOP_DOLLAR = {
    2500: ("$2,500", (interpolate_color(LIGHT_BLUE, WHITE, SPARKLY_LIGHTEN), BLACK)),
    3500: ("$3,500", (TD_MAGENTA, BLACK)),
    5000: ("$5,000", (WHEEL_SILVER, BLACK)),
}
# Each round's wheel. Round 2 adds the Mystery Wedges and a $3,500 Top Dollar; Round 3
# swaps the Mystery Wedges for Express; Round 4 has neither, and a $5,000 Top Dollar, and
# no Wild Card: it is on the wheel in the first three rounds only (published; and from S26
# on, no landing on it past Round 3 in 4,435 such rounds: check.py wild-card-rounds).
ROUNDS = {
    1: {"top_dollar": 2500, "mystery": False, "express": False, "wild_card": True},
    2: {"top_dollar": 3500, "mystery": True, "express": False, "wild_card": True},
    3: {"top_dollar": 3500, "mystery": False, "express": True, "wild_card": True},
    4: {"top_dollar": 5000, "mystery": False, "express": False, "wild_card": False},
}
# (fill, text colour) by POSITION in LAYOUT, for colours that belong to one space
# rather than to every space of that name. Wins over SPACE_COLORS.
POSITION_COLORS = {
    # 1: Top Dollar, from TOP_DOLLAR
    2: (LIGHT_GREEN, BLACK),        # WILD CARD (on a $500)
    3: (LIGHT_YELLOW, BLACK),       # $900
    4: (LIGHT_RED, BLACK),          # $700
    5: (LIGHT_BLUE, BLACK),         # $600
    8: (LIGHT_YELLOW, BLACK),       # $700, on the MDW/BANKRUPT space's left (seen
    7: (LIGHT_PURPLE, BLACK),       # $500   upright, rim at the top): counter-clockwise
    6: (LIGHT_ORANGE, BLACK),       # $650
    10: (LIGHT_RED, BLACK),         # $600, on the MDW/BANKRUPT space's right
    11: (LIGHT_BLUE, BLACK),        # $550
    12: (LIGHT_GREEN, BLACK),       # $500
    13: (WHEEL_PINK, BLACK),        # $600
    15: (LIGHT_PURPLE, BLACK),      # $650, on the lower BANKRUPT's right
    16: (LIGHT_ORANGE, BLACK),      # $850
    17: (LIGHT_BLUE, BLACK),        # $700
    19: (LIGHT_RED, BLACK),         # $800, after LOSE A TURN
    20: (LIGHT_PURPLE, BLACK),      # $500
    21: (WHEEL_PINK, BLACK),        # $650
    22: (LIGHT_GREEN, BLACK),       # $500
    23: (LIGHT_ORANGE, BLACK),      # $900
}

# spaces.csv's colour names, as this wheel's colours (the user's call, 2026-11-04: each
# the nearest colour already here). A name missing from this table RAISES in
# spaces_layout, so no colour is ever made up for one.
CSV_COLORS = {
    "green": LIGHT_GREEN, "yellow": LIGHT_YELLOW, "red": LIGHT_RED,
    "light blue": LIGHT_BLUE, "orange": LIGHT_ORANGE, "purple": LIGHT_PURPLE,
    "pink": WHEEL_PINK, "pink/salmon": WHEEL_PINK,
    # the 1983 wheel's (the user's calls, 2026-11-06): the S44 wheel's colours where they
    # serve (its two oranges both LIGHT_ORANGE: no two neighbours then match); a lighter
    # green for the $1,000, and the S44 wheel's green for the olive spaces
    "light green": WHEEL_PALE_GREEN, "light yellow": LIGHT_YELLOW, "blue": LIGHT_BLUE,
    "olive gold": LIGHT_GREEN, "light orange": LIGHT_ORANGE,
}


def spaces_layout(spaces):
    """A wheel's (layout, colors, top_dollar_pos) for `Wheel`, from one round's spaces as
    spaces.csv lists them, in position order: (value, kind, color) each. A cash space
    is "$N,NNN" in its csv colour; a word space (BANKRUPT, LOSE A TURN, FREE PLAY, FREE
    SPIN) takes SPACE_COLORS, but its csv colour as the fill where CSV_COLORS has one
    (the 1983 wheel's light-yellow LOSE A TURN; S36's white one and light-cyan FREE PLAY
    are not in it, so keep SPACE_COLORS'). The Top Dollar is the space whose value is in TOP_DOLLAR, with its
    colours there. Only cash and word spaces are handled: a wedge raises."""
    layout, colors, td = [], {}, None
    for i, (value, kind, color) in enumerate(spaces):
        if kind == "cash":
            v = int(value)
            if i == 0 and v in TOP_DOLLAR:
                td = i
                layout.append(TOP_DOLLAR[v][0])
                colors[i] = TOP_DOLLAR[v][1]
                continue
            if color not in CSV_COLORS:
                raise ValueError(f"no wheel colour for spaces.csv's {color!r}")
            layout.append(f"${v:,}")
            colors[i] = (CSV_COLORS[color], BLACK)
        elif value in SPACE_COLORS and value in LABELS:
            layout.append(value)
            if color in CSV_COLORS:
                colors[i] = (CSV_COLORS[color], SPACE_COLORS[value][1])
        else:
            raise ValueError(f"spaces_layout cannot draw {value!r} ({kind})")
    return layout, colors, td


# How each space's label is written, rim first, as on the real wheel. Items:
#   ("v", s)    characters stacked along the radius
# Any item may take a third element, a dict of options:
#   stretch     widen each character by this factor, in a full space only (not a third);
#               near the hub its characters keep their height and only narrow
#   match_prev  the item's characters take the size the item before it was given
#   fill        the label is stretched lengthwise to reach all the way to the hub
#   scale       ("$" only) the dollar sign's size, relative to the usual
#   tall        ("h" only) the word stretched taller by this factor
#   size        ("h" only) the font size, relative to LABEL_FONT_SIZE
#   weight      ("h" only) a font weight in place of BOLD
#   gap         the space before this item, in place of ITEM_GAP
#   color       the item's text colour, in place of the space's
#   squash      if the label runs into the hub, this item alone is made shorter to fit,
#               and its characters all narrow by one factor (no taper) to fit the wedge
#   ("n", s)    digits stacked along the radius, at the values' larger size
#   ("h", s)    a word written across the wedge
#   ("$",)      the small dollar sign over a value
#   ("card", s) a small card with a word across it
#   ("badge", s) a filled circle (MYSTERY_BADGE) with a character in it
# The Wild Card sits on a $500 space; the card covers the 5, so "00" shows below it.
BANKRUPT_STRETCH = 2.0      # a full BANKRUPT space's letters, widened by this much
PRIZE_STRETCH = 1.6         # PRIZE, likewise
TURN_STRETCH = 1.6          # LOSE A TURN's TURN, likewise
MIN_STEM = 1.0              # thinnest a narrowed widened letter's strokes may get, as a
                            # multiple of plain Inter Bold's (widened letters are 1.6)
MYSTERY_DOLLAR_SCALE = 1.5  # the Mystery Wedge's $, relative to a value's
MYSTERY_GAP = 0.03          # the space between its ?, $ and 1000
FULL_MDW_DOLLAR_SCALE = 1.7 # the full MDW's large $, relative to a value's
FULL_MDW_GAP = 0.05         # the space between its ONE, MILLION, $ and DOLLARS
LABELS = {
    "BANKRUPT": [("v", "BANKRUPT", {"stretch": BANKRUPT_STRETCH})],
    "LOSE A TURN": [("h", "LOSE"), ("v", "A", {"match_prev": True}),
                    ("v", "TURN", {"stretch": TURN_STRETCH})],
    # written like LOSE A TURN (a placeholder: no reference image of the S36 space yet)
    "FREE PLAY": [("h", "FREE", {"tall": 1.8}), ("h", "PLAY", {"tall": 1.8, "color": WHITE})],
    # the 1983 drawing's: a small FREE across the rim, SPIN stacked below it
    "FREE SPIN": [("h", "FREE", {"size": 0.6}), ("v", "SPIN", {"stretch": TURN_STRETCH})],
    "WILD CARD": [("card", "WILD"), ("n", "00", {"squash": True})],
    "MDW": [("h", "ONE"), ("v", "MILLION")],
    "PRIZE": [("v", "PRIZE", {"stretch": PRIZE_STRETCH, "fill": True})],
    "FULL MDW": [("h", "ONE", {"size": 0.35}), ("h", "MILLION", {"gap": FULL_MDW_GAP}),
                 ("$", "", {"scale": FULL_MDW_DOLLAR_SCALE, "gap": FULL_MDW_GAP}),
                 ("h", "DOLLARS", {"gap": FULL_MDW_GAP})],
    "EXPRESS": [("h", "EXPRESS", {"tall": 1.4, "weight": HEAVY}),
                ("$", "", {"scale": MYSTERY_DOLLAR_SCALE, "gap": MYSTERY_GAP}),
                ("n", "1000", {"squash": True, "gap": MYSTERY_GAP})],
    "MYSTERY": [("badge", "?"),
                ("$", "", {"scale": MYSTERY_DOLLAR_SCALE, "gap": MYSTERY_GAP}),
                ("n", "1000", {"squash": True, "gap": MYSTERY_GAP})],
}

WHEEL_RADIUS = 3.5          # leaves room above the ring for the pointers
HUB_FRACTION = 0.4           # the centre circle's radius, as a fraction of the wheel's
RING_WIDTH = 0.2            # the silver ring outside the rim
PEG_COUNT = 72              # evenly spaced, one on every space boundary
PEG_RADIUS = 0.055
LABEL_FONT_SIZE = 30
VALUE_FONT_SIZE = 42        # a dollar value's digits
DOLLAR_SCALE = 0.5          # the $ over a value, relative to the digits
CHAR_GAP = 0.05             # gap between stacked characters
ITEM_GAP = 0.1              # gap between a label's items ($, words, card)
LABEL_RIM_GAP = 0.12        # rim to the label's first item
LABEL_HUB_GAP = 0.12        # label's last item to the hub
WIDTH_FILL = 0.8            # widest a piece may be, as a fraction of the wedge's width
THIRD_WIDTH_FILL = 0.92     # the same, in a split space's thin thirds
CARD_WIDTH_FILL = 0.75      # the WILD card's width, as a fraction of the wedge's
WILD_WEIGHT = HEAVY          # WILD's letters: Inter Black, heavier than the labels' Bold
WILD_GAP = 0.02             # least clearance between neighbouring letters of WILD
BADGE_RADIUS = 0.2           # the Mystery Wedge's "?" circle, before fitting the wedge
CARD_INSET = 0.1            # the WILD card's margin around its word, each dimension


# ── how a spin moves ─────────────────────────────────────────────────────────────
# A spin is a short push up to top speed, then a long slowdown to a stop. The speed rises
# smoothly (half a cosine) over the first SPIN_RAMP of the time, then falls as
# (1 - u) ** SPIN_EASE over the rest, u running 0 to 1. SPIN_EASE = 1 is a constant
# slowdown (plain friction) and stops abruptly; larger values spend longer creeping at
# the end, the way a wheel ticks slowly past its last few pegs.
SPIN_RAMP = 0.12            # the push, as a fraction of the spin's time
SPIN_EASE = 1.7
SPIN_PEAK_RPS = 0.8         # top speed (revolutions a second) the default turns aim for
REGULAR_SPIN = 7.0          # a whole spin's length, push to stop (95wheel_test's)


def spin_area(ramp=SPIN_RAMP, ease=SPIN_EASE):
    """The distance covered at a peak speed of 1 over a time of 1."""
    return ramp / 2 + (1 - ramp) / (ease + 1)


def spin_rate(ramp=SPIN_RAMP, ease=SPIN_EASE):
    """The spin's rate function: the fraction of its rotation done at time fraction s."""
    vmax = 1 / spin_area(ramp, ease)

    def rate(s):
        if ramp == 0:                                   # already at top speed
            return 1 - (1 - s) ** (ease + 1)
        if s <= ramp:
            return vmax * (s / 2 - ramp / TAU * np.sin(PI * s / ramp))
        u = (s - ramp) / (1 - ramp)
        return vmax * (ramp / 2 + (1 - ramp) / (ease + 1) * (1 - (1 - u) ** (ease + 1)))
    return rate


# The three contestants' pointers, outside the ring, pointing at the hub. Yellow is at
# the top (the one a spin lands on); blue 60 degrees clockwise of it, red 60 counter-
# clockwise. They do not turn with the wheel.
POINTERS = ((PI / 2, LIGHT_YELLOW), (PI / 2 - PI / 3, LIGHT_BLUE),
            (PI / 2 + PI / 3, LIGHT_RED))
POINTER_WIDTH = 3.0         # across the base
POINTER_LENGTH = 0.76       # base to tip: the yellow one's base on the frame's top
POINTER_GAP = 0.04          # tip to the ring
# The flappers: a white teardrop hanging from each pointer into the ring, its tip between
# two pegs. A circle at the top, joined to the tip by the two
# tangent lines, so it is a triangle plus about 60% of a circle.
FLAPPER_RADIUS = 0.105      # the round top
FLAPPER_REACH = 0.33        # from the circle's centre down to the tip
FLAPPER_LIFT = 0.03         # the tip's distance outside the pegs' centres: shallow
                            # enough that a peg slips past before the next stop
FLAPPER_COLOR = WHITE
FLAPPER_OUTLINE = (BLACK, 2)    # (colour, width)
# How the flappers move (Pointers.track). Each pivots on its round top, on a spring that
# pulls it back to pointing at the hub; a peg that reaches it pushes it aside, and it
# rides along the peg until the peg slips past its tip. At speed the next peg arrives
# before it can fall back, so it rides high; as the wheel slows it drops between pegs.
FLAPPER_SPRING_HZ = 8.0     # how fast it springs back: its natural frequency
FLAPPER_DAMPING = 0.8       # 0 swings forever, 1 returns without overshooting (the
                            # user, 2026-11-05: less bounce than the first 0.4)
FLAPPER_STEPS = 10          # physics steps per frame, so the frame rate barely matters


class Pointers(VGroup):
    """The pointers round `wheel`, each with its flapper. Role handles: `.yellow`,
    `.blue`, `.red`, and `.flappers` (in the same order).

    `seats`: which pointers to build (POINTERS order); `triangles=False` builds only the
    flappers (the bonus wheel's, 14c); `flapper_scale` sizes the flappers' round top and
    reach (not their lift, which sets how they meet the pegs). The flappers react to the
    wheel's own pegs, so this works on the bonus wheel (48) as on a round one (72)."""

    def __init__(self, wheel, seats=("yellow", "blue", "red"), *, triangles=True,
                 flapper_scale=1.0, **kwargs):
        super().__init__(**kwargs)
        names = ("yellow", "blue", "red")
        self._seats = [s for s in names if s in seats]
        self._angles = [POINTERS[names.index(s)][0] for s in self._seats]
        self._rho = FLAPPER_RADIUS * flapper_scale
        self._reach = FLAPPER_REACH * flapper_scale
        center = wheel.ring.get_center()
        tip_r = wheel.radius + RING_WIDTH + POINTER_GAP
        if triangles:
            for s in self._seats:
                angle, color = POINTERS[names.index(s)]
                out = np.array([np.cos(angle), np.sin(angle), 0.0])
                side = np.array([-out[1], out[0], 0.0])
                base = center + out * (tip_r + POINTER_LENGTH)
                tri = Polygon(center + out * tip_r, base + side * POINTER_WIDTH / 2,
                              base - side * POINTER_WIDTH / 2, stroke_width=0,
                              fill_color=color, fill_opacity=1)
                self.add(tri)
                setattr(self, s, tri)
        # each flapper's tip among the pegs, just outside their centres: built at the
        # top, then turned to its pointer
        tip = center + UP * (wheel.radius + RING_WIDTH / 2 + FLAPPER_LIFT)
        self.flappers = VGroup(*[
            self._flapper(tip, self._rho, self._reach).rotate(angle - PI / 2,
                                                              about_point=center)
            for angle in self._angles])
        self.add(self.flappers)
        # each flapper's hinge as a point that moves and scales with the pointers, so a
        # flapper always turns about its own pivot (worked out each frame from the ring's
        # box instead, the pivot wobbled as the ring turned and the flappers crept off
        # centre over a scene)
        hinge_top = tip + UP * self._reach
        self.hinges = VGroup(*[
            VectorizedPoint(hinge_top).rotate(angle - PI / 2, about_point=center)
            for angle in self._angles])
        self.add(self.hinges)

        # for track(): each flapper's hinge, and its outline as seen from the hinge, at
        # rest and drawn at the top (distance, and angle from straight down, + to the
        # right); then its swing and swing speed
        self._center = center
        self._ring_width = wheel.ring.width
        self._peg_r = wheel.radius + RING_WIDTH / 2
        self._peg_count = len(wheel.pegs)
        self._hinge_r = self._peg_r + FLAPPER_LIFT + self._reach
        hinge = tip + UP * self._reach
        pts = self._outline(tip, self._rho, self._reach) - hinge
        self._out_d = np.hypot(pts[:, 0], pts[:, 1])
        self._out_a = np.arctan2(pts[:, 0], -pts[:, 1])
        self._swing = np.zeros(len(self._angles))
        self._speed = np.zeros(len(self._angles))
        self._wheel = None
        self._last = None
        self._clock = 0.0           # seconds of tracking so far
        self._touch = -1            # the peg last pushing the yellow flapper
        self._hits = []             # when a new peg reached it, not yet taken

    # ── flapper physics ─────────────────────────────────────────────────────────

    def track(self, wheel):
        """Make the flappers react to `wheel`'s pegs from now on (an updater; call it
        in a subscene body, before the wheel moves)."""
        self._wheel = wheel
        self._last = None
        self.add_updater(Pointers._step)
        return self

    def take_hits(self, min_top=None):
        """The peg hits since the last call, each as seconds before NOW (negative), for
        `scene.sfx(name, at=...)` right after the play. Only the yellow flapper's: the
        pointers are a whole number of pegs apart, so all three are hit together.
        min_top: only the hits made while the top of the wheel's ring was above this y
        (e.g. the frame's bottom edge, for no sound before the wheel is on screen)."""
        out = [t - self._clock for t, top in self._hits
               if min_top is None or top > min_top]
        self._hits = []
        return out

    def of(self, seat):
        """`seat`'s pointer and flapper."""
        k = ("yellow", "blue", "red").index(seat)
        return VGroup(self[k], self.flappers[k])

    def others(self, seat="yellow"):
        """Every pointer and flapper but `seat`'s (the spinner's): pointers first, then
        flappers, each in POINTERS order (yellow, blue, red)."""
        seats = ("yellow", "blue", "red")
        keep = [k for k, s in enumerate(seats) if s != seat]
        return VGroup(*[self[k] for k in keep], *[self.flappers[k] for k in keep])

    def untrack(self):
        self.remove_updater(Pointers._step)
        return self

    def _peg_angle(self):
        """The angle of the wheel's first peg now: how far the wheel has turned."""
        p = self._wheel.pegs[0].get_center() - self._wheel.ring.get_center()
        return np.arctan2(p[1], p[0])

    def _step(self, dt):
        now = self._peg_angle()
        if self._last is None or dt <= 0:
            self._last = now
            return
        # the turn since the last frame, unwrapped, spread over the steps
        turn = (now - self._last + PI) % TAU - PI
        start = self._last
        self._last = now
        k = TAU * FLAPPER_SPRING_HZ
        c = 2 * FLAPPER_DAMPING * k
        h = dt / FLAPPER_STEPS
        old = self._swing.copy()
        t0 = self._clock
        self._clock += dt
        for n in range(1, FLAPPER_STEPS + 1):
            first = start + turn * n / FLAPPER_STEPS
            pegs = first - np.arange(self._peg_count) * TAU / self._peg_count
            for f, angle in enumerate(self._angles):
                # spring, then the pegs as a hard stop
                self._speed[f] += (-k * k * self._swing[f] - c * self._speed[f]) * h
                swing = self._swing[f] + self._speed[f] * h
                need, peg = self._pushed_to(pegs - angle, swing)
                if need > swing:
                    if f == 0 and peg != self._touch:
                        self._touch = peg
                        self._hits.append((t0 + h * n, self._wheel.ring.get_top()[1]))
                    self._speed[f] = max(self._speed[f], (need - self._swing[f]) / h)
                    swing = need
                self._swing[f] = swing
        # each about its own hinge point, which moves and scales with the pointers (the
        # physics runs in the size they were built at)
        for f, flap in enumerate(self.flappers):
            flap.rotate(self._swing[f] - old[f], about_point=self.hinges[f].get_center())

    def _pushed_to(self, rel, swing):
        """The least swing that keeps every peg behind the flapper out of it, and which
        peg sets it (-1 if none). `rel` is each peg's angle from the flapper's pointer
        (clockwise motion makes it fall)."""
        x = -self._peg_r * np.sin(rel)                  # pegs, with the pointer at the top
        y = self._peg_r * np.cos(rel) - self._hinge_r                     # from the hinge
        d = np.hypot(x, y)
        psi = np.arctan2(x, -y)                         # from straight down, + right
        r = PEG_RADIUS
        near = (d < self._out_d.max() + r) & (psi < swing) & (np.abs(psi) < PI / 2)
        need, peg = swing, -1
        for k in np.nonzero(near)[0]:
            dp, pp = d[k], psi[k]
            cos = (self._out_d ** 2 + dp ** 2 - r ** 2) / (2 * self._out_d * dp)
            hit = np.abs(cos) < 1
            if hit.any():
                n = np.max(pp - self._out_a[hit] + np.arccos(cos[hit]))
                if n > need:
                    need, peg = n, k
        return need, peg

    @staticmethod
    def _dir(a):
        return np.array([np.cos(a), np.sin(a), 0.0])

    @staticmethod
    def _outline(tip, rho=FLAPPER_RADIUS, reach=FLAPPER_REACH):
        """Points round the flapper's edge, drawn at the top: the two straight sides
        sampled finely, and the round top."""
        c = tip + UP * reach
        half = PI / 2 - np.arcsin(rho / reach)
        start, sweep = -PI / 2 + half, TAU - 2 * half
        arc = [c + rho * np.array([np.cos(start + sweep * k / 40),
                                   np.sin(start + sweep * k / 40), 0.0])
               for k in range(41)]
        sides = [tip + (q - tip) * t for q in (arc[0], arc[-1])
                 for t in np.linspace(0, 1, 20)]
        return np.array(sides + arc)

    @staticmethod
    def _flapper(tip, rho=FLAPPER_RADIUS, reach=FLAPPER_REACH):
        c = tip + UP * reach
        half = PI / 2 - np.arcsin(rho / reach)      # tip direction to each tangent point
        down = -PI / 2
        start, sweep = down + half, TAU - 2 * half  # round the top, the long way
        arc = [c + rho * np.array([np.cos(start + sweep * k / 40),
                                   np.sin(start + sweep * k / 40), 0.0])
               for k in range(41)]
        flap = Polygon(tip, *arc, stroke_color=FLAPPER_OUTLINE[0],
                       stroke_width=FLAPPER_OUTLINE[1], fill_color=FLAPPER_COLOR,
                       fill_opacity=1)
        flap.joint_type = LineJointType.ROUND
        return flap


class OutlinedLabel(VGroup):
    """An outlined label (PRIZE, Top Dollar, Express, ...) that DIMS BY COLOUR, as a black
    space's grey backing makes BANKRUPT dim to grey (the user, 2026-11-09).

    Its outline is a background stroke drawn behind its letters. At full opacity the
    letters cover the inner half of it; dimmed by opacity they let it through, so the
    letters washed out white and the outline read extra white. So a dim (set_fill or
    set_opacity with an opacity and no colour, as every dim here is) is taken instead as
    colours: each letter and its outline, fully opaque, in the colour it would show dimmed
    over its space's fill (itself as dimmed, over the background). At 1 the label is
    exactly as built. Anything giving a colour or a width goes through as usual."""

    @staticmethod
    def adopt(label, fills):
        """Make the VGroup `label`, drawn on the sectors `fills`, one of these."""
        label.__class__ = OutlinedLabel
        label.fills = list(fills)
        label.dim = 1.0
        label.base = [(m, m.get_fill_color(), m.get_fill_opacity(),
                       m.get_stroke_color(), m.get_stroke_opacity(),
                       m.get_stroke_color(background=True),
                       m.get_stroke_opacity(background=True))
                      for m in label.family_members_with_points()]
        return label

    def _recolor(self):
        d = self.dim
        under = ManimColor(BG_COLOR)
        if self.fills:                  # an unfilled space shows the background
            fill = self.fills[0]
            under = interpolate_color(under, fill.get_fill_color(), fill.get_fill_opacity())
        for m, fc, fo, sc, so, bc, bo in self.base:
            if d >= 1:
                m.set_fill(fc, opacity=fo, family=False)
                m.set_stroke(sc, opacity=so, family=False)
                m.set_stroke(bc, opacity=bo, background=True, family=False)
                continue
            mix = lambda c: interpolate_color(under, c, d)
            m.set_fill(mix(fc), opacity=1 if fo > 0 else 0, family=False)
            m.set_stroke(mix(sc), opacity=1 if so > 0 else 0, family=False)
            m.set_stroke(mix(bc), opacity=1 if bo > 0 else 0, background=True, family=False)

    def set_fill(self, color=None, opacity=None, family=True):
        if color is None and opacity is not None and hasattr(self, "base"):
            self.dim = opacity
            self._recolor()
            return self
        return super().set_fill(color, opacity, family)

    def set_stroke(self, color=None, width=None, opacity=None, background=False,
                   family=True):
        if color is None and width is None and opacity is not None and hasattr(self, "base"):
            return self                 # the fill's dim has set the outline already
        return super().set_stroke(color=color, width=width, opacity=opacity,
                                  background=background, family=family)


class Wheel(VGroup):
    """The wheel: coloured spaces with no border lines, a teal hub, a silver pegged ring.

    Space 0 is centred at the top and the order runs CLOCKWISE. Each label is written
    from the rim toward the hub, upright relative to its space (so the bottom spaces
    read upside down), and shrunk only as far as it needs to fit its wedge.
    A silver ring sits outside the rim, carrying PEG_COUNT pegs evenly spaced, one on
    every space boundary.
    The hub is teal; spaces in POSITION_COLORS or SPACE_COLORS are filled, with their
    own text colour.
    Role handles: `.ring`, `.pegs`, `.hub`, `.fills`, `.labels` (one per space,
    a split space's labels grouped in order), and
    `.space_angle(i)` (the angle of space i's centre, radians, manim convention).
    """

    def __init__(self, radius=WHEEL_RADIUS, color=WHITE, layout=LAYOUT, *, round=1,
                 wild_card=None, mdw=True, prize=False, mystery_1=None,
                 mystery_2=None, top_dollar=None, express=None, celebrity_mdw=False,
                 colors=None, top_dollar_pos=None, **kwargs):
        """round: the round whose wheel this is; it sets the defaults in ROUNDS (Top
        Dollar, the Mystery Wedges, Express, the Wild Card), and any option passed explicitly overrides them.
        top_dollar: the Top Dollar value, a key of TOP_DOLLAR.
        wild_card=False: the Wild Card has been taken, uncovering its $500.
        mdw=False: the MDW and its two BANKRUPTs have been taken, uncovering a pink $500.
        prize=True: a silver PRIZE wedge sits on the purple $500 after the red $800.
        mystery_1=True: a Mystery Wedge on LOSE A TURN's left; mystery_2=True: one
        directly opposite that.
        celebrity_mdw=True: Celebrity Wheel's four full Million Dollar Wedges
        (CELEBRITY_MDW_POS), in place of whatever is there.
        express=True: Express on the red $700 right of the yellow $900.
        colors: {position: (fill, text colour)} for a `layout` that is not the S44 wheel
        (e.g. from spaces_layout); every S44 option above is then ignored, and
        top_dollar_pos names the Top Dollar space (for its outline), if any."""
        super().__init__(**kwargs)
        self.layout = list(layout)
        self.turned = 0.0           # the wheel's rotation so far, counter-clockwise
        if colors is not None:
            self._build(dict(colors), top_dollar_pos, radius, color)
            return
        position_colors = dict(POSITION_COLORS)
        defaults = ROUNDS[round]
        if top_dollar is None:
            top_dollar = defaults["top_dollar"]
        if mystery_1 is None:
            mystery_1 = defaults["mystery"]
        if mystery_2 is None:
            mystery_2 = defaults["mystery"]
        if express is None:
            express = defaults["express"]
        if wild_card is None:
            wild_card = defaults["wild_card"]
        self.layout[TD_POS], position_colors[TD_POS] = TOP_DOLLAR[top_dollar]
        if not wild_card:
            self.layout[WILD_POS] = UNDER_WILD
        if not mdw:
            self.layout[MDW_POS] = UNDER_MDW[0]
            position_colors[MDW_POS] = UNDER_MDW[1]
        if prize:
            self.layout[PRIZE_POS] = "PRIZE"
            position_colors.pop(PRIZE_POS, None)
        if express:
            self.layout[EXPRESS_POS] = "EXPRESS"
            position_colors.pop(EXPRESS_POS, None)
        for on, pos in zip((mystery_1, mystery_2), MYSTERY_POS):
            if on:
                self.layout[pos] = "MYSTERY"
                position_colors.pop(pos, None)
        if celebrity_mdw:
            for pos in CELEBRITY_MDW_POS:
                self.layout[pos] = "FULL MDW"
                position_colors.pop(pos, None)
        self._build(position_colors, TD_POS, radius, color)

    def _build(self, position_colors, td_pos, radius, color):
        self.radius = radius
        self.hub_radius = radius * HUB_FRACTION
        n = len(self.layout)
        self.step = TAU / n

        self.hub = Circle(radius=self.hub_radius, stroke_width=0,
                          fill_color=HUB_TEAL, fill_opacity=1)
        self.fills = VGroup()
        self.labels = VGroup()
        self._space_fills = [[] for _ in self.layout]     # space i's sectors, for space()
        self._label_colors = {}                           # a whole space's text colour
        for i, name in enumerate(self.layout):
            parts = SPLIT_SPACES.get(name)
            if not parts:
                colors = position_colors.get(i) or SPACE_COLORS.get(name)
                self._fill(colors, self._edge_angle(i), self.step, i)
                self._label_colors[i] = colors[1] if colors else color
                label = self._label(name, self.space_angle(i), self.step,
                                    self._label_colors[i])
                outline = TD_OUTLINE if i == td_pos else OUTLINED.get(name)
                if outline is not None:
                    label.set_stroke(outline[0], width=outline[1], background=True)
                    for m in label.family_members_with_points():
                        m.joint_type = LineJointType.ROUND  # no spikes at sharp corners
                    OutlinedLabel.adopt(label, self._space_fills[i])
                self.labels.add(label)
                continue
            k = len(parts)
            for j, part in enumerate(parts):
                self._fill(SPACE_COLORS.get(part),
                           self._edge_angle(i) - self.step * j / k, self.step / k, i)
            self.labels.add(VGroup(*[
                self._label(part, self._edge_angle(i) - self.step * (j + 0.5) / k,
                            self.step / k,
                            SPACE_COLORS[part][1] if part in SPACE_COLORS else color,
                            fill=THIRD_WIDTH_FILL, third=True)
                for j, part in enumerate(parts)
            ]))
        self.ring = Annulus(inner_radius=radius, outer_radius=radius + RING_WIDTH,
                            fill_color=RING_SILVER, fill_opacity=1, stroke_width=0)
        peg_r = radius + RING_WIDTH / 2
        self.pegs = VGroup(*[
            Dot(peg_r * self._dir(self._edge_angle(0) - k * TAU / PEG_COUNT),
                radius=PEG_RADIUS, color=PEG_GRAY)
            for k in range(PEG_COUNT)
        ])
        # each space's outline, unseen until it is landed on (border, scoreboard.spin_dims)
        self.borders = VGroup(*[
            AnnularSector(inner_radius=self.hub_radius, outer_radius=radius,
                          start_angle=self._edge_angle(i) - self.step, angle=self.step,
                          fill_opacity=0, stroke_color=SPACE_BORDER[0],
                          stroke_width=SPACE_BORDER[1], stroke_opacity=0)
            for i in range(n)
        ])
        for b in self.borders:
            b.joint_type = LineJointType.MITER
        self.add(self.ring, self.pegs, self.fills, self.hub, self.labels, self.borders)

    def undim(self):
        """Every piece back to full opacity at once, and every border back to unseen
        (before another spin, off screen)."""
        self.set_opacity(1)
        self.borders.set_fill(opacity=0).set_stroke(opacity=0)
        return self

    def border(self, i):
        """Space i's outline (unseen until faded in: its stroke opacity is 0)."""
        return self.borders[i]

    def space(self, i):
        """Space i's fill(s) and label, as a VGroup (the pieces stay in the wheel)."""
        return VGroup(*self._space_fills[i], self.labels[i])

    def other_spaces(self, i):
        """Every space's fill and label but space i's."""
        return VGroup(*[self.space(j) for j in range(len(self.layout)) if j != i])

    def relabel(self, i, digits, length=1.0):
        """For value space i, stopped at the top: (its label, the label it would have if
        its value were `digits` with no "$", e.g. "1700"), the new one sized to fit the
        wedge as any label is, then shrunk to `length` times the old label's length and
        centred on the stretch of the wedge the old one filled. It is grouped like the old -- its first
        digit standing for the "$", the rest for the old digits -- so Transform(old, new)
        turns the "$" into that digit and resizes and moves the others to fit."""
        new = self._label(digits, self.space_angle(i), self.step, self._label_colors[i],
                          items=[("n", digits, {"squash": True})])
        new.rotate(self.turned, about_point=ORIGIN)
        k = self.ring.width / (2 * (self.radius + RING_WIDTH))
        new.scale(k, about_point=ORIGIN, scale_stroke=True).shift(self.ring.get_center())
        old = self.labels[i]
        new.scale(length * old.height / new.height, scale_stroke=True).move_to(old)
        d = new[0]
        return old, VGroup(VGroup(d[0]), VGroup(*d[1:]))

    def relabel_anim(self, i, digits, length=1.0, **kwargs):
        """The animation of value space i's label turning into `digits` with no "$" (as
        relabel() makes it: grouped so the "$" becomes the first digit, the length
        `length` times the old label's), which may play while the wheel is still
        turning: each frame it is drawn where space i is now. Play it AFTER the spin in
        the same play, so it reads the wheel's pose once the spin has moved it."""
        return _Relabel(self, i, digits, length, **kwargs)

    def _local_labels(self, i, digits, length):
        """Space i's label and its `digits` relabel, built upright with the space at the
        top of an unturned, unscaled wheel centred at the origin."""
        old = self._label(self.layout[i], PI / 2, self.step, self._label_colors[i])
        new = self._label(digits, PI / 2, self.step, self._label_colors[i],
                          items=[("n", digits, {"squash": True})])
        # its hub end where the old one's is, as every label's is: the room it gives up
        # comes off the rim end
        new.scale(length * old.height / new.height, scale_stroke=True)
        new.move_to(old, aligned_edge=DOWN)
        d = new[0]
        return old, VGroup(VGroup(d[0]), VGroup(*d[1:]))

    def pose(self):
        """(centre, scale, turn) of the wheel now: where it is, how much it has been
        scaled since it was built, and how far it has turned (radians, anticlockwise).
        The scale is a peg's distance from the centre over its distance when built: the
        ring's width, used before, swells by up to 3.5% as the pegged ring turns, which
        made a relabel pulse in size during a spin (13d, 2026-11-10)."""
        c = self.ring.get_center()
        p = self.pegs[0].get_center() - c
        turn = np.arctan2(p[1], p[0]) - self._edge_angle(0)
        return c, np.linalg.norm(p) / (self.radius + RING_WIDTH / 2), turn

    def _fill(self, colors, edge_angle, width, space=None):
        """A sector filled with `colors`' fill, if any, from `edge_angle` clockwise."""
        if not colors:
            return
        sector = AnnularSector(
            inner_radius=self.hub_radius, outer_radius=self.radius,
            start_angle=edge_angle - width, angle=width, stroke_width=0)
        if isinstance(colors[0], (list, tuple)):
            # a gradient, first colour at the rim, last at the hub
            sector.set_fill(list(colors[0]), opacity=1)
            sector.set_sheen_direction(-self._dir(edge_angle - width / 2))
        else:
            sector.set_fill(colors[0], opacity=1)
            if ManimColor(colors[0]).to_hex() == "#000000":
                # a black space fades toward the navy behind the wheel and stays black, so
                # it gets an opaque grey backing (never dimmed: not in space()) to fade to
                self.fills.add(sector.copy().set_fill(BLACK_BACKING, opacity=1))
        self.fills.add(sector)
        if space is not None:
            self._space_fills[space].append(sector)

    def _label(self, name, angle, width_angle, color, fill=WIDTH_FILL, third=False,
               items=None):
        """`name`'s label, built upright with the rim at the top, then turned into place.

        Pieces (a $, a word, a card, one stacked character) are laid from the rim inward,
        each at full size unless the wedge is too narrow where it sits, in which case it
        takes the largest size that leaves `fill` of the wedge's width. So characters in
        a narrow wedge taper toward the hub, except in a widened item, whose characters
        keep their height and narrow instead. If the label then runs into the hub, the whole of it shrinks
        about its top.
        """
        if items is None:
            items = LABELS.get(name)
        if items is None:
            # a value's digits are sized together, all one size (shortened if they
            # would run into the hub), so a long value's last digit is not smaller
            items = [("$",), ("n", name[1:].replace(",", ""), {"squash": True})] \
                if name.startswith("$") \
                else [("v", name)]

        def allowed(r):
            return fill * 2 * r * np.tan(width_angle / 2)

        top = self.radius - LABEL_RIM_GAP
        y = top
        col = VGroup()
        def fit(piece, y):
            """The largest scale <= 1 at which `piece`, its top at y, fits the wedge."""
            s = 1.0
            for _ in range(4):
                s = min(1.0, allowed(y - piece.height * s) / piece.width)
            return s

        prev_scale = 1.0
        for n_item, item in enumerate(items):
            group = VGroup()
            pieces = self._pieces(item, (item[2] if len(item) > 2 else {}).get("color", color),
                                  third)
            # A widened item (BANKRUPT, TURN) keeps its characters' full height; where
            # the wedge is too narrow, only their width gives. Each character narrows in
            # proportion to the wedge's width where it sits, relative to the first
            # character's, so the letters taper with the wedge (and, if the widest
            # would not fit even at the first, all narrow by that much more). Narrowing
            # thins vertical
            # strokes; once they would be thinner than MIN_STEM times plain Inter
            # Bold's, each character is outlined in its own colour by the difference.
            opts = item[2] if len(item) > 2 else {}
            narrow_only = "stretch" in opts and not third
            if narrow_only:
                stem = self._text("I", LABEL_FONT_SIZE, color).width
                widest = max(p.width for p, _ in pieces)
                first = None
            match = prev_scale if opts.get("match_prev") else None
            for n_piece, (piece, fixed_height) in enumerate(pieces):
                if n_item or n_piece:
                    y -= CHAR_GAP if n_piece else opts.get("gap", ITEM_GAP)
                if narrow_only:
                    room = allowed(y - piece.height)
                    if first is None:
                        first, g = room, min(1.0, room / widest)
                    if opts["stretch"] > 1:
                        f = g * room / first    # widened letters taper with the wedge
                    else:
                        f = min(1.0, room / piece.width)  # others narrow only to fit
                    if f < 1:
                        piece.stretch(f, 0)
                        thin = stem * (MIN_STEM - opts["stretch"] * f)
                        if thin > 0:
                            # a stroke of width k adds k/100 of a unit across a stroke
                            piece.set_stroke(color, width=thin * 100)
                elif opts.get("squash"):
                    pass                        # sized as a whole, after placement
                elif fixed_height:
                    # the card: its height is fixed, only its width gives
                    card, word = piece
                    w = allowed(y - card.height) * CARD_WIDTH_FILL / fill
                    card.stretch_to_fit_width(w)
                    self._diagonal_word(word, card, w)
                else:
                    k = fit(piece, y)
                    prev_scale = min(k, match) if match is not None else k
                    piece.scale(prev_scale)
                piece.move_to(UP * (y - piece.height / 2))
                y -= piece.height
                group.add(piece)
            col.add(group)

        bottom = self.hub_radius + LABEL_HUB_GAP
        squash = [n for n, it in enumerate(items) if len(it) > 2 and it[2].get("squash")]
        if squash:
            grp = col[squash[0]]
            g_top = grp.get_top()[1]
            if y < bottom:
                h = g_top - grp.get_bottom()[1]
                grp.stretch((h - (bottom - y)) / h, 1, about_point=UP * g_top)
                y = bottom
            widest = max(m.width for m in grp)
            f = min(1.0, allowed(grp.get_bottom()[1]) / widest)
            for m in grp:
                m.stretch(f, 0)
        if y < bottom:
            col.scale((top - bottom) / (top - y), about_point=UP * top,
                      scale_stroke=True)
        elif any(len(it) > 2 and it[2].get("fill") for it in items):
            col.stretch((top - bottom) / (top - y), 1, about_point=UP * top)

        col.rotate(angle - PI / 2, about_point=ORIGIN)
        return col

    @staticmethod
    def _diagonal_word(word, card, width):
        """Lay `word`'s letters, each upright, from the card's top left to its bottom
        right, at the largest size where no two neighbours touch."""
        W, H = width - CARD_INSET, card.height - CARD_INSET
        lw = max(m.width for m in word)
        lh = max(m.height for m in word)
        n = len(word)

        def ok(s):
            if lw * s > W or lh * s > H:
                return False
            if n == 1:
                return True
            dx, dy = (W - lw * s) / (n - 1), (H - lh * s) / (n - 1)
            return dx >= lw * s + WILD_GAP or dy >= lh * s + WILD_GAP

        lo, hi = 0.0, min(W / lw, H / lh)
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if ok(mid) else (lo, mid)
        s = lo
        dx = (W - lw * s) / (n - 1) if n > 1 else 0
        dy = (H - lh * s) / (n - 1) if n > 1 else 0
        start = card.get_center() + np.array([-(W - lw * s) / 2, (H - lh * s) / 2, 0])
        for i, letter in enumerate(word):
            letter.scale(s).move_to(start + np.array([i * dx, -i * dy, 0]))

    def _pieces(self, item, color, third=False):
        """(mobject, fixed_height) for each piece of a label item, rim first."""
        kind = item[0]
        if kind == "$":
            scale = item[2].get("scale", 1.0) if len(item) > 2 else 1.0
            return [(self._text("$", VALUE_FONT_SIZE * DOLLAR_SCALE * scale, color), False)]
        if kind == "h":
            opts = item[2] if len(item) > 2 else {}
            word = self._text(item[1], LABEL_FONT_SIZE * opts.get("size", 1.0), color,
                              weight=opts.get("weight", BOLD))
            return [(word.stretch(opts.get("tall", 1.0), 1), False)]
        if kind == "badge":
            disc = Circle(radius=BADGE_RADIUS, stroke_width=0, fill_color=MYSTERY_BADGE,
                          fill_opacity=1)
            mark = self._text(item[1], LABEL_FONT_SIZE, color)
            mark.scale_to_fit_height(BADGE_RADIUS * 1.5).move_to(disc)
            return [(VGroup(disc, mark), False)]
        if kind == "card":
            # As tall as the "$" and the digit it covers on a value's label, so the
            # digits below it line up with the other values' last two.
            height = (self._text("$", VALUE_FONT_SIZE * DOLLAR_SCALE, color).height
                      + ITEM_GAP + self._text("5", VALUE_FONT_SIZE, color).height
                      + CHAR_GAP - ITEM_GAP)
            word = VGroup(*[self._text(ch, LABEL_FONT_SIZE, WILD_CARD_TEXT,
                                       weight=WILD_WEIGHT)
                            for ch in item[1]]).arrange(RIGHT, buff=0)
            card = RoundedRectangle(width=word.width, height=height,
                                    corner_radius=0.06, stroke_color=WILD_CARD_BORDER[0],
                                    stroke_width=WILD_CARD_BORDER[1],
                                    fill_color=WILD_CARD_FILL, fill_opacity=1)
            return [(VGroup(card, word.move_to(card)), True)]
        # "v"/"n": stacked characters, a space leaving a short gap
        size = VALUE_FONT_SIZE if kind == "n" else LABEL_FONT_SIZE
        stretch = 1.0 if third or len(item) < 3 else item[2].get("stretch", 1.0)
        return [(Rectangle(width=0.01, height=0.12, stroke_width=0, fill_opacity=0)
                 if ch == " " else self._text(ch, size, color).stretch(stretch, 0), False)
                for ch in item[1]]

    @staticmethod
    def _text(s, font_size, color, weight=BOLD):
        return crisp_text(s, font_size=font_size, color=color, weight=weight)

    # ── spinning ────────────────────────────────────────────────────────────────
    # The pointer is at the top. A POSITION is a space index plus an offset within it:
    # `land` runs from -0.5 (the space's counter-clockwise edge) to +0.5 (its clockwise
    # edge), 0 its centre. A third of a split space is at land -1/3, 0, +1/3.

    def show_at_top(self, space, land=0.0):
        """Turn the wheel, instantly, so `space` (at `land`) is under the pointer."""
        target = (space + land) * self.step
        self.rotate(target - self.turned, about_point=self.ring.get_center())
        self.turned = target
        return self

    def spin(self, end, run_time, *, start=None, land=0.0, turns=None, ramp=SPIN_RAMP,
             ease=SPIN_EASE, full=None, peak=SPIN_PEAK_RPS,
             rise=None, rise_share=0.3, riders=(), rate_func=linear):
        """A clockwise spin from where the wheel is (or from `start`, set instantly) to
        `end` (at `land`) under the pointer, over `run_time` seconds.

        The wheel makes `turns` whole extra revolutions on the way; by default as many
        as give a peak speed near SPIN_PEAK_RPS. Its speed follows spin_rate(ramp, ease)
        (a smaller ease spends less time creeping at the end):
        ramp=0 starts at top speed.
        `peak`: the top speed the default turns aim for, in revolutions a second.
        `full`: the animation is only the LAST `run_time` seconds of a spin lasting `full`
        (e.g. REGULAR_SPIN), so a wheel coming on screen already spinning slows exactly
        as any spin does. The part before is turned through at once, when this is called
        (so call it while the wheel is out of sight).
        `rise`: a shift the wheel makes while it spins, over the first `rise_share` of the
        time (smoothly), carrying `riders` (its pointers) along unturned.
        `rate_func` maps the play's time onto the spin's (with `rise`): e.g.
        squish_rate_func(linear, 0, f) runs the whole spin in the first f of a longer play.
        Returns the animation; the wheel's recorded orientation assumes it is played.
        """
        if start is not None:
            self.show_at_top(start)
        target = (end + land) * self.step
        part = (self.turned - target) % TAU            # the last, partial turn
        length = run_time if full is None else full
        if turns is None:
            revs = peak * length * spin_area(ramp, ease)
            turns = max(1, round(revs - part / TAU))
        angle = part + TAU * turns
        rate = spin_rate(ramp, ease)
        if full is not None:
            s0 = 1 - run_time / full                    # where the shown part starts
            before = rate(s0)
            self.rotate(-angle * before, about_point=self.ring.get_center())
            angle *= 1 - before
            whole = rate
            rate = lambda u: (whole(s0 + u * (1 - s0)) - before) / (1 - before)
        self.turned = target
        if rise is None:
            # a spin in place is a rising spin with no rise: incremental, and it keeps
            # `rate_func` (manim's Rotating took only the spin's own rate, so a spin
            # squished into the start of a longer play ran over all of it)
            rise, rise_share = ORIGIN, 0
        return _RisingSpin(self, -angle, rate, np.array(rise), rise_share, riders, run_time,
                           rate_func)

    @staticmethod
    def _dir(a):
        return np.array([np.cos(a), np.sin(a), 0.0])

    def top_for(self, space, seat):
        """The space to put at the top (under the yellow pointer, where spin() lands) for
        `space` to stop under `seat`'s pointer ("yellow", "blue" or "red")."""
        angle = dict(zip(("yellow", "blue", "red"), (a for a, _ in POINTERS)))[seat]
        return (space - round((PI / 2 - angle) / self.step)) % len(self.layout)

    def space_angle(self, i):
        return PI / 2 - i * self.step

    def _edge_angle(self, i):
        """Leading (counter-clockwise) edge of space i."""
        return self.space_angle(i) + self.step / 2


# ── the bonus wheel (the user's description, 2026-11-05) ─────────────────────────────
# 24 light-blue spaces split by black lines; a black ring with two silver pegs a space;
# a silver centre. Each space carries one item, yellow outlined in black, with a silver
# line under it for its envelope. Clockwise from space 0 at the top:
BONUS_ITEMS = [*"AMERICA'S", "*", *"GAME", "**", *"SPIN", "&", *"WIN", "***"]
assert len(BONUS_ITEMS) == 24
BONUS_FILL = LIGHT_BLUE
BONUS_TEXT = LIGHT_YELLOW
BONUS_OUTLINE = (BLACK, 5)          # the items' outline (colour, width), as Express's
BONUS_LINE = (BLACK, 4)             # between two spaces (colour, width)
BONUS_RING = BLACK
BONUS_PEG = RING_SILVER
BONUS_PEG_COUNT = 48                # two a space, one on every boundary
BONUS_HUB = RING_SILVER
BONUS_HUB_FRACTION = 0.3
BONUS_FONT_SIZE = 48
BONUS_ITEM_FILL = 0.75              # widest an item may be, as a share of the space's width
BONUS_STARS_FILL = 0.95             # ...a pair or triangle of stars: more, as they have to share it
BONUS_STAR = 0.3                    # a star's outer radius (a group shrinks to fit its space)
BONUS_STAR_GAP = 0.08               # between two stars of a space
ENVELOPE = (RING_SILVER, 6)         # the envelope's line (colour, width)
ENVELOPE_GAP = 0.15                 # item to envelope line
ENVELOPE_LENGTH = 0.9


class BonusWheel(Wheel):
    """The bonus wheel, spinning as a Wheel does (spin, show_at_top, top_for, pose).
    Role handles as Wheel's: `.ring`, `.pegs`, `.hub`, `.fills`, `.labels` (each space's
    item and envelope line), plus `.lines` (the black lines between spaces)."""

    def __init__(self, radius=WHEEL_RADIUS, **kwargs):
        VGroup.__init__(self, **kwargs)
        self.layout = list(BONUS_ITEMS)
        self.turned = 0.0
        self.radius = radius
        self.hub_radius = radius * BONUS_HUB_FRACTION
        n = len(self.layout)
        self.step = TAU / n
        self._space_fills = [[] for _ in self.layout]
        self.fills = VGroup()
        for i in range(n):
            self._fill((BONUS_FILL, BONUS_TEXT), self._edge_angle(i), self.step, i)
        self.lines = VGroup(*[
            Line(self.hub_radius * self._dir(self._edge_angle(i)),
                 radius * self._dir(self._edge_angle(i)),
                 stroke_color=BONUS_LINE[0], stroke_width=BONUS_LINE[1])
            for i in range(n)])
        self.hub = Circle(radius=self.hub_radius, stroke_width=0, fill_color=BONUS_HUB,
                          fill_opacity=1)
        # every envelope line the same distance from the centre (the user, 2026-11-11):
        # each starts just below the lowest item and runs the same length
        pieces = [self._bonus_piece(item) for item in self.layout]
        y = min(p.get_bottom()[1] for p in pieces) - ENVELOPE_GAP
        end = max(y - ENVELOPE_LENGTH, self.hub_radius + 0.1)
        self.labels = VGroup(*[
            VGroup(piece, Line(UP * y, UP * end, stroke_color=ENVELOPE[0],
                               stroke_width=ENVELOPE[1]))
            .rotate(self.space_angle(i) - PI / 2, about_point=ORIGIN)
            for i, piece in enumerate(pieces)])
        self.ring = Annulus(inner_radius=radius, outer_radius=radius + RING_WIDTH,
                            fill_color=BONUS_RING, fill_opacity=1, stroke_width=0)
        peg_r = radius + RING_WIDTH / 2
        self.pegs = VGroup(*[
            Dot(peg_r * self._dir(self._edge_angle(0) - k * TAU / BONUS_PEG_COUNT),
                radius=PEG_RADIUS, color=BONUS_PEG)
            for k in range(BONUS_PEG_COUNT)])
        self.borders = VGroup()
        self.add(self.ring, self.pegs, self.fills, self.lines, self.hub, self.labels)

    def _bonus_piece(self, item):
        """`item` (a character, or "*"s for that many stars), built upright with the rim
        at the top (turned into place with its envelope line in __init__). The item is as
        large as BONUS_FONT_SIZE allows within BONUS_ITEM_FILL of the space's width where
        it sits; two stars sit side by side, three in a triangle, one on top."""
        if item.startswith("*"):
            stars = [Star(5, outer_radius=BONUS_STAR, color=BONUS_TEXT, fill_opacity=1,
                          stroke_width=0) for _ in item]
            d = 2 * BONUS_STAR + BONUS_STAR_GAP
            if len(stars) == 2:
                VGroup(*stars).arrange(RIGHT, buff=BONUS_STAR_GAP)
            elif len(stars) == 3:
                stars[0].move_to(UP * d * np.sqrt(3) / 4)
                stars[1].move_to(DOWN * d * np.sqrt(3) / 4 + LEFT * d / 2)
                stars[2].move_to(DOWN * d * np.sqrt(3) / 4 + RIGHT * d / 2)
            piece = VGroup(*stars)
        else:
            piece = self._text(item, BONUS_FONT_SIZE, BONUS_TEXT)
        top = self.radius - LABEL_RIM_GAP
        fill = BONUS_STARS_FILL if len(item) > 1 else BONUS_ITEM_FILL
        for _ in range(4):          # the largest scale <= 1 that fits where it sits
            r = top - piece.height
            room = fill * 2 * r * np.tan(self.step / 2)
            if piece.width <= room:
                break
            piece.scale(room / piece.width)
        piece.move_to(UP * (top - piece.height / 2))
        piece.set_stroke(BONUS_OUTLINE[0], width=BONUS_OUTLINE[1], background=True)
        for m in piece.family_members_with_points():
            m.joint_type = LineJointType.ROUND
        return piece


class _RisingSpin(Animation):
    """A spin that also moves the wheel (Wheel.spin with `rise`): each frame turns the
    wheel by the spin's progress since the last about its centre, then shifts it and its
    riders by the rise's. Incremental, so the riders' own updaters (the flappers) keep
    their state."""

    def __init__(self, wheel, angle, rate, rise, share, riders, run_time, rate_func=linear):
        self.angle, self.spin_rate, self.rise, self.share = angle, rate, rise, share
        self.riders = list(riders)
        self._done = (0.0, 0.0)
        super().__init__(wheel, run_time=run_time, rate_func=rate_func)

    def interpolate_mobject(self, alpha):
        alpha = self.rate_func(alpha)
        turn = self.spin_rate(alpha)
        moved = smooth(min(1.0, alpha / self.share)) if self.share > 0 else 1.0
        d_turn, d_move = turn - self._done[0], moved - self._done[1]
        self._done = (turn, moved)
        self.mobject.rotate(self.angle * d_turn, about_point=self.mobject.ring.get_center())
        for m in [self.mobject, *self.riders]:
            m.shift(self.rise * d_move)



class _Relabel(Animation):
    """Wheel.relabel_anim: space i's label morphing into its relabel, drawn each frame in
    the wheel's current pose (the shapes are built in the wheel's own frame, upright at
    the top, then turned to the space and placed where the wheel is)."""

    def __init__(self, wheel, i, digits, length, **kwargs):
        self.wheel, self.i = wheel, i
        start, end = wheel._local_labels(i, digits, length)
        start.align_data(end)
        self.start_shape, self.end_shape = start, end
        self.to_space = wheel.space_angle(i) - PI / 2
        super().__init__(wheel, **kwargs)

    def begin(self):
        pass                        # nothing to copy: each frame is drawn from the shapes

    def finish(self):
        self.interpolate(1)

    def clean_up_from_scene(self, scene):
        pass

    def interpolate(self, alpha):
        a = self.rate_func(alpha)
        m = self.start_shape.copy()
        # piece by piece: Mobject.interpolate moves only its own points, not its children's
        for piece, s0, s1 in zip(m.get_family(), self.start_shape.get_family(),
                                 self.end_shape.get_family()):
            piece.interpolate(s0, s1, a)
        c, k, turn = self.wheel.pose()
        m.rotate(self.to_space + turn, about_point=ORIGIN)
        m.scale(k, about_point=ORIGIN, scale_stroke=True).shift(c)
        self.wheel.labels[self.i].become(m)
