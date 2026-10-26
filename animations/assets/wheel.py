"""The wheel: its space-by-space layout and a colourless outline builder.

LAYOUT is the S44 Round 1 wheel, transcribed by the user from the WoF History Wiki
(math/RULES.md, "The Round 1 wheel, S44"). 24 spaces, in order around the wheel.
The MDW/BANKRUPT space is ONE space split into three thirds: BANKRUPT, the Million
Dollar Wedge, BANKRUPT.
"""
from manim import *
from bpkfigures.style import crisp_text

LAYOUT = [
    "BANKRUPT", "$2,500", "$500", "$900", "$700", "WILD CARD", "$650", "$500",
    "$700", "MDW/BANKRUPT", "$600", "$550", "$500", "$600", "BANKRUPT", "$650",
    "$850", "$700", "LOSE A TURN", "$800", "$500", "$650", "$500", "$900",
]
SPLIT_SPACES = {"MDW/BANKRUPT": ["BANKRUPT", "MDW", "BANKRUPT"]}

# How each space's label is written, rim first, as on the real wheel. Items:
#   ("v", s)    characters stacked along the radius
#   ("h", s)    a word written across the wedge
#   ("$",)      the small dollar sign over a value
#   ("card", s) a small card with a word across it
# The Wild Card sits on a $500 space; the card covers the 5, so "00" shows below it.
LABELS = {
    "BANKRUPT": [("v", "BANKRUPT")],
    "LOSE A TURN": [("h", "LOSE"), ("v", "A"), ("v", "TURN")],
    "WILD CARD": [("card", "WILD"), ("v", "00")],
    "MDW": [("h", "ONE"), ("v", "MILLION")],
}

WHEEL_RADIUS = 3.8
HUB_FRACTION = 0.5          # the centre circle's radius, as a fraction of the wheel's
WHEEL_STROKE = 4
THIRD_STROKE = 2
CARD_STROKE = 2
LABEL_FONT_SIZE = 30
DOLLAR_SCALE = 0.6          # the $ over a value, relative to the digits
CHAR_GAP = 0.05             # gap between stacked characters
ITEM_GAP = 0.1              # gap between a label's items ($, words, card)
LABEL_RIM_GAP = 0.12        # rim to the label's first item
LABEL_HUB_GAP = 0.12        # label's last item to the hub
WIDTH_FILL = 0.8            # widest an item may be, as a fraction of the wedge's width


class Wheel(VGroup):
    """Colourless wheel: rim, hub, one boundary line per space, thinner lines for thirds.

    Space 0 is centred at the top and the order runs CLOCKWISE. Each label is written
    from the rim toward the hub, upright relative to its space (so the bottom spaces
    read upside down), and shrunk only as far as it needs to fit its wedge.
    Role handles: `.rim`, `.hub`, `.dividers` (one per space boundary), `.third_lines`,
    `.labels` (one per space, a split space's labels grouped in order), and
    `.space_angle(i)` (the angle of space i's centre, radians, manim convention).
    """

    def __init__(self, radius=WHEEL_RADIUS, color=WHITE, layout=LAYOUT, **kwargs):
        super().__init__(**kwargs)
        self.layout = list(layout)
        self.radius = radius
        self.hub_radius = radius * HUB_FRACTION
        n = len(self.layout)
        self.step = TAU / n

        self.rim = Circle(radius=radius, color=color, stroke_width=WHEEL_STROKE)
        self.hub = Circle(radius=self.hub_radius, color=color, stroke_width=WHEEL_STROKE)
        self.dividers = VGroup(*[
            self._spoke(self._edge_angle(i), color, WHEEL_STROKE) for i in range(n)
        ])
        self.third_lines = VGroup()
        self.labels = VGroup()
        for i, name in enumerate(self.layout):
            parts = SPLIT_SPACES.get(name)
            if not parts:
                self.labels.add(self._label(name, self.space_angle(i), self.step, color))
                continue
            k = len(parts)
            for j in range(1, k):
                self.third_lines.add(self._spoke(
                    self._edge_angle(i) - self.step * j / k, color, THIRD_STROKE))
            self.labels.add(VGroup(*[
                self._label(part, self._edge_angle(i) - self.step * (j + 0.5) / k,
                            self.step / k, color)
                for j, part in enumerate(parts)
            ]))
        self.add(self.dividers, self.third_lines, self.hub, self.rim, self.labels)

    def _spoke(self, angle, color, width):
        d = self._dir(angle)
        return Line(self.hub_radius * d, self.radius * d, color=color, stroke_width=width)

    def _label(self, name, angle, width_angle, color):
        """`name`'s label, built upright with the rim at the top, then turned into place."""
        items = LABELS.get(name)
        if items is None:
            items = [("$",), ("v", name[1:].replace(",", ""))] if name.startswith("$") \
                else [("v", name)]

        col = VGroup(*[self._item(item, color) for item in items])
        top = self.radius - LABEL_RIM_GAP
        span = top - (self.hub_radius + LABEL_HUB_GAP)

        def stack():
            col.arrange(DOWN, buff=ITEM_GAP)
            col.move_to(UP * top, aligned_edge=UP)

        # Each item shrinks on its own to fit the wedge's width at its lowest point,
        # then the whole label shrinks (about the top) if it runs into the hub. Every
        # shrink moves items outward, where the wedge is wider, so the widths still fit.
        stack()
        for m in col:
            allowed = WIDTH_FILL * 2 * m.get_bottom()[1] * np.tan(width_angle / 2)
            if m.width > allowed:
                m.scale(allowed / m.width)
            stack()
        if col.height > span:
            col.scale(span / col.height, about_point=UP * top)

        col.rotate(angle - PI / 2, about_point=ORIGIN)
        return col

    def _item(self, item, color):
        kind = item[0]
        if kind == "$":
            return self._text("$", LABEL_FONT_SIZE * DOLLAR_SCALE, color)
        if kind == "h":
            return self._text(item[1], LABEL_FONT_SIZE, color)
        if kind == "card":
            word = self._text(item[1], LABEL_FONT_SIZE, color)
            card = RoundedRectangle(width=word.width + 0.2, height=word.height + 0.3,
                                    corner_radius=0.06, color=color,
                                    stroke_width=CARD_STROKE).move_to(word)
            return VGroup(card, word)
        # "v": stacked characters, a space leaving a gap one character tall
        chars = VGroup()
        for ch in item[1]:
            if ch == " ":
                chars.add(Rectangle(width=0.01, height=0.12, stroke_width=0,
                                    fill_opacity=0))
            else:
                chars.add(self._text(ch, LABEL_FONT_SIZE, color))
        return chars.arrange(DOWN, buff=CHAR_GAP)

    @staticmethod
    def _text(s, font_size, color):
        return crisp_text(s, font_size=font_size, color=color, weight=BOLD)

    @staticmethod
    def _dir(a):
        return np.array([np.cos(a), np.sin(a), 0.0])

    def space_angle(self, i):
        return PI / 2 - i * self.step

    def _edge_angle(self, i):
        """Leading (counter-clockwise) edge of space i."""
        return self.space_angle(i) + self.step / 2
