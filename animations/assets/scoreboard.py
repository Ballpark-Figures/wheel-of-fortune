"""The scoreboard view: the puzzle board with the three contestants' score boxes over it
and the category under it (`ScoreboardView`), and its layout with the wheel under it
(the WHEEL VIEW constants and helpers below).

A score box is a rounded rectangle in its seat's colour (the pointers' LIGHT_RED,
LIGHT_YELLOW, LIGHT_BLUE), its seat's name across the top as if it were the player's
(RED, YELLOW, BLUE: the user's call, 2026-11-04), and its money below, a CrispCounter
centred in the box. A box starts empty: the money appears with its first count.
"""
from manim import *
from bpkfigures.style import LIGHT_RED, LIGHT_YELLOW, LIGHT_BLUE, CrispCounter, crisp_text
from assets.board import Board

SEATS = ("red", "yellow", "blue")           # left to right, as on the show
SEAT_COLORS = {"red": LIGHT_RED, "yellow": LIGHT_YELLOW, "blue": LIGHT_BLUE}

BOX_W = 3.4
BOX_H = 1.2
BOX_CORNER = 0.18
BOX_STROKE = (BLACK, 4)     # (colour, width)
BOX_SPACING = 4.5           # centre to centre
NAME_FONT_SIZE = 26
NAME_Y = 0.3                # the name's centre, from the box's
MONEY_FONT_SIZE = 46
MONEY_Y = -0.17             # the money's centre, from the box's

BOARD_SCALE = 0.9
BOARD_Y = 0.05
BOXES_Y = 3.6
CATEGORY_Y = -3.35
CATEGORY_FONT_SIZE = 44


def money(v):
    """A score as the boxes show it, `$5,100`. Module level, so a counter holding it
    pickles."""
    return f"${int(round(v)):,}"


class ScoreBox(VGroup):
    """Role handles: `.rect`, `.name`, `.counter` (its `.mob` joins the box at the first
    count or `set_value`)."""

    def __init__(self, seat, scale=1.0, **kwargs):
        super().__init__(**kwargs)
        self.seat = seat
        self.rect = RoundedRectangle(width=BOX_W * scale, height=BOX_H * scale,
                                     corner_radius=BOX_CORNER * scale,
                                     stroke_color=BOX_STROKE[0], stroke_width=BOX_STROKE[1],
                                     fill_color=SEAT_COLORS[seat], fill_opacity=1)
        self.name = crisp_text(seat.upper(), font_size=NAME_FONT_SIZE * scale, color=BLACK,
                               weight=BOLD).move_to(UP * NAME_Y * scale)
        self.add(self.rect, self.name)
        self.counter = CrispCounter("", ValueTracker(0), left=0, y=MONEY_Y * scale,
                                    font_size=MONEY_FONT_SIZE * scale, color=BLACK,
                                    weight=BOLD, fmt=money, align=ORIGIN)
        self.shown = False

    def _sync(self):
        """Put the readout where the box is now, at the box's present size."""
        k = self.rect.width / BOX_W
        c = self.rect.get_center()
        self.counter.place(left=c[0], y=c[1] + MONEY_Y * k, font_size=MONEY_FONT_SIZE * k)
        if not self.shown:
            self.add(self.counter.mob)
            self.shown = True

    def set_value(self, value):
        """Show `value` at once."""
        self.counter.tracker.set_value(value)
        self._sync()
        return self

    def count_anim(self, value, *, flash="auto"):
        """The readout counting to `value`, to play alongside anything else; call
        end_count() after the play."""
        self._sync()
        return self.counter.count_anim(value, flash=flash)

    def end_count(self):
        self.counter.end_count()


class ScoreBoxes(VGroup):
    """The three boxes in a row, red, yellow, blue. `.red`, `.yellow`, `.blue`."""

    def __init__(self, scale=1.0, spacing=BOX_SPACING, **kwargs):
        super().__init__(*[ScoreBox(s, scale) for s in SEATS], **kwargs)
        self.arrange(RIGHT, buff=spacing - BOX_W * scale)
        self.red, self.yellow, self.blue = self

    def box(self, seat):
        return getattr(self, seat)


class ScoreboardView(VGroup):
    """The board, the score boxes over it and the category under it, filling the frame.
    Role handles: `.boxes`, `.board`, `.category`."""

    def __init__(self, phrase, category, **kwargs):
        super().__init__(**kwargs)
        self.board = Board()
        self.board.show_puzzle(phrase)              # before scaling: its letters scale too
        self.board.scale(BOARD_SCALE).move_to(UP * BOARD_Y)
        self.boxes = ScoreBoxes().move_to(UP * BOXES_Y)
        self.category = crisp_text(category, font_size=CATEGORY_FONT_SIZE, color=WHITE,
                                   weight=BOLD).move_to(UP * CATEGORY_Y)
        self.add(self.board, self.boxes, self.category)


# ── the wheel view: the scoreboard view on top, the wheel's top half below ──────────
VIEW_SCALE = 0.62           # the scoreboard view, shrunk to fit over the wheel
VIEW_Y = 1.95               # its centre
WHEEL_SCALE = 0.8
WHEEL_CENTER_Y = -4.5       # on the frame's bottom edge: only the top half shows
WHEEL_START_Y = -8.3        # below the frame, pointers and all, before it rises


def to_wheel_view(view):
    """The scoreboard view's move up into the wheel view (an animation)."""
    return view.animate.scale(VIEW_SCALE).move_to(UP * VIEW_Y)


def place_wheel(wheel, pointers):
    """Scale the wheel and its pointers for the wheel view and put them below the frame,
    ready to rise; returns the rise (a vector) for Wheel.spin."""
    group = VGroup(wheel, pointers)
    group.scale(WHEEL_SCALE, about_point=wheel.ring.get_center())
    group.shift(UP * WHEEL_START_Y - wheel.ring.get_center())
    return UP * (WHEEL_CENTER_Y - WHEEL_START_Y)


def fade_to(mob, opacity, **kwargs):
    """`mob`'s opacity running from 1 to `opacity`, touching nothing else -- so it can
    play on a part of something that moves or carries updaters (a FadeOut would hold
    its position)."""
    return UpdateFromAlphaFunc(
        mob, lambda m, a: m.set_opacity(interpolate(1, opacity, a)), **kwargs)
