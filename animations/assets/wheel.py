"""The wheel: its space-by-space layout and a colourless outline builder.

LAYOUT is the S44 Round 1 wheel, transcribed by the user from the WoF History Wiki
(math/RULES.md, "The Round 1 wheel, S44"), with the user's correction of 2026-10-25: the
Wild Card is on the $500 next to the $2,500. 24 spaces, clockwise.
The MDW/BANKRUPT space is ONE space split into three thirds: BANKRUPT, the Million
Dollar Wedge, BANKRUPT.
"""
from manim import *
from bpkfigures.style import (crisp_text, LIGHT_YELLOW, LIGHT_PURPLE, LIGHT_ORANGE,
                              LIGHT_RED, LIGHT_BLUE, LIGHT_GREEN, ACCENT_PURPLE)
from config import WHEEL_SILVER, PEG_GRAY, HUB_TEAL, MDW_GREEN, WHEEL_PINK

LAYOUT = [
    "BANKRUPT", "$2,500", "WILD CARD", "$900", "$700", "$500", "$650", "$500",
    "$700", "MDW/BANKRUPT", "$600", "$550", "$500", "$600", "BANKRUPT", "$650",
    "$850", "$700", "LOSE A TURN", "$800", "$500", "$650", "$500", "$900",
]
SPLIT_SPACES = {"MDW/BANKRUPT": ["BANKRUPT", "MDW", "BANKRUPT"]}

# (fill, text colour) for the spaces that have one; any other space is unfilled, with
# the wheel's line colour for its text.
SPACE_COLORS = {
    "BANKRUPT": (BLACK, WHITE),
    "MDW": (MDW_GREEN, BLACK),
    "LOSE A TURN": (WHITE, BLACK),
}
WILD_CARD_FILL = ACCENT_PURPLE  # the card itself, on the Wild Card space
WILD_CARD_TEXT = interpolate_color(LIGHT_GREEN, WHITE, 0.4)  # lightened
# (fill, text colour) by POSITION in LAYOUT, for colours that belong to one space
# rather than to every space of that name. Wins over SPACE_COLORS.
POSITION_COLORS = {
    1: (LIGHT_BLUE, BLACK),         # $2,500
    2: (LIGHT_GREEN, BLACK),        # WILD CARD (on a $500)
    3: (LIGHT_YELLOW, BLACK),       # $900
    4: (LIGHT_RED, BLACK),          # $700
    5: (LIGHT_BLUE, BLACK),         # $500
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

# How each space's label is written, rim first, as on the real wheel. Items:
#   ("v", s)    characters stacked along the radius
# Any item may take a third element, a dict of options:
#   stretch     widen each character by this factor, in a full space only (not a third)
#   match_prev  the item's characters take the size the item before it was given
#   ("n", s)    digits stacked along the radius, at the values' larger size
#   ("h", s)    a word written across the wedge
#   ("$",)      the small dollar sign over a value
#   ("card", s) a small card with a word across it
# The Wild Card sits on a $500 space; the card covers the 5, so "00" shows below it.
BANKRUPT_STRETCH = 2.0      # a full BANKRUPT space's letters, widened by this much
TURN_STRETCH = 1.6          # LOSE A TURN's TURN, likewise
MIN_STEM = 1.0              # thinnest a narrowed widened letter's strokes may get, as a
                            # multiple of plain Inter Bold's (widened letters are 1.6)
LABELS = {
    "BANKRUPT": [("v", "BANKRUPT", {"stretch": BANKRUPT_STRETCH})],
    "LOSE A TURN": [("h", "LOSE"), ("v", "A", {"match_prev": True}),
                    ("v", "TURN", {"stretch": TURN_STRETCH})],
    "WILD CARD": [("card", "WILD"), ("n", "00")],
    "MDW": [("h", "ONE"), ("v", "MILLION")],
}

WHEEL_RADIUS = 3.8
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
# Glitter: specks scattered over the sparkly spaces (Wheel(sparkle=True)). Each speck is a
# tint of the surface's own colour: mostly lighter, some darker, a few near-white. The
# random seed is fixed, so every render scatters them identically.
SPARKLY_SPACES = {"$2,500", "MDW"}  # whole spaces; the Wild Card sparkles on its card
GLITTER_DENSITY = 130       # specks per square unit
GLITTER_RADII = (0.008, 0.024)
GLITTER_OPACITY = (0.45, 1.0)
GLITTER_SEED = 7
# Sheen (Wheel(sheen=True)): the sparkly surfaces shade from their colour to a lighter one,
# lit from the same side everywhere, so they read as metallic.
SHEEN_FACTOR = 0.6
SHEEN_DIRECTION = UL
WILD_GAP = 0.02             # least clearance between neighbouring letters of WILD
CARD_INSET = 0.1            # the WILD card's margin around its word, each dimension


class Wheel(VGroup):
    """The wheel: coloured spaces with no border lines, a teal hub, a silver pegged ring.

    Space 0 is centred at the top and the order runs CLOCKWISE. Each label is written
    from the rim toward the hub, upright relative to its space (so the bottom spaces
    read upside down), and shrunk only as far as it needs to fit its wedge.
    A silver ring sits outside the rim, carrying PEG_COUNT pegs evenly spaced, one on
    every space boundary.
    The hub is teal; spaces in POSITION_COLORS or SPACE_COLORS are filled, with their
    own text colour.
    With sparkle=True, SPARKLY_SPACES and the Wild Card's card are covered in glitter;
    with sheen=True, they shade to a lighter tint, like metal.
    Role handles: `.ring`, `.pegs`, `.hub`, `.fills`, `.glitter`, `.labels` (one per space, a split space's labels grouped in order), and
    `.space_angle(i)` (the angle of space i's centre, radians, manim convention).
    """

    def __init__(self, radius=WHEEL_RADIUS, color=WHITE, layout=LAYOUT, sparkle=False,
                 sheen=False, **kwargs):
        super().__init__(**kwargs)
        self.sparkle = sparkle
        self.sheen = sheen
        self.layout = list(layout)
        self.radius = radius
        self.hub_radius = radius * HUB_FRACTION
        n = len(self.layout)
        self.step = TAU / n

        self.hub = Circle(radius=self.hub_radius, stroke_width=0,
                          fill_color=HUB_TEAL, fill_opacity=1)
        self.fills = VGroup()
        self.glitter = VGroup()
        self.labels = VGroup()
        for i, name in enumerate(self.layout):
            parts = SPLIT_SPACES.get(name)
            if not parts:
                colors = POSITION_COLORS.get(i) or SPACE_COLORS.get(name)
                self._fill(colors, self._edge_angle(i), self.step)
                if sheen and name in SPARKLY_SPACES:
                    self.fills[-1].set_sheen(SHEEN_FACTOR, SHEEN_DIRECTION)
                if sparkle and name in SPARKLY_SPACES:
                    self._glitter_sector(colors[0], self._edge_angle(i), self.step,
                                         seed=GLITTER_SEED + 10 * i)
                self.labels.add(self._label(name, self.space_angle(i), self.step,
                                            colors[1] if colors else color))
                continue
            k = len(parts)
            for j, part in enumerate(parts):
                self._fill(SPACE_COLORS.get(part),
                           self._edge_angle(i) - self.step * j / k, self.step / k)
                if sheen and part in SPARKLY_SPACES:
                    self.fills[-1].set_sheen(SHEEN_FACTOR, SHEEN_DIRECTION)
                if sparkle and part in SPARKLY_SPACES:
                    self._glitter_sector(SPACE_COLORS[part][0],
                                         self._edge_angle(i) - self.step * j / k,
                                         self.step / k, seed=GLITTER_SEED + 10 * i + j)
            self.labels.add(VGroup(*[
                self._label(part, self._edge_angle(i) - self.step * (j + 0.5) / k,
                            self.step / k,
                            SPACE_COLORS[part][1] if part in SPACE_COLORS else color,
                            fill=THIRD_WIDTH_FILL, third=True)
                for j, part in enumerate(parts)
            ]))
        self.ring = Annulus(inner_radius=radius, outer_radius=radius + RING_WIDTH,
                            fill_color=WHEEL_SILVER, fill_opacity=1, stroke_width=0)
        peg_r = radius + RING_WIDTH / 2
        self.pegs = VGroup(*[
            Dot(peg_r * self._dir(self._edge_angle(0) - k * TAU / PEG_COUNT),
                radius=PEG_RADIUS, color=PEG_GRAY)
            for k in range(PEG_COUNT)
        ])
        self.add(self.ring, self.pegs, self.fills, self.glitter, self.hub, self.labels)

    @staticmethod
    def _specks(base, points, rng):
        """Glitter specks at `points`, tinted from `base`."""
        base = ManimColor(base)
        specks = VGroup()
        for p in points:
            u = rng.random()
            if u < 0.6:
                c = interpolate_color(base, WHITE, rng.uniform(0.2, 0.6))
            elif u < 0.85:
                c = interpolate_color(base, BLACK, rng.uniform(0.1, 0.35))
            else:
                c = interpolate_color(base, WHITE, 0.85)
            specks.add(Dot(p, radius=rng.uniform(*GLITTER_RADII), color=c,
                           fill_opacity=rng.uniform(*GLITTER_OPACITY)))
        return specks

    def _glitter_sector(self, base, edge_angle, width, seed):
        """Glitter over the sector from `edge_angle` clockwise, specks wholly inside."""
        rng = np.random.default_rng(seed)
        m = GLITTER_RADII[1]
        r0, r1 = self.hub_radius + m, self.radius - m
        count = int(GLITTER_DENSITY * width / 2 * (r1 ** 2 - r0 ** 2))
        points = []
        for _ in range(count):
            r = np.sqrt(rng.uniform(r0 ** 2, r1 ** 2))
            pad = m / r
            a = rng.uniform(edge_angle - width + pad, edge_angle - pad)
            points.append(r * self._dir(a))
        self.glitter.add(self._specks(base, points, rng))

    def _fill(self, colors, edge_angle, width):
        """A sector filled with `colors`' fill, if any, from `edge_angle` clockwise."""
        if not colors:
            return
        self.fills.add(AnnularSector(
            inner_radius=self.hub_radius, outer_radius=self.radius,
            start_angle=edge_angle - width, angle=width,
            fill_color=colors[0], fill_opacity=1, stroke_width=0))

    def _label(self, name, angle, width_angle, color, fill=WIDTH_FILL, third=False):
        """`name`'s label, built upright with the rim at the top, then turned into place.

        Pieces (a $, a word, a card, one stacked character) are laid from the rim inward,
        each at full size unless the wedge is too narrow where it sits, in which case it
        takes the largest size that leaves `fill` of the wedge's width. So characters in
        a narrow wedge taper toward the hub, except in a widened item, whose characters
        keep their height and narrow instead. If the label then runs into the hub, the whole of it shrinks
        about its top.
        """
        items = LABELS.get(name)
        if items is None:
            items = [("$",), ("n", name[1:].replace(",", ""))] if name.startswith("$") \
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
            pieces = self._pieces(item, color, third)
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
                    y -= CHAR_GAP if n_piece else ITEM_GAP
                if narrow_only:
                    room = allowed(y - piece.height)
                    if first is None:
                        first, g = room, min(1.0, room / widest)
                    f = g * room / first
                    if f < 1:
                        piece.stretch(f, 0)
                        thin = stem * (MIN_STEM - opts["stretch"] * f)
                        if thin > 0:
                            # a stroke of width k adds k/100 of a unit across a stroke
                            piece.set_stroke(color, width=thin * 100)
                elif fixed_height:
                    # the card: its height is fixed, only its width gives
                    card, word = piece
                    w = allowed(y - card.height) * CARD_WIDTH_FILL / fill
                    card.stretch_to_fit_width(w)
                    self._diagonal_word(word, card, w)
                    if self.sheen:
                        card.set_sheen(SHEEN_FACTOR, SHEEN_DIRECTION)
                    if self.sparkle:
                        piece.submobjects.insert(1, self._card_glitter(card))
                else:
                    k = fit(piece, y)
                    prev_scale = min(k, match) if match is not None else k
                    piece.scale(prev_scale)
                piece.move_to(UP * (y - piece.height / 2))
                y -= piece.height
                group.add(piece)
            col.add(group)

        bottom = self.hub_radius + LABEL_HUB_GAP
        if y < bottom:
            col.scale((top - bottom) / (top - y), about_point=UP * top,
                      scale_stroke=True)

        col.rotate(angle - PI / 2, about_point=ORIGIN)
        return col

    def _card_glitter(self, card):
        """Glitter over the Wild Card, specks wholly inside it."""
        rng = np.random.default_rng(GLITTER_SEED + 1000)
        m = GLITTER_RADII[1]
        w, h = card.width - 2 * m, card.height - 2 * m
        count = int(GLITTER_DENSITY * card.width * card.height)
        c = card.get_center()
        points = [c + np.array([rng.uniform(-w / 2, w / 2), rng.uniform(-h / 2, h / 2), 0])
                  for _ in range(count)]
        return self._specks(WILD_CARD_FILL, points, rng)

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
            return [(self._text("$", VALUE_FONT_SIZE * DOLLAR_SCALE, color), False)]
        if kind == "h":
            return [(self._text(item[1], LABEL_FONT_SIZE, color), False)]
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
                                    corner_radius=0.06, stroke_width=0,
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

    @staticmethod
    def _dir(a):
        return np.array([np.cos(a), np.sin(a), 0.0])

    def space_angle(self, i):
        return PI / 2 - i * self.step

    def _edge_angle(self, i):
        """Leading (counter-clockwise) edge of space i."""
        return self.space_angle(i) + self.step / 2
