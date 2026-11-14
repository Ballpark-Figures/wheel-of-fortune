"""Scene 17: the Wild Card. Yellow lands on it on THE WILD CHILD, takes it, calls D on its
$500 and spends it on C; the LIKE AND SUBSCRIBE bonus board with C D P O, the card's fourth
consonant H; what it is worth in the bonus round; how often it is used; and when to use it.

  a wild        — on screen from the first frame (it follows talking head THJ): the Round 1
                  wheel view resting on the WILD CARD under yellow's pointer (landed: the
                  rest dimmed), THE WILD / CHILD, RHYME TIME, THEIL showing, yellow $0; the
                  wheel goes down, the board comes back, and the card comes off the wedge to
                  the HELD spot by the board's top-left corner as its green $500 goes to the
                  money-wedge spot, bottom left (the user), a copy: the $500 stays on the wheel
  b calls       — yellow's bubble D; QUICK SCORING, two D's, the box up $1,000; then
                  yellow's bubble C as the WILD CARD and its $500 poof (spent); C, the box
                  up $500 (old b and c, one beat: the user)
  c bonus_board — everything off the left; from the right, 15's LIKE AND SUBSCRIBE board,
                  FAMOUS DUO, RSTLNE and C D on the board, the RSTLN E box bottom left and a
                  C D P O box bottom right, the card by the board's top-left corner
  d blank       — the right box widens to the left, a fourth consonant dash after P, as
                  the card poofs (spent)
  e fill_h      — H into it (no H in the puzzle: no tiles)
  f value       — off the top; up from the bottom, Wild Card Value / (Bonus Round), one bar
                  Average Prize with $50,499 above it
  g shrink      — the bar lowered to 6.32% of itself, the rest faded; $3,192 beside it
  h usage       — off the left; from the right, Wild Usage Frequency; Actual and Model
                  grow (12's bars)
  i when        — off the left; from the right, When to Use Wild, Round 1 to 4 across
  j top_dollar  — each round's Top Dollar wedge up from the bottom under its label
  k round1      — Round 1's $900, $850, $800 up beside its $2,500
  l round3      — Round 3's $900, $850 up beside its $3,500

Scene 18 is animated and unwritten, so 17 ends with l's frame up.

NUMBERS: all from assets/wild_card_cache.json (assets/wild_card_data.py), each checked
against wedges.ipynb's saved output:
  $50,499, 6.32 points, $3,192 (f-g) — wc04, `bonus_analysis.wild_card_bonus_ev`: the bonus
                  search's best final EWMA with 4 consonants less with 3, times the average
                  bonus prize of the last 5 years ($1,000,000 included)
  Model 27.6% (h)  — wc08's P(spent) under the best threshold rule, over its 478 scored
                  pickups ("all" row)
  Actual 5.2% (h)  — of those same 478 pickups, the 25 really spent in the main game (the
                  user's, 2026-11-10: per pickup, the model's set)
  the wedges (j-l) — wc04's best threshold rule (R1 $800+, R2 $3,500+, R3 $850+, R4 $5,000+),
                  each round's S44 cash values at or above it (`cash_values`), one a value
$500 a letter on the WILD CARD: assets/wheel.py UNDER_WILD (the VO's "a $500 wedge").
Yellow's $0 at the start: the user's (2026-11-10). FLAGGED: red's $2,300 and blue's $1,450
are stand-ins (the user asked for some money on the board; no figure was given).

REUSE MAP
  board, boxes, pill (a-b) — assets/scoreboard.py `ScoreboardView`, yellow's turn by the
                      others' WHEEL_DIM (09's setup, 09prize_wedge.py:199-217); on from
                      frame 0; off with c's send
  wheel view (a)    — `Wheel(round=1)`, `Pointers`, `place_wheel`, `to_wheel_view` applied at
                      once (09's `_done`), resting as 13's setup rests (13final_spin.py:137);
                      the landing's dims applied at once (`spin_dims`, as a spin leaves them);
                      off down by config `play_return` (09:326)
  card to the corner (a) — the card alone (the space label's first piece) on scoreboard
                      `take_wedge`'s move, ending at 09's HELD spot (`_take_held`,
                      09:300-316); in the same play the $500, scoreboard `take_wedge` of
                      `Wheel(wild_card=False)` at the same pose (09's `_setup_take`,
                      09:278-298), to the money-wedge spot (the user); the $500 itself stays on the
                      wheel, slipped under the space's fills, as a money wedge does (01, 02c, 13)
  bubbles (b)       — `guess_bubble` over the held wedge + config `play_bubble` (09:222-226)
  quick scoring (b) — 12's `_quick_score` (12express.py:608-625): one glock, one thud,
                      the box counting the letter's whole money
  wild spent (b)    — 12n's held-wedge exit: `drop_wedge`, `FadeOut` with quick_whoosh_sfx
                      (12express.py:643-653), the $500 fading with it (the user), alongside
                      C's bubble
  send off left (c, h, i) — scoreboard OFF_LEFT, config `play_send`'s move (01intro.py:192),
                      the new frame in from the right in the same play, whoosh_sfx
  bonus board (c)   — 15's `_setup_board_in` placement (15bonus_letters.py:293-308) with
                      15's constants, `LetterBox` at 15's BOX_EDGE (15:386-401), RSTLN E
                      bottom left as 15g leaves it
  blank (d)         — the box's frame to a LetterBox(4, 1)'s, the letters sliding to its
                      slots, its fourth dash in with PING (no precedent; scene-local, the user)
  fill H (e)        — 15's `_fill` (15:256-280), called from 15's class
  off top / up from bottom (f) — 07j's swap (07vowel_cost.py:808-820), whoosh_sfx
  titles (f, h, i)  — crisp_text 44 bold white at y 3.5 (07:203); f's subtitle 15n's
                      (SUBTITLE_SIZE 30, SUBTITLE_GAP 0.12, 15:167-169)
  value bar (f-g)   — 07's `_money_column` look: bar_graph `get_stacked_column` under a
                      `column_cover`, 07's BAR_BASE / FULL_H / J_W / TIER_GAP / FADED and
                      `_money_label`; lowered by `lower_cover` with BAR_DOWN (07k,
                      07:822-826); $3,192 07's `_side_label` (07:786-790), fading in late
                  (07l); "Average Prize" under it as 12's bar names (`_name`, 12:235-238)
  usage bars (h)    — 12's `_setup_actual` / `_bar` (12express.py:673-702): `get_bar_chart`
                      y_max 100, LIGHT_BLUE, `_name` names, x.x% above, x axis; both bars up
                      in h, Actual then Model (grow_bars' lag), one BAR_UP
  round labels (i)  — crisp_text 36 (08's T_TITLE_SIZE) white on one baseline, in with the
                      title; labels and wedges placed so the title to the labels equals the
                      wedges to the frame's bottom (the user)
  wedges (j-l)      — copies of a `Wheel(round=r)`'s spaces stood upright (10's `_upright`,
                      10mystery.py:247-250) and scaled to WEDGE_H (10:450-460); up from below
                      the frame with quick_whoosh_sfx, a lag between them; a row re-centring
                      as wedges join it, its Top Dollar sliding over

SETTLED (the user, 2026-11-10): per pickup, Actual over the model's 478 (5.2%); the WILD
CARD poofs as C is called; bubble + quick scoring; yellow at $0; 15's full board layout; the
box widens in the scene; upright wedges in a row, Top Dollar first, one a value; $3,192
beside the shrunk part, $50,499 staying above the faded part.

Render:  render 17a --very-fast
"""
from pathlib import Path
import importlib.util
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from bpkfigures.bar_graph import (get_bar_chart, grow_bars, get_stacked_column, column_cover,
                                  lower_cover)
from assets.board import Board
from assets.scoreboard import (ScoreboardView, CategoryPill, BOARD_SCALE, guess_bubble,
                               bubble_out, place_wheel, to_wheel_view, spin_dims, SEATS,
                               WHEEL_DIM, POINTER_DIM, WEDGE_Z, WEDGE_SCALE, OFF_LEFT,
                               take_wedge)
from assets.tiles import fits
from assets.wheel import Wheel, Pointers, LAYOUT, WILD_POS, UNDER_WILD, TD_POS, ROUNDS
from assets.letter_box import LetterBox, BOX_H
from assets.wild_card_data import load


def _module(name, file):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).resolve().parent / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


P09 = _module("prize_wedge_09", "09prize_wedge.py")       # its take to the held spot
P12 = _module("express_12", "12express.py")               # its bars' look
P15 = _module("bonus_letters_15", "15bonus_letters.py")   # its board, boxes and fill
P07 = P12.P07                                             # its money bar's look

DATA = load()
BONUS, USAGE, RULE = DATA["bonus"], DATA["usage"], DATA["rule"]

# a-c: the puzzle (the script's)
PHRASE = "THE WILD CHILD"
BOARD_LINES = "THE WILD\nCHILD"           # the script's two lines
CATEGORY = "RHYME TIME"
SHOWN = "THEIL"                           # the script's
SEAT = "yellow"                           # the user's
START = {"red": 2300, "yellow": 0, "blue": 1450}   # yellow's $0 the user's; red's and
                                                    # blue's stand-ins (the user: some money
                                                    # on the board)
VALUE = int(UNDER_WILD.strip("$").replace(",", ""))   # the WILD CARD's $500 (and c's, the
                                                      # previous spin's value)
CALLS = ("D", "C")                        # the script's
assert VALUE == 500
assert set(SHOWN) | set(CALLS) <= set(PHRASE)

OFF = 9.5                                 # 05's: a shift that takes a thing off the frame
TITLE_Y, TITLE_SIZE = 3.5, 44             # 03j's title
SEND_TIME = 1.5                           # 07j's frame swap

# c-d: the bonus board, as 15 leaves it with C D P O (the script's)
PICKS = ("CDP", "O")
FOURTH = "H"                              # e: the script's

# f-g: the value bar
V_TITLE = "Wild Card Value"               # the script's
V_SUBTITLE = "(Bonus Round)"              # the script's, at subtitle size
V_NAME = "Average Prize"                  # the script's
V_FULL_H = 4.5                            # the average prize's height: 07's FULL_H (5.0)
                                          # put its label 0.05 under f's subtitle
V_UNIT = V_FULL_H / BONUS["prize"]
NAME_GAP = 0.2

# h: the usage bars
U_TITLE = "Wild Usage Frequency"          # the script's
U_BARS = [("Actual", USAGE["actual"]), ("Model", USAGE["model"])]
U_CENTER = np.array([0.0, -0.7, 0])       # 12's B_CENTER
U_WIDTH, U_HEIGHT = 6.0, 4.8              # 12's height; narrower for two bars

# i-l: when to use it
W_TITLE = "When to Use Wild"              # the script's
ROUND_X = (-6.0, -2.0, 2.0, 6.0)
ROUND_Y = 2.35                            # the labels' baseline
ROUND_SIZE = 36                           # 08's T_TITLE_SIZE
WEDGE_H = 1.9                             # Round 1's four (0.82 wide each) within its 4-wide
                                          # column (2.8 put them 5.2 across, off the frame)
WEDGE_GAP = 0.1                           # between wedges in a row
WEDGE_TOP_GAP = 0.45                      # the labels' baseline to the wedges' tops
WHEN = {int(n): v for n, v in RULE["values"].items()}
assert [WHEN[n][0] for n in sorted(WHEN)] == [ROUNDS[n]["top_dollar"] for n in sorted(WHEN)], \
    "each round's first wedge is its Top Dollar"
assert sorted(WHEN) == [1, 2, 3, 4]
assert len(WHEN[2]) == len(WHEN[4]) == 1, "j-l bring up others only in Rounds 1 and 3"


def _upright(wheel, i):
    """The turn that stands wheel space i upright, rim at the top (10's)."""
    _, _, turn = wheel.pose()
    return (PI / 2 - wheel.space_angle(i) - turn + PI) % TAU - PI


def _wedge(r, value):
    """Round r's wheel space worth `value` (its Top Dollar, or the first space of that
    value), upright and WEDGE_H tall."""
    w = Wheel(round=r)
    i = TD_POS if value == ROUNDS[r]["top_dollar"] else LAYOUT.index(f"${value:,}")
    m = w.space(i).copy().rotate(_upright(w, i))
    return m.scale(WEDGE_H / m.height, scale_stroke=True)


def _title(text):
    return crisp_text(text, font_size=TITLE_SIZE, color=WHITE, weight=BOLD).move_to([0, TITLE_Y, 0])


class WildCard(WheelOfFortuneScene):
    """BEAT MAP
    wild        — a: on the WILD CARD; the board back, the card to the corner
    calls       — b: D, $1,000; C on the card, which poofs with its $500; $500
    bonus_board — c: off the left; the LIKE AND SUBSCRIBE board with C D P O in from the right
    blank       — d: a fourth consonant dash
    fill_h      — e: H into it
    value       — f: off the top; Wild Card Value, the Average Prize bar
    shrink      — g: lowered to 6.32%; $3,192
    usage       — h: off the left; Wild Usage Frequency, Actual and Model
    when        — i: off the left; When to Use Wild, Round 1-4
    top_dollar  — j: each round's Top Dollar wedge
    round1      — k: Round 1's others
    round3      — l: Round 3's others
    """

    def setup_scene(self):
        # on screen from the first frame: the scene follows a talking head
        v = self.view = ScoreboardView(BOARD_LINES, CATEGORY)
        v.board.show_letters(SHOWN)
        for s in SEATS:
            v.boxes.box(s).set_value(START[s])
            if s != SEAT:                       # yellow's turn
                v.boxes.box(s).set_opacity(WHEEL_DIM)
        self.wheel = Wheel(round=1)
        self.pointers = Pointers(self.wheel)
        self.wheel.show_at_top(self.wheel.top_for(WILD_POS, SEAT))
        self.rise = place_wheel(self.wheel, self.pointers)
        VGroup(self.wheel, self.pointers).shift(self.rise)
        P09._done(to_wheel_view(v))
        # landed on the WILD CARD, as a spin leaves it: the other seats' pointers and boxes,
        # the rest of the wheel dimmed and the space's border on (spin_dims at its end)
        for anim in spin_dims(self.wheel, self.pointers, WILD_POS, SEAT, 1.0, 1.0,
                              boxes=v.boxes):
            anim.begin()
            anim.finish()
        self.add(v, self.wheel, self.pointers)
        self.bubble = None

    # ── the beats' steps ──────────────────────────────────────────────────────────

    def _box(self):
        return self.view.boxes.box(SEAT)

    def _guess(self, text, *also, run_time, grow_time=None):
        """Yellow calls `text`: its bubble grows (02's), over the held wedge (09's)."""
        self.bubble = guess_bubble(self.view, text).set_z_index(WEDGE_Z + 1)
        self.play_bubble(self.bubble, *also, run_time=run_time, grow_time=grow_time)

    def _quick_score(self, letter, run_time):
        """QUICK SCORING (12's `_quick_score`): every tile of `letter` lit at once with ONE
        glock, shown P07.QUICK_STEP later with ONE thud, the bubble fading as they light, the
        box counting up VALUE a copy over the reveal."""
        box = self._box()
        to = box.counter.tracker.get_value() + VALUE * PHRASE.count(letter)
        reveal = self.view.board.reveal(letter, run_time, step=0, delay=P07.QUICK_STEP)
        self.sfx(GLOCK[0], gain=GLOCK[1])
        self.sfx(LETTER_THUD[0], at=reveal.show_times[0], gain=LETTER_THUD[1])
        self.play(reveal, bubble_out(self.bubble, 0, 0.5, reveal.run_time),
                  box.count_anim(to), run_time=reveal.run_time)
        box.end_count()
        self.bubble = None

    def _send_left(self, coming, run_time):
        """Everything on screen off the left as `coming` (built in place, then moved off the
        right) comes in from the right: config `play_send`'s move."""
        leaving = Group(*self.mobjects)
        self.add(coming)
        self.whoosh_sfx(run_time)
        self.play(leaving.animate.shift(OFF_LEFT), coming.animate.shift(OFF_LEFT),
                  run_time=run_time)
        self.remove(leaving, *leaving.submobjects)

    # a : the board back; the WILD CARD to the held spot (top left) as its $500 goes to the
    #     money-wedge spot (bottom left) (the user)
    def _setup_take(self):
        """09's `_setup_take` for the WILD CARD, both halves taken: the $500 from a wheel at
        the same pose without the card (scoreboard `take_wedge`, to the money-wedge spot),
        and the card alone (`_take_card`, to the held spot). Returns (card, its move, the
        $500, its move)."""
        w = self.wheel
        bare = Wheel(round=1, wild_card=False)
        c, _, turn = w.pose()
        c0 = bare.ring.get_center()
        bare.rotate(turn, about_point=c0)
        bare.scale(w.ring.width / bare.ring.width, about_point=c0, scale_stroke=True)
        bare.shift(c - c0)
        money, money_move = take_wedge(self.view, bare, WILD_POS)
        # the $500 stays on the wheel (a money wedge does: only a COPY goes to the corner,
        # as 01, 02c, 13), slipped in under the space's fills; only the card leaves
        first = min(w.fills.submobjects.index(f) for f in w._space_fills[WILD_POS])
        under = bare.space(WILD_POS).set_opacity(WHEEL_DIM)   # the wheel is dimmed
        for m in reversed(list(under)):
            w.fills.submobjects.insert(first, m)
        self.wild_space = w.space(WILD_POS)
        return (*self._take_card(), money, money_move)

    def _take_card(self):
        """(card, animation): a copy of the WILD CARD's card alone (its label's first piece),
        and take_wedge's move for it, turning upright and growing WEDGE_SCALE times, to the
        HELD spot by the board's top-left corner (09's `_take_held`; the user: the card
        comes off, not the whole wedge)."""
        v, w = self.view, self.wheel
        # over the $500's copy as they part, as it sat over its space on the wheel (the
        # user), and under a speech bubble (WEDGE_Z + 1), which draws over a held piece
        card = w.labels[WILD_POS][0].copy().set_z_index(WEDGE_Z + 0.5)
        _, _, turn = w.pose()
        angle = (PI / 2 - w.space_angle(WILD_POS) - turn + PI) % TAU - PI
        upright = card.copy().rotate(angle).scale(WEDGE_SCALE, scale_stroke=True)
        corner = v.wedge_spot(upright.width, upright.height)
        held = np.array([corner[0], v.full_board_top - upright.height / 2, 0])
        start, c0 = card.copy(), card.get_center()

        def step(m, a):
            m.become(start).rotate(angle * a).scale(interpolate(1, WEDGE_SCALE, a),
                                                     scale_stroke=True)
            m.move_to(interpolate(c0, held, a))
        return card, UpdateFromAlphaFunc(card, step)

    @subscene
    def wild(self):
        card, card_move, self.money, money_move = self._setup_take()
        P09._set_looks(self.wild_space, P09._looks(self.wild_space), 0)  # off as its copies lift
        self.play_return(self.view, self.wheel, self.pointers, self.rise, card_move,
                         money_move, run_time=1.0)
        self.view.set_wedge(card)
        self.remove(self.wheel, self.pointers)   # below the frame: gone for good
        self.wheel = self.pointers = self.rise = self.wild_space = None

    # b : D, two copies at $500; then C on the WILD CARD (the previous spin's $500, no spin):
    #     the card and the $500 poof as C's bubble grows (12n's exit) (the user: one beat)
    @subscene
    def calls(self):
        self._guess(CALLS[0], run_time=0.3)
        self._quick_score(CALLS[0], run_time=0.6)
        self.wait(0.5)
        wedge = self.view.drop_wedge()
        self.card_shape = wedge.copy()          # c brings the card back by the bonus board
        self.card_gap = self.view.box_gap       # its left edge from the frame's
        # 0.3 s, as D's: the same time from the bubble to the letters (the user)
        self.quick_whoosh_sfx(0.3)
        self._guess(CALLS[1], FadeOut(wedge), FadeOut(self.money), run_time=0.3)
        self.remove(wedge, self.money)
        self.money = None
        self._quick_score(CALLS[1], run_time=0.6)

    # c : everything off the left; 15's board, C D P O, in from the right
    def _setup_bonus_board(self):
        board = Board()
        board.show_puzzle(P15.PHRASE)              # before scaling: its letters scale too
        board.scale(BOARD_SCALE, scale_stroke=True)
        pill = CategoryPill(P15.CATEGORY)
        # 15a's equal gaps: the frame's top to the board, the pill to the boxes, the boxes
        # to the frame's bottom
        h = config.frame_y_radius
        gap = (2 * h - board.frame.height - P15.PILL_GAP - pill.height - BOX_H) / 3
        board.move_to([0, h - gap - board.frame.height / 2, 0])
        pill.next_to(board.frame, DOWN, buff=P15.PILL_GAP)
        self.box_y = -h + gap + BOX_H / 2
        self.bview = VGroup(board, pill)
        self.bview.board, self.bview.pill = board, pill
        given = LetterBox(*map(len, P15.GIVEN))
        given.move_to([-P15.BOX_EDGE + given.width / 2, self.box_y, 0])
        self.box = LetterBox(*map(len, PICKS))
        self.box.move_to([P15.BOX_EDGE - self.box.width / 2, self.box_y, 0])
        for box, letters in ((given, "".join(P15.GIVEN)), (self.box, "".join(PICKS))):
            for k, ch in enumerate(letters):
                self._put(box, k, ch)
        board.show_letters("".join(P15.GIVEN) + "".join(PICKS))   # those in the puzzle
        # the card held into the bonus round, by the board's top-left corner as in a-c (the
        # user)
        self.card = self.card_shape.copy()
        self.card.move_to([-config.frame_x_radius + self.card_gap + self.card.width / 2,
                           board.frame.get_top()[1] - self.card.height / 2, 0])
        self.card_shape = None
        self.coming = VGroup(self.bview, given, self.box, self.card)
        fits(self.coming, "c's board and boxes")
        self.coming.shift(-OFF_LEFT)

    def _put(self, box, k, ch):
        """`ch` in `box`'s slot k, its dash gone (15's `_fill`'s end state)."""
        new = box.letter(k, ch)
        new.char = ch
        box.letters[k] = new
        box.add(new)
        box.dashes[k].set_stroke(opacity=0)

    @subscene
    def bonus_board(self):
        self._setup_bonus_board()
        self._send_left(self.coming, run_time=SEND_TIME)
        self.view = None
        self.add(*self.coming.submobjects)
        self.coming = None

    # d : the box widens to the left (its right edge kept), a fourth consonant dash after P
    def _setup_blank(self):
        old = self.box
        self.wide = LetterBox(len(PICKS[0]) + 1, len(PICKS[1]))
        self.wide.move_to([P15.BOX_EDGE - self.wide.width / 2, self.box_y, 0])
        # old slot k to its new slot: the consonants keep theirs, the vowel moves up one
        self.slot_map = [k if k < len(PICKS[0]) else k + 1 for k in range(len(old.xs))]
        self.blank_k = len(PICKS[0])
        x_old, x_new = old.frame.get_x(), self.wide.frame.get_x()
        self.slides = [(old.letters[k], x_new + self.wide.xs[j] - (x_old + old.xs[k]))
                       for k, j in enumerate(self.slot_map)]
        self.wide.dashes[self.blank_k].set_stroke(opacity=0)

    @subscene
    def blank(self):
        self._setup_blank()
        old, wide = self.box, self.wide
        dash = wide.dashes[self.blank_k]
        self.sfx(PING[0], at=0.3, gain=PING[1])
        self.quick_whoosh_sfx(0.8)              # the card spent: its poof (12n's)
        self.play(Transform(old.frame, wide.frame),
                  *[l.animate.shift(RIGHT * dx) for l, dx in self.slides],
                  dash.animate(rate_func=squish_rate_func(smooth, 0.4, 1)).set_stroke(opacity=1),
                  FadeOut(self.card), run_time=0.8)
        self.remove(self.card)
        self.card = None
        # the wide box takes over: its frame and dashes, the letters that slid
        for k, j in enumerate(self.slot_map):
            l = old.letters[k]
            old.remove(l)
            wide.letters[j] = l
            wide.add(l)
            wide.dashes[j].set_stroke(opacity=0)
        self.remove(old)
        self.add(wide)
        self.box, self.wide = wide, None

    # e : H into the blank (15's fill)
    @subscene
    def fill_h(self):
        assert FOURTH not in P15.PHRASE        # no tiles to show
        P15.BonusLetters._fill(self, self.box, FOURTH, run_time=0.6)

    # f : off the top; up from the bottom, the title and the Average Prize bar (07j's)
    def _setup_value(self):
        ev, prize = BONUS["ev"], BONUS["prize"]
        self.v_col = get_stacked_column([ev, prize - ev], [P07.BAR_COLOR] * 2, width=P07.J_W,
                                        unit=V_UNIT, gap=P07.TIER_GAP,
                                        opacities=[1, P07.FADED]).shift([0, P07.BAR_BASE, 0])
        self.v_cover = column_cover(self.v_col)
        self.v_title = _title(V_TITLE)
        self.v_sub = crisp_text(V_SUBTITLE, font_size=P15.SUBTITLE_SIZE, color=WHITE) \
            .next_to(self.v_title, DOWN, buff=P15.SUBTITLE_GAP)
        self.v_top = P07._money_label(P07._dollars(prize)).next_to(self.v_cover, UP, buff=0.2)
        self.v_name = P12._name(V_NAME).next_to(self.v_cover, DOWN, buff=NAME_GAP)
        self.v_ev = P07.VowelCost._side_label(self, self.v_col, 0, P07._dollars(ev))
        fits(VGroup(self.v_title, self.v_sub, self.v_top, self.v_cover, self.v_name, self.v_ev),
             "g-h's bar and labels")
        assert self.v_top.get_top()[1] < self.v_sub.get_bottom()[1] - 0.2, "f's label meets the subtitle"
        self.v_new = VGroup(self.v_title, self.v_sub, self.v_cover, self.v_top,
                            self.v_name).shift(DOWN * OFF)

    @subscene
    def value(self):
        self._setup_value()
        leaving = Group(*self.mobjects)
        self.whoosh_sfx(1.5)
        self.play(leaving.animate.shift(UP * OFF), self.v_new.animate.shift(UP * OFF),
                  run_time=1.5)
        self.remove(leaving, *leaving.submobjects)
        self.bview = self.box = self.v_new = None
        self.add(self.v_col)                    # under the cover until it is lowered
        self.bring_to_front(self.v_cover)

    # g : lowered to the EV's part, the rest faded; $3,192 beside it (07k-k's)
    @subscene
    def shrink(self):
        name, gain, _ = BAR_DOWN
        self.sfx(name, gain=gain)
        self.play(lower_cover(self.v_col, self.v_cover, 0),
                  FadeIn(self.v_ev, rate_func=squish_rate_func(smooth, 0.4, 1)), run_time=0.85)

    # h : off the left; from the right, the title and Actual and Model growing (12's)
    def _setup_usage(self):
        self.u_title = _title(U_TITLE)
        self.chart = get_bar_chart(U_BARS, center=U_CENTER, width=U_WIDTH, height=U_HEIGHT,
                                   y_max=100, bar_color=LIGHT_BLUE, ink_color=WHITE,
                                   label_factory=P12._name, x_axis=True)
        self.pcts = [crisp_text(f"{v:.1f}%", font_size=P12.MONEY_LABEL_SIZE, color=WHITE)
                     .next_to(bar, UP, buff=P12.PCT_GAP)
                     for bar, (_, v) in zip(self.chart.bars, U_BARS)]
        fits(VGroup(self.u_title, self.chart, *self.pcts), "h's chart")
        assert max(p.get_top()[1] for p in self.pcts) < self.u_title.get_bottom()[1] - 0.2, \
            "a % meets the title"
        self.coming = VGroup(self.u_title, self.chart.x_axis, *self.chart.labels).shift(-OFF_LEFT)

    @subscene
    def usage(self):
        self._setup_usage()
        self._send_left(self.coming, run_time=SEND_TIME)
        self.add(*self.coming.submobjects)
        self.coming = None
        self.v_col = self.v_cover = None
        late = squish_rate_func(smooth, 0.4, 1)
        self.bars_up_sfx(0)                      # one sound for the bars (12's)
        grow_bars(self, list(self.chart.bars), 1.2, lag=0.3,
                  extra=[FadeIn(p, rate_func=late) for p in self.pcts])

    # i : off the left; from the right, the title and the four rounds across
    def _setup_when(self):
        self.w_title = _title(W_TITLE)
        self.rounds = VGroup(*[crisp_text(f"Round {n}", font_size=ROUND_SIZE, color=WHITE,
                                          baseline_at=(x, ROUND_Y))
                               for n, x in zip(sorted(WHEN), ROUND_X)])
        # the labels and wedges lowered together, so the title to the labels is as far as
        # the wedges to the frame's bottom (the user)
        top = self.rounds.get_top()[1]
        bottom = ROUND_Y - WEDGE_TOP_GAP - WEDGE_H
        s = (self.w_title.get_bottom()[1] - top - bottom - config.frame_y_radius) / 2
        self.rounds.shift(UP * s)
        self.round_y = ROUND_Y + s
        fits(VGroup(self.w_title, self.rounds), "i's title and rounds")
        assert self.rounds.get_top()[1] < self.w_title.get_bottom()[1] - 0.2, "a round meets the title"
        self.coming = VGroup(self.w_title, self.rounds).shift(-OFF_LEFT)

    @subscene
    def when(self):
        self._setup_when()
        self._send_left(self.coming, run_time=SEND_TIME)
        self.add(*self.coming.submobjects)
        self.coming = self.chart = self.pcts = self.u_title = None
        self.rows = {n: [] for n in WHEN}       # the wedges up so far, round by round

    # j-k : wedges up from the bottom into their rows, a row re-centring as they join it
    def _slots(self, n, count):
        """Round n's row of `count` wedges, centred under its label: the wedges' centres."""
        w = _wedge(n, WHEN[n][0]).width
        pitch = w + WEDGE_GAP
        x0 = ROUND_X[n - 1] - (count - 1) * pitch / 2
        y = self.round_y - WEDGE_TOP_GAP - WEDGE_H / 2
        return [np.array([x0 + k * pitch, y, 0]) for k in range(count)]

    def _wedges_up(self, adds, run_time):
        """`adds` {round: values} up from below the frame into their rows, a lag between
        them, each row's earlier wedges sliding over to make room; one quick whoosh."""
        rises, slides = [], []
        for n, values in adds.items():
            row = self.rows[n]
            spots = self._slots(n, len(row) + len(values))
            for m, at in zip(row, spots):
                if not np.allclose(m.get_center(), at):
                    slides.append(m.animate.move_to(at))
            ends = VGroup(*[m.copy().move_to(at) for m, at in zip(row, spots)])
            for v, at in zip(values, spots[len(row):]):
                m = _wedge(n, v).move_to(at)
                ends.add(m.copy())
                end = m.get_center()
                m.shift(DOWN * (m.get_top()[1] + config.frame_y_radius))
                rises.append(m.animate.move_to(end))
                row.append(m)
            fits(ends, f"round {n}'s row")
            assert ends.get_top()[1] < self.rounds[n - 1].get_bottom()[1], f"round {n}'s row meets its label"
            assert ends.width / 2 < (ROUND_X[1] - ROUND_X[0]) / 2 - 0.15, \
                f"round {n}'s row runs into the next column"
        self.quick_whoosh_sfx(run_time)
        self.play(*slides, LaggedStart(*rises, lag_ratio=0.15), run_time=run_time)

    @subscene
    def top_dollar(self):
        self._wedges_up({n: WHEN[n][:1] for n in sorted(WHEN)}, run_time=1.0)

    @subscene
    def round1(self):
        self._wedges_up({1: WHEN[1][1:]}, run_time=1.0)

    @subscene
    def round3(self):
        self._wedges_up({3: WHEN[3][1:]}, run_time=1.0)
