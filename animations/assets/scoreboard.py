"""The scoreboard view: the puzzle board with the three contestants' score boxes over it
and the category under it (`ScoreboardView`), and its layout with the wheel under it
(the WHEEL VIEW constants and helpers below).

A score box is a rounded rectangle in its seat's colour (the pointers' LIGHT_RED,
LIGHT_YELLOW, LIGHT_BLUE) with a black border and its money in black at its centre, no
name (the first version's sizes, which the user preferred; the names were dropped
2026-11-04); the money is a CrispCounter centred in the box (the user's calls,
2026-11-04). A box starts at $0. The boxes sit
just above the board, clear of its frame.

The category is white in a navy pill with a gold border, under the board.

A CALLED LETTER is a speech bubble in hangman's look (`guess_bubble`: the shared
speech_bubble, hangman's font size and left tail), growing from its tail's tip at the
frame's left edge, under the red box; `bubble_out` fades it as the reveal starts.
SCORING: `money_flights` pops the wedge's value out of each letter as it shows and flies
it to the player's box, which counts up as each one lands.

A WRONG LETTER gets a box in the column right of the board, the first level with the
board's top (`miss_box`, a board tile's size with the letter, a MISS_BORDER border),
coming in from the right; the next goes below it. `ScoreboardView.add_miss` makes it part of the view for the rest of the round.

THE CURRENT WEDGE sits in the view's bottom-left corner (`wedge_spot`), upright, at the
size it has on the wheel in the wheel view: `take_wedge` copies the landed space off the
wheel and turns and moves it there, and `ScoreboardView.set_wedge` makes it part of the
view (replacing any earlier one), so it moves and scales with the view after that.

EVERY SCALE HERE SCALES STROKES TOO (scale_stroke=True), so a border keeps its
proportion to what it borders as the view shrinks or grows.
"""
from manim import *
from bpkfigures.style import (LIGHT_RED, LIGHT_YELLOW, LIGHT_BLUE, BG_COLOR, CrispCounter,
                              crisp_text, CRIMSON)
from bpkfigures.speech_bubble import speech_bubble
from config import BOARD_GOLD
from assets.board import Board, TILE_W, TILE_H, TILE_STROKE, LETTER_FONT_SIZE

SEATS = ("red", "yellow", "blue")           # left to right, as on the show
SEAT_COLORS = {"red": LIGHT_RED, "yellow": LIGHT_YELLOW, "blue": LIGHT_BLUE}

BOX_W = 3.4
BOX_H = 1.2
BOX_CORNER = 0.18
BOX_STROKE = (BLACK, 4)     # (colour, width)
BOX_SPACING = 4.5           # centre to centre
MONEY_FONT_SIZE = 46
MONEY_Y = 0.0               # the money's centre, from the box's

BOARD_SCALE = 0.9
TITLE_FONT_SIZE = 26        # a titled box's title (TOTAL), over its money
TITLED_H = 1.55             # a titled box's height (BOX_H, plus room for the title)
TITLE_Y = 0.43              # the title's centre, from the box's
TITLED_MONEY_Y = -0.15      # the money's, in a titled box

CATEGORY_FONT_SIZE = 40
PILL_H = 0.85
PILL_PAD = 0.45             # the pill's ends past the text, each side
PILL_STROKE = (BOARD_GOLD, 8)


def money(v):
    """A score as the boxes show it, `$5,100`. Module level, so a counter holding it
    pickles."""
    return f"${int(round(v)):,}"


class ScoreBox(VGroup):
    """Role handles: `.rect`, `.counter` (its `.mob` joins the box at the first
    count or `set_value`)."""

    def __init__(self, seat, scale=1.0, title=None, **kwargs):
        super().__init__(**kwargs)
        self.seat = seat
        self.money_y = MONEY_Y if title is None else TITLED_MONEY_Y
        self.rect = RoundedRectangle(width=BOX_W * scale,
                                     height=(BOX_H if title is None else TITLED_H) * scale,
                                     corner_radius=BOX_CORNER * scale,
                                     stroke_color=BOX_STROKE[0],
                                     stroke_width=BOX_STROKE[1] * scale,
                                     fill_color=SEAT_COLORS[seat], fill_opacity=1)
        self.add(self.rect)
        if title is not None:
            self.title = crisp_text(title, font_size=TITLE_FONT_SIZE * scale, color=BLACK,
                                    weight=BOLD).move_to(UP * TITLE_Y * scale)
            self.add(self.title)
        self.counter = CrispCounter("", ValueTracker(0), left=0, y=self.money_y * scale,
                                    font_size=MONEY_FONT_SIZE * scale, color=BLACK,
                                    weight=BOLD, fmt=money, align=ORIGIN)
        self.shown = False

    def _sync(self):
        """Put the readout where the box is now, at the box's present size."""
        k = self.rect.width / BOX_W
        c = self.rect.get_center()
        self.counter.place(left=c[0], y=c[1] + self.money_y * k,
                           font_size=MONEY_FONT_SIZE * k)
        if not self.shown:
            self.add(self.counter.mob)
            self.shown = True

    def set_value(self, value):
        """Show `value` at once."""
        self.counter.tracker.set_value(value)
        self._sync()
        return self

    def count_anim(self, value, *, flash="none", follow=False):
        """The readout counting to `value`, to play alongside anything else; call
        end_count() after the play. No colour flash by default (the user's call).
        follow=True: the box is moving during the count (see `slide`), and the readout
        moves with it."""
        self._sync()
        if follow:
            # added before the counter's own updater, so it runs first each frame
            self.counter.mob.add_updater(lambda m: self._anchor())
        return self.counter.count_anim(value, flash=flash)

    def _anchor(self):
        k = self.rect.width / BOX_W
        c = self.rect.get_center()
        self.counter.left, self.counter.y = c[0], c[1] + self.money_y * k
        self.counter.font_size = MONEY_FONT_SIZE * k

    def end_count(self):
        self.counter.end_count()


class ScoreBoxes(VGroup):
    """The three boxes in a row, red, yellow, blue. `.red`, `.yellow`, `.blue`."""

    def __init__(self, scale=1.0, spacing=BOX_SPACING, title=None, **kwargs):
        super().__init__(*[ScoreBox(s, scale, title) for s in SEATS], **kwargs)
        self.arrange(RIGHT, buff=spacing - BOX_W * scale)
        self.red, self.yellow, self.blue = self

    def box(self, seat):
        return getattr(self, seat)

    def others(self, seat):
        """Every box but `seat`'s, in seat order."""
        return VGroup(*[self.box(s) for s in SEATS if s != seat])


class CategoryPill(VGroup):
    """The category, white, in a navy pill with a gold border. `.pill`, `.text`."""

    def __init__(self, category, **kwargs):
        super().__init__(**kwargs)
        self.text = crisp_text(category, font_size=CATEGORY_FONT_SIZE, color=WHITE,
                               weight=BOLD)
        self.pill = RoundedRectangle(width=self.text.width + 2 * PILL_PAD + PILL_H / 2,
                                     height=PILL_H, corner_radius=PILL_H / 2,
                                     stroke_color=PILL_STROKE[0],
                                     stroke_width=PILL_STROKE[1], fill_color=BG_COLOR,
                                     fill_opacity=1)
        self.add(self.pill, self.text.move_to(self.pill))


class ScoreboardView(VGroup):
    """The board, the score boxes over it and the category under it, filling the frame.
    Role handles: `.boxes`, `.board`, `.category`, `.wedge` (the current wedge, or None).
    """

    def __init__(self, phrase, category, **kwargs):
        super().__init__(**kwargs)
        self.board = Board()
        self.board.show_puzzle(phrase)              # before scaling: its letters scale too
        self.board.scale(BOARD_SCALE, scale_stroke=True)
        self.board.set_z_index(-1)      # always behind the boxes (they pass over it)
        self.boxes = ScoreBoxes()
        self.category = CategoryPill(category)
        y_boxes, y_board, y_category, self.box_gap = self.column(self.boxes.height)
        self.boxes.move_to(UP * y_boxes)
        self.board.move_to(UP * y_board)
        self.category.move_to(UP * y_category)
        for box in self.boxes:
            box.set_value(0)            # each box shows $0 from the start
        self.add(self.board, self.category, self.boxes)
        self.wedge = None
        self.misses = VGroup()          # the wrong letters, in the bottom-right corner
        self.full_board_left = self.board.frame.get_left()[0]
        self.full_board_top = self.board.frame.get_top()[1]

    def miss_spot(self, k, width, height):
        """The centre for the k-th wrong letter's box (k from 0), `width` x `height`, in
        the column right of the board, at full size: its right edge a column gap from the
        frame's (as the wedge's left edge is, on the left), the first's top level with the
        board's top, each next one MISS_GAP below the last (the user's call)."""
        top = self.full_board_top - k * (height + MISS_GAP)
        return np.array([config.frame_x_radius - self.box_gap - width / 2,
                         top - height / 2, 0.0])

    def add_miss(self, box):
        """`box` (from miss_box, after its play) joins the view's wrong letters, so it
        moves with the view for the rest of the round."""
        self.misses.add(box)
        self.add(box)

    def core(self):
        """The board, boxes and category: what the view is laid out by (a wedge in the
        corner is left out, so it never moves them)."""
        return VGroup(self.board, self.boxes, self.category)

    def wedge_spot(self, width, height):
        """The centre for an upright wedge `width` x `height` in the bottom-left corner of
        the view at full size: its left and bottom edges as far from the frame's as the
        column's gaps (`column`)."""
        return np.array([-config.frame_x_radius + self.box_gap + width / 2,
                         -config.frame_y_radius + self.box_gap + height / 2, 0.0])

    def set_wedge(self, wedge):
        """Make `wedge` (from take_wedge, after its play) the current wedge, part of the
        view; an earlier one leaves the view and the scene's frame is the caller's."""
        if self.wedge is not None:
            self.remove(self.wedge)
        self.wedge = wedge
        self.add(wedge)

    def drop_wedge(self):
        """The current wedge leaves the view: no wedge now. Returns it, for wedge_out
        and then for the scene to remove (out of the view first, so removing it does
        not break the view apart)."""
        w = self.wedge
        if w is not None:
            self.remove(w)
        self.wedge = None
        return w

    def column(self, box_h):
        """(boxes' y, board's y, category's y, gap) for a row of boxes `box_h` tall: the
        frame's top, the boxes, the board, the category and the frame's bottom equally
        spaced (the user's call, 2026-11-04), the board and category at their size now.
        So a taller row of boxes (the TOTALs) moves the board and category down."""
        top = config.frame_y_radius
        board_h, pill_h = self.board.frame.height, self.category.height
        gap = (2 * top - box_h - board_h - pill_h) / 4
        return (top - gap - box_h / 2, top - 2 * gap - box_h - board_h / 2,
                -top + gap + pill_h / 2, gap)


# ── the round's totals: larger TOTAL boxes (01g-h, 02's end; config.py play_send /
# play_bump) ───────────────────────────────────────────────────────────────────────
TOTALS_SCALE = 1.3          # the TOTAL boxes, relative to the small ones
TOTALS_SPACING = 5.0
TOTALS_Y = -0.6
OFF_LEFT = LEFT * 17        # far enough to clear the frame from anywhere on it


def total_boxes(values):
    """The TOTAL boxes showing `values` ({seat: money}), off the frame's right, ready to
    come in as everything else goes off the left (config.py play_send)."""
    big = ScoreBoxes(scale=TOTALS_SCALE, spacing=TOTALS_SPACING,
                     title="TOTAL").move_to(UP * TOTALS_Y)
    for s in SEATS:
        big.box(s).set_value(values[s])
    return big.shift(-OFF_LEFT)


# ── the wheel view: the scoreboard view on top, the wheel's top half below ──────────
VIEW_SCALE = 0.58           # the scoreboard view, shrunk to fit over the wheel
WHEEL_SCALE = 0.8
WHEEL_CENTER_Y = -4.5       # on the frame's bottom edge: only the top half shows
WHEEL_START_Y = -8.3        # below the frame, pointers and all, before it rises


def to_wheel_view(view, **kwargs):
    """The scoreboard view's move up into the wheel view (an animation; kwargs, e.g. a
    rate_func, go to it)."""
    core = view.core()                          # laid out by these, never by a wedge
    view.full_center = c = core.get_center()    # for from_wheel_view
    # its top as far below the frame's as it is at full size, scaled: so the boxes stay
    # so the gaps stay equal (column), scaled
    y = config.frame_y_radius - view.box_gap * VIEW_SCALE - core.height * VIEW_SCALE / 2
    return view.animate(**kwargs).scale(VIEW_SCALE, about_point=c,
                                        scale_stroke=True).shift(UP * y - c)


def from_wheel_view(view, **kwargs):
    """The scoreboard view back to filling the frame, where it was before to_wheel_view."""
    c = view.core().get_center()
    return view.animate(**kwargs).scale(1 / VIEW_SCALE, about_point=c,
                                        scale_stroke=True).shift(view.full_center - c)


def wedge_out(wedge, run_time=None, total=None, **kwargs):
    """`wedge` (the view's, taken out of it by view.drop_wedge() FIRST, so the view can
    move in the same play) moving off the frame's left edge (an animation; kwargs, e.g.
    a rate_func, go to it). Remove it from the scene after the play. In a play `total`
    long, it takes the first `run_time` of it."""
    if run_time is not None and total is not None:
        kwargs.setdefault("rate_func", squish_rate_func(smooth, 0, min(1, run_time / total)))
    return wedge.animate(**kwargs).shift(
        LEFT * (wedge.get_right()[0] + config.frame_x_radius + 0.1))


WEDGE_Z = 1                 # the current wedge, over everything it passes
WEDGE_SCALE = 1.5           # the current wedge in the corner, relative to its size on
                            # the wheel in the wheel view (the user asked for it bigger)


def take_wedge(view, wheel, i, **kwargs):
    """(wedge, animation): a copy of wheel space i, its fill and label, and its move from
    the wheel to the view's corner (wedge_spot), turning upright on the way (rim at the
    top) and growing to WEDGE_SCALE times its size on the wheel; kwargs (e.g. a
    rate_func) go to the animation. The wheel keeps its own space. Call
    view.set_wedge(wedge) after the play."""
    wedge = wheel.space(i).copy().set_z_index(WEDGE_Z)
    _, _, turn = wheel.pose()
    angle = (PI / 2 - wheel.space_angle(i) - turn + PI) % TAU - PI   # the shortest way
    upright = wedge.copy().rotate(angle).scale(WEDGE_SCALE, scale_stroke=True)
    end = view.wedge_spot(upright.width, upright.height)
    start, c0 = wedge.copy(), wedge.get_center()

    def step(m, a):
        m.become(start).rotate(angle * a).scale(interpolate(1, WEDGE_SCALE, a),
                                                 scale_stroke=True)
        m.move_to(interpolate(c0, end, a))
    return wedge, UpdateFromAlphaFunc(wedge, step, **kwargs)


def place_wheel(wheel, pointers):
    """Scale the wheel and its pointers for the wheel view and put them below the frame,
    ready to rise; returns the rise (a vector) for Wheel.spin."""
    group = VGroup(wheel, pointers)
    group.scale(WHEEL_SCALE, about_point=wheel.ring.get_center(), scale_stroke=True)
    group.shift(UP * WHEEL_START_Y - wheel.ring.get_center())
    return UP * (WHEEL_CENTER_Y - WHEEL_START_Y)


def fade_to(mob, opacity, owner, start=None, **kwargs):
    """`mob`'s opacity running from `start` to `opacity`, touching nothing else, so it can
    play on a part of something that moves or carries updaters. `owner` is the on-screen
    mobject `mob` is part of (the Pointers, the Wheel), and is what the animation names:
    naming `mob` itself, a loose group of parts, makes the scene pull them out of their
    group (a Pointers so broken up stops running its updater: no flapper, no sound), and
    naming a stand-in leaves `mob` out of what is redrawn, so the fade would jump.
    `start`: the opacity it runs from; by default, `mob`'s now (so fading to where it
    already is changes nothing)."""
    if start is None:
        start = _opacity(mob)
    return UpdateFromAlphaFunc(
        owner, lambda _, a: mob.set_opacity(interpolate(start, opacity, a)), **kwargs)


def _opacity(mob):
    """`mob`'s opacity now: its first drawn piece's fill's."""
    return mob.family_members_with_points()[0].get_fill_opacity()


WHEEL_DIM = 0.45            # the wheel's other spaces, ring and the other seats' boxes
                            # once it stops (the user, 2026-11-04: less extreme than the
                            # house 0.2)
POINTER_DIM = 0.1           # the other seats' pointers and flappers: fainter (the user,
                            # 2026-11-04: more faded than WHEEL_DIM; 2026-11-05: fainter
                            # than the house 0.2)
DIM_OVERLAP = 0.0           # the wheel's dim starts this long before the spin stops: none,
                            # it starts as the wheel stops (the user, 2026-11-05; was 0.5),
                            # so it runs over the play's settle


def landing_rate(spin_time, total, overlap=DIM_OVERLAP):
    """The rate_func, in a play `total` long whose spin takes the first `spin_time`, for
    what emphasises the landing: from `overlap` before the wheel stops to the play's end
    (spin_dims' wheel dim; anything to go with it, e.g. 01's relabel)."""
    return squish_rate_func(smooth, (spin_time - overlap) / total, 1)


def spin_dims(wheel, pointers, landing, seat, spin_time, total, overlap=DIM_OVERLAP,
              boxes=None):
    """The dims of a spin by `seat` that lands on space `landing`, to play alongside the
    spin in one play `total` long whose spin takes the first `spin_time`: the other two
    seats' pointers and flappers to POINTER_DIM (and, given `boxes`, their score boxes to
    WHEEL_DIM: it is `seat`'s turn) early in the spin, and every other space, the ring and the pegs
    to WHEEL_DIM as it lands (landing_rate), as the landed space's black border forms.
    List them AFTER any `.animate` of the view in the play (to_wheel_view), which would
    otherwise put the boxes' opacity back.
    A wheel already dimmed by an earlier landing (a spin from the wheel view, play_spin's
    in_place) comes back to full, and that landing's border goes, early in the spin."""
    f = spin_time / total
    early = squish_rate_func(smooth, 0.1 * f, 0.35 * f)
    landed = landing_rate(spin_time, total, overlap)
    n = len(wheel.labels)
    parts = [(wheel.space(i), 1.0 if i == landing else WHEEL_DIM) for i in range(n)]
    parts += [(wheel.ring, WHEEL_DIM), (wheel.pegs, WHEEL_DIM)]
    starts = [_opacity(m) for m, _ in parts]
    borders = [(b, b.get_stroke_opacity(), 1.0 if i == landing else 0.0)
               for i, b in enumerate(wheel.borders)]

    def wheel_step(_, a):
        e, l = early(a), landed(a)
        for (m, o1), o0 in zip(parts, starts):
            m.set_opacity(interpolate(interpolate(o0, 1.0, e), o1, l))
        for b, o0, o1 in borders:
            b.set_stroke(opacity=interpolate(interpolate(o0, 0.0, e), o1, l))
    dims = [pass_pointers(pointers, seat, rate_func=early),
            UpdateFromAlphaFunc(wheel, wheel_step)]
    if boxes is not None:
        dims.append(pass_turn(boxes, seat, rate_func=early))
    return dims


def _fades(targets, owner, **kwargs):
    """One animation fading each (mob, opacity) of `targets` from where it is now, all
    parts of `owner` (see fade_to)."""
    starts = [_opacity(m) for m, _ in targets]

    def step(_, a):
        for (m, o), o0 in zip(targets, starts):
            m.set_opacity(interpolate(o0, o, a))
    return UpdateFromAlphaFunc(owner, step, **kwargs)


def pass_turn(boxes, seat, **kwargs):
    """It is `seat`'s turn now: its box to full and the others' to WHEEL_DIM, each from
    where it is (an animation; kwargs, e.g. a rate_func or run_time, go to it). A turn
    passing after a miss, or a spin's start (spin_dims)."""
    return _fades([(boxes.box(s), 1.0 if s == seat else WHEEL_DIM) for s in SEATS],
                  boxes, **kwargs)


def pass_pointers(pointers, seat, **kwargs):
    """`seat`'s pointer and flapper to full and the others' to POINTER_DIM, each from
    where it is: the turn passing while the wheel is on screen (kwargs go to it). Seat by
    seat, so each fades from its own opacity (one start for the two others made a dim
    one jump up and fade back)."""
    return _fades([(pointers.of(s), 1.0 if s == seat else POINTER_DIM) for s in SEATS],
                  pointers, **kwargs)


def wheel_undim(wheel, **kwargs):
    """The wheel back to full from a landing's dims, its border going (an animation;
    kwargs go to it): the turn passing after a LOSE A TURN or BANKRUPT, with the wheel
    staying on screen."""
    n = len(wheel.labels)
    parts = [wheel.space(i) for i in range(n)] + [wheel.ring, wheel.pegs]
    starts = [_opacity(m) for m in parts]
    borders = [(b, b.get_stroke_opacity()) for b in wheel.borders]

    def step(_, a):
        for m, o0 in zip(parts, starts):
            m.set_opacity(interpolate(o0, 1.0, a))
        for b, o0 in borders:
            b.set_stroke(opacity=interpolate(o0, 0.0, a))
    return UpdateFromAlphaFunc(wheel, step, **kwargs)


def turn_undim(boxes, seat, **kwargs):
    """`seat`'s turn is over: the other seats' boxes back from WHEEL_DIM to full."""
    return fade_to(boxes.others(seat), 1.0, boxes, start=WHEEL_DIM, **kwargs)


def slide(mob, by, **kwargs):
    """`mob` moving by `by` (an animation), shifted a step each frame rather than
    interpolated, so its parts' updaters keep running (a box's counter ticking as it
    moves, ScoreBox.count_anim(follow=True)); `.animate` would suspend them."""
    done = [0.0]

    def step(m, a):
        m.shift(by * (a - done[0]))
        done[0] = a
    return UpdateFromAlphaFunc(mob, step, **kwargs)


# ── a called letter: the speech bubble (hangman's: game_board.bubble) ──────────────
BUBBLE_FONT_SIZE = 56       # hangman's BUBBLE_FS
BUBBLE_TIP_X = -7.9         # hangman's: the tail's tip at the frame's left edge
BUBBLE_BOX_GAP = 0.2        # the bubble's top, below the boxes' bottom


ANSWER_FONT_SIZE = 40       # a solve's bubble (the user's call, 2026-11-05: smaller
                            # than a letter's, over two lines)
BUBBLE_STROKE = (BLACK, 4.0)    # (colour, width): darker and thicker than speech_bubble's
                                # grey 2 (the user, 2026-11-12)
ANSWER_PAD = (0.5, 0.3)     # (pad_w, pad_h) round a phrase: more side margin than
                            # speech_bubble's 0.3, the same top and bottom (the user, 2026-11-12)


def guess_bubble(view, letter):
    """`letter`'s speech bubble, hangman's look, near the top left: its tail's tip at the
    frame's left edge and its top just under the boxes (where the board's rounded end
    leaves room). Enter it as hangman does: GrowFromPoint(b, b.tip_dot.get_center()).
    A whole answer (more than one character; a "\n" breaks its lines) is set at
    ANSWER_FONT_SIZE."""
    phrase = len(letter) > 1
    pad = dict(zip(("pad_w", "pad_h"), ANSWER_PAD)) if phrase else {}
    b = speech_bubble(letter.upper(), font_size=ANSWER_FONT_SIZE if phrase else BUBBLE_FONT_SIZE,
                      tail="left",
                      weight=BOLD,          # bold, as the board's letters (the user's call)
                      text_color=BLACK,     # black, not hangman's navy (the user's call)
                      stroke_color=BUBBLE_STROKE[0], stroke_width=BUBBLE_STROKE[1], **pad)
    top = view.boxes.get_bottom()[1] - BUBBLE_BOX_GAP
    b.shift(np.array([BUBBLE_TIP_X - b.tip_dot.get_x(), top - b.get_top()[1], 0]))
    return b


def bubble_out(bubble, start, run_time, total):
    """The bubble fading out (hangman's exit) from `start` seconds into a play `total`
    long, over `run_time` seconds of it: e.g. start=reveal.light_times[0] for "as the
    first blue box shows up"."""
    return FadeOut(bubble, rate_func=squish_rate_func(smooth, start / total,
                                                      min(1, (start + run_time) / total)))


class _CappedFade(FadeOut):
    """bubble_fade's animation: its rate func is set once the play's run time is known."""

    def __init__(self, bubble, fade, **kwargs):
        self.fade = fade
        super().__init__(bubble, **kwargs)

    def begin(self):
        self.rate_func = squish_rate_func(smooth, 0, min(1, self.fade / self.run_time))
        super().begin()


def bubble_fade(bubble, run_time=0.5):
    """The bubble fading out from the play's start over `run_time` seconds, or over the
    whole play if that is shorter: a solve's bubble, which faded over the whole solve,
    two seconds and more on a long board (the user, 2026-11-13: 0.5 s, as a call's)."""
    return _CappedFade(bubble, run_time)


# ── scoring: the value flies from each letter to the box ───────────────────────────
FLIGHT_Z = 2                # over the board and the boxes


def _money_label(text):
    """A value on the move (money_flights, money_out): the boxes' black bold money, with
    a white outline so it reads over the board and the navy."""
    return crisp_text(text, font_size=MONEY_FONT_SIZE, color=BLACK, weight=BOLD
                      ).set_stroke(WHITE, 6, background=True).set_z_index(FLIGHT_Z)


def _pop(a):
    """A pop's size over its progress `a` (0 to 1): from nothing, past full, to full."""
    return max(smooth(a) + FLIGHT_OVERSHOOT * np.sin(PI * a), 1e-3)


POP_FADE_IN = 0.2           # a pop's share spent fading in: a value scaled to nearly
                            # nothing still renders as a speck, so it starts unseen


def _popped(label, shape, a, where):
    """`label` as `shape` at progress `a` of its pop, at `where`."""
    label.become(shape).scale(_pop(a), scale_stroke=True).move_to(where)
    label.set_opacity(min(1.0, a / POP_FADE_IN))
FLIGHT_POP = 0.3            # the share of a flight spent popping out of its letter
FLIGHT_RISE = 0.35          # how far it rises out of the letter as it pops
FLIGHT_OVERSHOOT = 0.2      # the pop's overshoot, as a share of full size
FLIGHT_LANDING = 0.6        # its size as it reaches the box


def money_flights(reveal, box, value, *, travel_time, count_time):
    """The animation of `value` (e.g. a wedge's 500) popping out of each tile of `reveal`
    (a Board.reveal) as it lights blue, in the box's money style, and flying to `box`,
    which counts up by `value` over `count_time` as each one lands, `travel_time` after
    its tile lit. Play it in the SAME play as `reveal`, both at the reveal's run_time;
    if the last one would land and count after the reveal ends, build the reveal with a
    tail long enough for it (`flight_tail`)."""
    return _MoneyFlights(reveal, box, value, travel_time, count_time)


def flight_tail(travel_time, count_time, delay):
    """The tail a reveal needs (Board.reveal's `tail`) for money_flights to finish inside
    it: what the last flight and count outlast its tile's `delay` (lit to shown) by."""
    return max(0.0, travel_time + count_time - delay)


class _MoneyFlights(Animation):
    """money_flights. Its mobject holds the box (redrawn as it counts) and the flying
    values; clean-up takes the values out of the scene."""

    def __init__(self, reveal, box, value, travel, count):
        # from each tile lighting blue (the user's call), not its letter showing
        times = [t * reveal.total / reveal.run_time for t in reveal.light_times]
        assert not times or times[-1] + travel + count <= reveal.total + 1e-6, \
            "build the reveal with tail=flight_tail(...)"
        self.box, self.value, self.travel, self.count = box, value, travel, count
        self.hits = [t + travel for t in times]
        self.starts = [g.get_center() for _, g in reveal.cells]
        self.times = times
        self.total = reveal.total
        self.v0 = box.counter.tracker.get_value()
        self.labels = [_money_label(money(value)) for _ in times]
        self.shapes = [m.copy() for m in self.labels]
        for m in self.labels:
            m.set_opacity(0)
        super().__init__(VGroup(box, *self.labels), run_time=reveal.run_time,
                         rate_func=linear)

    def interpolate_mobject(self, alpha):
        t = alpha * self.total
        end = self.box.rect.get_center()
        for label, shape, t0, start in zip(self.labels, self.shapes, self.times,
                                           self.starts):
            u = (t - t0) / self.travel
            if not 0 <= u < 1:
                label.set_opacity(0)
                continue
            out = start + UP * FLIGHT_RISE
            if u < FLIGHT_POP:
                a = u / FLIGHT_POP
                _popped(label, shape, a, interpolate(start, out, smooth(a)))
            else:
                a = smooth((u - FLIGHT_POP) / (1 - FLIGHT_POP))
                label.become(shape).scale(interpolate(1, FLIGHT_LANDING, a),
                                          scale_stroke=True).move_to(
                    interpolate(out, end, a))
        v = self.v0 + sum(self.value * smooth(min(1, max(0, (t - h) / self.count)))
                          for h in self.hits)
        if abs(v - self.box.counter.tracker.get_value()) > 1e-6:
            self.box.set_value(v)

    def clean_up_from_scene(self, scene):
        scene.remove(*self.labels)


# ── a cost: money popping out of the box ─────────────────────────────────────────
OUT_DROP = 0.75             # how far below the box's bottom the cost pops out to
OUT_DRIFT = 0.3             # ...and drifts on, down, as it fades
OUT_POP = 0.3               # the shares of money_out's time: the pop,
OUT_COUNT = (0.25, 0.8)     # the box's count down (start, end),
OUT_FADE = 0.65             # and the fade's start


def money_out(box, amount, **kwargs):
    """The animation of a cost (e.g. a vowel's 250): "−$250" popping out of the bottom
    of `box`, then drifting down and fading, while the box counts down by `amount`. kwargs
    (run_time) go to the animation. Play it with its sound by the scene's play_cost."""
    return _MoneyOut(box, amount, **kwargs)


class _MoneyOut(Animation):
    """money_out. Its mobject holds the box (redrawn as it counts) and the cost; clean-up
    takes the cost out of the scene."""

    def __init__(self, box, amount, **kwargs):
        self.box, self.amount = box, amount
        self.v0 = box.counter.tracker.get_value()
        self.label = _money_label("\u2212" + money(amount))   # a real minus sign
        self.shape = self.label.copy()
        self.label.set_opacity(0)
        kwargs.setdefault("rate_func", linear)
        super().__init__(VGroup(box, self.label), **kwargs)

    def interpolate_mobject(self, alpha):
        start = self.box.rect.get_center()
        out = np.array([start[0], self.box.rect.get_bottom()[1] - OUT_DROP, 0])
        if alpha < OUT_POP:
            a = alpha / OUT_POP
            _popped(self.label, self.shape, a, interpolate(start, out, smooth(a)))
        else:
            a = smooth((alpha - OUT_POP) / (1 - OUT_POP))
            fade = smooth(max(0, (alpha - OUT_FADE) / (1 - OUT_FADE)))
            self.label.become(self.shape).move_to(out + DOWN * OUT_DRIFT * a)
            self.label.set_opacity(1 - fade)
        c0, c1 = OUT_COUNT
        v = self.v0 - self.amount * smooth(min(1, max(0, (alpha - c0) / (c1 - c0))))
        if abs(v - self.box.counter.tracker.get_value()) > 1e-6:
            self.box.set_value(v)

    def clean_up_from_scene(self, scene):
        scene.remove(self.label)


# ── a wrong letter: its box in the bottom-right corner ───────────────────────────
MISS_SCALE = 1.0            # a wrong letter's box, relative to a tile on the board:
                            # the same size (the user's call), leaving room for more
MISS_GAP = 0.15             # between two wrong letters' boxes
MISS_BORDER = CRIMSON       # a wrong letter's box's border: style.py's CRIMSON, a
                            # counter's going-down colour (the user's call, over
                            # LIGHT_RED, which they tried and liked less)


def miss_box(view, letter, **kwargs):
    """(box, animation): `letter`'s box (a white board tile with a MISS_BORDER border and
    the board's letter) and its move in from the frame's right edge to its spot in the
    column right of the board (miss_spot, below any already there); kwargs (e.g. a rate_func) go to the
    animation. Call view.add_miss(box) after the play."""
    k = MISS_SCALE * BOARD_SCALE    # the board's tiles at full size, times MISS_SCALE
    tile = Rectangle(width=TILE_W, height=TILE_H, stroke_color=MISS_BORDER,
                     stroke_width=TILE_STROKE, fill_color=WHITE, fill_opacity=1)
    box = VGroup(tile, Board._glyph(letter.upper(), tile, LETTER_FONT_SIZE))
    box.scale(k, scale_stroke=True)
    end = view.miss_spot(len(view.misses), box.width, box.height)
    box.move_to(end).shift(RIGHT * (config.frame_x_radius - box.get_left()[0]))
    return box, box.animate(**kwargs).move_to(end)
