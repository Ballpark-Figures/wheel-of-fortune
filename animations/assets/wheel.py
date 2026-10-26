"""The wheel: its space-by-space layout and a colourless outline builder.

LAYOUT is the S44 Round 1 wheel, transcribed by the user from the WoF History Wiki
(math/RULES.md, "The Round 1 wheel, S44"). 24 spaces, in order around the wheel.
The MDW/BANKRUPT space is ONE space split into three thirds: BANKRUPT, the Million
Dollar Wedge, BANKRUPT.
"""
from manim import *

LAYOUT = [
    "BANKRUPT", "$2,500", "$500", "$900", "$700", "WILD CARD", "$650", "$500",
    "$700", "MDW/BANKRUPT", "$600", "$550", "$500", "$600", "BANKRUPT", "$650",
    "$850", "$700", "LOSE A TURN", "$800", "$500", "$650", "$500", "$900",
]
SPLIT_SPACES = {"MDW/BANKRUPT": ["BANKRUPT", "MDW", "BANKRUPT"]}

WHEEL_RADIUS = 3.8
WHEEL_STROKE = 4
THIRD_STROKE = 2


class Wheel(VGroup):
    """Colourless wheel: rim, one boundary line per space, thinner lines for thirds.

    Space 0 is centred at the top and the order runs CLOCKWISE. Role handles:
    `.rim`, `.dividers` (one per space boundary), `.third_lines`, and `.space_angle(i)`
    (the angle of space i's centre, radians, manim convention).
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
        self.add(self.dividers, self.third_lines, self.rim)

    @staticmethod
    def _dir(a):
        return np.array([np.cos(a), np.sin(a), 0.0])

    def space_angle(self, i):
        return PI / 2 - i * self.step

    def _edge_angle(self, i):
        """Leading (counter-clockwise) edge of space i."""
        return self.space_angle(i) + self.step / 2
