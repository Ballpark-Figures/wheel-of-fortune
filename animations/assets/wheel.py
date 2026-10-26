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

WHEEL_RADIUS = 3.8
WHEEL_STROKE = 4
THIRD_STROKE = 2
LABEL_FONT_SIZE = 22
LABEL_PITCH = 0.27          # distance between stacked characters, along the radius
LABEL_RIM_GAP = 0.3         # rim to the first character's centre
THIRD_SCALE = 0.62          # a third's label, relative to a full space's


class Wheel(VGroup):
    """Colourless wheel: rim, one boundary line per space, thinner lines for thirds.

    Space 0 is centred at the top and the order runs CLOCKWISE. Labels are written as
    on the real wheel: characters stacked from the rim toward the hub, each upright
    relative to its space (so the bottom spaces read upside down), commas dropped.
    Role handles: `.rim`, `.dividers` (one per space boundary), `.third_lines`,
    `.labels` (one per space, a split space's labels grouped in order), and
    `.space_angle(i)` (the angle of space i's centre, radians, manim convention).
    """

    def __init__(self, radius=WHEEL_RADIUS, color=WHITE, layout=LAYOUT, **kwargs):
        super().__init__(**kwargs)
        self.layout = list(layout)
        self.radius = radius
        n = len(self.layout)
        self.step = TAU / n

        self.rim = Circle(radius=radius, color=color, stroke_width=WHEEL_STROKE)
        self.dividers = VGroup(*[
            Line(ORIGIN, radius * self._dir(self._edge_angle(i)),
                 color=color, stroke_width=WHEEL_STROKE)
            for i in range(n)
        ])
        self.third_lines = VGroup()
        for i, name in enumerate(self.layout):
            parts = SPLIT_SPACES.get(name)
            if not parts:
                continue
            k = len(parts)
            for j in range(1, k):
                a = self._edge_angle(i) - self.step * j / k
                self.third_lines.add(Line(ORIGIN, radius * self._dir(a),
                                          color=color, stroke_width=THIRD_STROKE))
        self.labels = VGroup()
        for i, name in enumerate(self.layout):
            parts = SPLIT_SPACES.get(name)
            if not parts:
                self.labels.add(self._label(name, self.space_angle(i), 1.0, color))
                continue
            k = len(parts)
            self.labels.add(VGroup(*[
                self._label(part, self._edge_angle(i) - self.step * (j + 0.5) / k,
                            THIRD_SCALE, color)
                for j, part in enumerate(parts)
            ]))
        self.add(self.dividers, self.third_lines, self.rim, self.labels)

    def _label(self, text, angle, scale, color):
        """`text` stacked from the rim inward along the ray at `angle`."""
        out = self._dir(angle)
        chars = VGroup()
        r = self.radius - LABEL_RIM_GAP * scale
        for ch in text.replace(",", ""):
            if ch != " ":
                c = crisp_text(ch, font_size=LABEL_FONT_SIZE * scale, color=color,
                               weight=BOLD)
                c.rotate(angle - PI / 2).move_to(r * out)
                chars.add(c)
                r -= LABEL_PITCH * scale
            else:
                r -= LABEL_PITCH * scale * 0.5
        return chars

    @staticmethod
    def _dir(a):
        return np.array([np.cos(a), np.sin(a), 0.0])

    def space_angle(self, i):
        return PI / 2 - i * self.step

    def _edge_angle(self, i):
        """Leading (counter-clockwise) edge of space i."""
        return self.space_angle(i) + self.step / 2
