"""Scene 09: the prize wedge. Yellow spins PRIZE and picks it up, solves BALLPARK AND
SIGNIFICANT FIGURES, and the prize values' histogram comes up; then, back to one consonant,
the vowels bought and the answer called, as you would with the prize in hand; then back
again, the PRIZE on the wheel, and 08's table with the prize still out there.

  a puzzle    — on screen from the first frame (it follows talking head THF): the wheel
                view, the board all but P, K, F and G, SAME NAME, yellow's turn
  b spin      — yellow spins straight to PRIZE (no extra turn); the wheel goes down, the
                board comes back, and the PRIZE leaves the wheel for the HELD spot by the
                board's top-left corner, the purple $500 under it showing
  c solve     — yellow's bubble with the answer (over the held PRIZE); the rest of the
                letters show; the PRIZE flies into yellow's box, which counts up $9,000
  d prizes    — the view to the left half, and Prize Values growing on the right while it
                still moves (one play)
  e undo      — the histogram off the right, the view back, the board back to the model's
                first consonant (T), and in the same move the PRIZE back out of the box to
                its held spot, the box counting back down (the rewind undoes c's banking)
  f vowels    — the model's three vowels in order, E, A, I, as 07's QUICK FILLS: each
                letter's tiles at once, one glock, one thud, yellow's box down $250 each
  g answer    — yellow's bubble with the answer, and no more
  h solve_again — as c (the user, 2026-11-13): the tada as the rest of the letters show, the
                bubble fading; the PRIZE into yellow's box, which counts up $9,000
  i undo_prize — in one move (the script's "while"): the whole board back to T and yellow's
                money before the vowels, the wheel view, and the PRIZE out of yellow's box
                and back onto its space
  j table     — the wheel off the bottom; the view (board, boxes, pill) shrinks to the
                left; 08's table, titled (Prize on Wheel), in from the right meanwhile

NUMBERS: all from assets/prize_wedge_cache.json (assets/prize_wedge_data.py):
  the histogram (d)  — prizes.ipynb's prize-wedge prizes aired 2021-10-31 to 2026-10-20: 197
                       priced, in $500 bands (mean $8,876, median $8,305: not on screen)
  T, then E A I (e-h) — the model's first consonant, then its likeliest vowel each time
                       (next_letter.PatternRates, as 05 and 07)
  $6,400 / $10,032 / $13,025 (i) — regular.ipynb's spin-or-solve thresholds, Round 1, a $9,000
                       prize on the wheel, the Win % model
  $250 a vowel       — 02's VOWEL_COST, the script's
FLAGGED: yellow's $2,500 at the start is a stand-in (no figure was given), so the vowels
have something to come out of.

REUSE MAP
  board, boxes, pill   — assets/scoreboard.py `ScoreboardView` (08finish_game.py:189),
                         yellow's turn by its boxes' WHEEL_DIM (08's setup)
  wheel view (a, h)    — scoreboard `place_wheel` + `to_wheel_view` (08c,
                         08finish_game.py:210-226): on from frame 0 in a; in h its move a
                         step a frame (_view_to), so the undo's letters can hide during it
  spin (b)             — config `play_spin` in place, as 08d (08finish_game.py:233)
  pick-up (b)          — config `play_return` with scoreboard `take_wedge`, as 02c
                         (02rules.py:265-270), its end moved to the held spot (_take_held);
                         the $500 slipped in under the PRIZE's fills from a wheel at the same
                         pose, as 08g's MDW (08finish_game.py:289-308)
  bubbles (c, g)       — scoreboard `guess_bubble` + config `play_bubble` (02rules.py:272-276),
                         drawn over the held wedge
  solve (c)            — config `play_solve` with `turn_undim` and the bubble's FadeOut
                         (02rules.py:470-473)
  vowels (f)           — 02's `_quick` (02rules.py:446-454), the box counting down
  view moves (d, e, i) — the view scaled about its core, as `to_wheel_view` (scoreboard.py:267),
                         a step a frame (_view_to); d with MOVE (config `move_sfx`)
  histogram (d)        — bpkfigures.histogram `get_histogram`, LIGHT_BLUE (charts are light
                         blue), its bars up with bar_graph `grow_bars` (late, its rate_func)
                         and BAR_UP, as 06 (06vowels_consonants.py:497-499); dollar labels
                         written here at the bands' edges, MONEY_LABEL_SIZE white
  title (d)            — 07j's look: crisp_text 44 bold white at y 3.5 (08finish_game.py:406)
  histogram off (e)    — a shift off the right with quick_whoosh_sfx (one element going off)
  undo (e, h)          — 07n's: the letters hidden one after another, each with the letter
                         thud (07vowel_cost.py:984-1010)
  PRIZE home (h)       — take_wedge's move run backwards, landing where the space ends up;
                         under h's one whoosh
  table (i)            — 08q's rows on bpkfigures.table `row_stripes`, the cutoffs
                         CrispCounters, and its title as 08's `_title_line` at 08's
                         T_TITLE_SIZE, 08's constants read from its module; the wheel off as
                         config `play_return` moves it; one whoosh

SETTLED (the user, 2026-11-09): the prize's worth is NOT added to the box; g is the bubble
only; h's undo and the PRIZE going back are one move; i's title is 08's with (Prize on
Wheel), and its board is 09's; b spins straight to the PRIZE; a held wedge sits by the
board's top-left corner, a bubble over it; d's bars start during the move; f is quick
fills; h's bubble fades at its usual rate; i: the wheel off the bottom, the view (boxes
too) shrinks to the left, the table in from the right; the table title smaller (36).

FLAGGED (choices the script and the user did not settle):
  - yellow is the player; its $2,500 is a stand-in
  - the board's lines are board.layout's own split; the bubble's are BALLPARK AND /
    SIGNIFICANT FIGURES
  - b's spin starts from rest with space SPIN_FROM at the top
  - d: the view at half size, centred in the left half; no y axis; $5K-$20K labels
  - e and h: the letters go in reverse order of first appearance; yellow's turn comes back
    (the others' boxes dim again); in h yellow's box counts back up to $2,500
  - b adds the wheel going down, the board back and the $500 under the PRIZE; e adds the
    histogram off the right, the view back
  - c's flight into the box and e's back out: a quick whoosh each; c's count: the register
  - i: the scene ends with the table up (scene 10 has no animation yet)

Render:  render 09b --fast
"""
from pathlib import Path
import importlib.util
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from bpkfigures.bar_graph import grow_bars
from bpkfigures.histogram import get_histogram
from bpkfigures.style import CrispCounter
from bpkfigures.table import row_stripes
from assets.board import FRAME_WIDTH
from assets.scoreboard import (bubble_fade, ScoreboardView, CategoryPill, guess_bubble, bubble_out,
                               place_wheel, to_wheel_view, take_wedge, turn_undim,
                               pass_turn, SEATS, WHEEL_DIM, POINTER_DIM, WEDGE_Z,
                               VIEW_SCALE, WEDGE_SCALE)
from assets.tiles import fits
from assets.wheel import Wheel, Pointers, PRIZE_POS
from assets.prize_wedge_data import load

# scene 08's module, for its table's layout (loaded by path, as 08 loads 05's)
_spec = importlib.util.spec_from_file_location(
    "finish_game_08", Path(__file__).resolve().parent / "08finish_game.py")
P08 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P08)

DATA = load()
LETTERS = DATA["letters"]
PRIZES = DATA["prizes"]
WIN = DATA["win"]

PHRASE = LETTERS["puzzle"]              # the script's BALLPARK AND SIGNIFICANT FIGURES
CATEGORY = LETTERS["category"]          # SAME NAME
ANSWER = "BALLPARK AND\nSIGNIFICANT FIGURES"
HIDDEN_A = "PKFG"                       # a: everything filled in but these
FIRST = LETTERS["consonant"]["pick"]    # the model's first consonant (T)
VOWELS = [s["pick"] for s in LETTERS["vowels"]]   # its three vowels, in order (E, A, I)
assert all(s["hit"] for s in [LETTERS["consonant"], *LETTERS["vowels"]])
SEAT = "yellow"
START_MONEY = 2500                      # FLAGGED: a stand-in
PRIZE = DATA["prize"]                   # c: the $9,000 banked (the user's 9k; regular.ipynb's
                                        # SOS_PRIZES, the same prize i's cutoffs assume)
BANK_SHRINK = 0.8                       # c: the PRIZE's height at the box, of the box's
VOWEL_COST = 250                        # 02's, the script's
QUICK_STEP = 0.35                       # f: a quick fill's lit-to-shown (07's, 01b's)
SPIN_FROM = 6                           # at the top before b's spin (08's)
SPIN_PEAK = 2.0                         # 02's

OFF = 9.5                               # 05's: a shift that takes a thing off the frame
TITLE_Y, TITLE_SIZE = 3.5, 44           # 03j's title

# d: the view in the left half, the histogram in the right
VIEW_D = 0.5
VIEW_D_CENTER = np.array([-4.0, 0.0, 0])
HIST_CENTER = np.array([4.0, -0.3, 0])  # the bars' and axis's centre
HIST_W, HIST_H = 6.6, 5.0
HIST_TOP_BAND = 40                      # bands 0 to 39: $0 to $20,000
HIST_TICKS = (5000, 10000, 15000, 20000)
MONEY_LABEL_SIZE = 28                   # 07's
P_TITLE = "Prize Values"                # the script's
T_SUFFIX = "(Prize on Wheel)"           # i: 08's title, this parenthetical (the user)
TABLE_VIEW_CENTER = np.array([-4.0, 0.0, 0])   # i: the shrunk view's core, left of the table

_dollars = "${:,.0f}".format            # a str method, which pickles (07's)


def _done(builder):
    """Apply an `.animate` builder's change at once (no play): what a scene on screen from
    its first frame needs from a move another scene plays."""
    anim = builder.build()
    anim.begin()
    anim.finish()


def _looks(mob):
    """Every piece of `mob`'s (fill, stroke, background stroke) opacity, to put back with
    _set_looks. set_opacity leaves a background stroke alone, and a wheel label's black
    outline is one: hidden by set_opacity, the PRIZE's label left its outline drawn over
    the $500 (h, 2026-11-09)."""
    return [(m.get_fill_opacity(), m.get_stroke_opacity(),
             m.get_stroke_opacity(background=True)) for m in mob.family_members_with_points()]


def _set_looks(mob, looks, f=1.0):
    """`mob`'s pieces to `looks` (from _looks of it or of a copy of it), each times `f`:
    f = 0 hides it completely, outline and all."""
    for m, (fill, stroke, back) in zip(mob.family_members_with_points(), looks):
        m.set_fill(opacity=fill * f)
        m.set_stroke(opacity=stroke * f)
        m.set_stroke(opacity=back * f, background=True)


class PrizeWedge(WheelOfFortuneScene):
    """BEAT MAP
    puzzle     — on from the first frame: the wheel view, all but P K F G, yellow's turn
    spin       — yellow spins PRIZE; the board back, the PRIZE to the corner
    solve      — yellow's answer bubble; the rest of the letters
    prizes     — the view left; Prize Values on the right
    undo       — the histogram off, the view back, the board back to T
    vowels     — E, A, I bought and shown
    answer     — yellow's answer bubble
    solve_again — the rest of the letters with the tada; the PRIZE into the box, +$9,000
    undo_prize — in one move: the whole board back to T, the wheel view, the PRIZE out of
                 the box back onto the wheel
    table      — off the top; the cutoffs with the prize on the wheel
    """

    def setup_scene(self):
        # on screen from the first frame: the scene follows a talking head
        self.view = ScoreboardView(PHRASE, CATEGORY)
        self.view.board.show_letters("".join(sorted(set(PHRASE.replace(" ", ""))
                                                    - set(HIDDEN_A))))
        self.view.boxes.box(SEAT).set_value(START_MONEY)
        for s in SEATS:                         # yellow's turn
            if s != SEAT:
                self.view.boxes.box(s).set_opacity(WHEEL_DIM)
        self.wheel = Wheel(prize=True)
        self.pointers = Pointers(self.wheel)
        self.wheel.show_at_top(SPIN_FROM)
        self.rise = place_wheel(self.wheel, self.pointers)
        VGroup(self.wheel, self.pointers).shift(self.rise)
        for s in SEATS:
            if s != SEAT:
                self.pointers.of(s).set_opacity(POINTER_DIM)
        _done(to_wheel_view(self.view))
        self.add(self.view, self.wheel, self.pointers)
        self.bubble = None

    # ── the beats' steps ──────────────────────────────────────────────────────────

    def _guess(self, text, *also, run_time, grow_time=None):
        """Yellow calls `text` (a letter or a whole solve): its bubble grows (02's)."""
        # over the held wedge, which sits where a bubble grows (the user, 2026-11-09)
        self.bubble = guess_bubble(self.view, text).set_z_index(WEDGE_Z + 1)
        self.play_bubble(self.bubble, *also, run_time=run_time, grow_time=grow_time)

    def _show(self, letter, run_time=None):
        """`letter`'s tiles light and show, the bubble fading as the first lights (02's
        _score, no money: a vowel)."""
        reveal = self.view.board.reveal(letter, run_time)
        for t in reveal.light_times:
            self.sfx(GLOCK[0], at=t, gain=GLOCK[1])
        for t in reveal.show_times:
            self.sfx("thud", at=t, gain=-18)
        self.play(reveal, bubble_out(self.bubble, reveal.light_times[0], 0.5, reveal.run_time),
                  run_time=reveal.run_time)
        self.bubble = None

    def _solve(self):
        """The rest of the letters (02y's), the bubble fading and the others' boxes back."""
        self.play_solve(self.view.board, step=0.1,
                        also=[turn_undim(self.view.boxes, SEAT), bubble_fade(self.bubble)])
        self.bubble = None

    def _undo(self, keep, run_time, each, *also):
        """The board back to only `keep`'s letters, one letter after another across
        `run_time` (each hiding over `each` seconds) with the letter thud: 07n's undo.
        The letters go in reverse order of first appearance."""
        b = self.view.board
        order = []
        for _, _, ch in b.puzzle:
            if ch.isalpha() and ch not in order and ch not in keep:
                order.append(ch)
        shown = {ch for (r, c, ch) in b.puzzle if (r, c) in b._shown}
        undone = [l for l in reversed(order) if l in shown]
        starts = [k * (run_time - each) / max(1, len(undone) - 1) for k in range(len(undone))]
        glyphs = [[b.letters[r, c] for r, c, ch in b.puzzle if ch == l] for l in undone]
        for r, c, ch in b.puzzle:
            if ch in undone:
                b._shown.discard((r, c))

        def hide(_, a):
            t = a * run_time
            for gs, t0 in zip(glyphs, starts):
                for g in gs:
                    g.set_opacity(1 - np.clip((t - t0) / each, 0, 1))
        for t0 in starts:
            self.sfx(LETTER_THUD[0], at=t0, gain=LETTER_THUD[1])
        self.play(UpdateFromAlphaFunc(b, hide), *also, run_time=run_time)

    # a : the wheel view as it stands; nothing moves (the scene starts on it)
    @subscene
    def puzzle(self):
        pass

    # b : yellow spins PRIZE; the board back and the PRIZE to the corner, the $500 under it
    def _setup_take(self):
        w = self.wheel
        # the space with the PRIZE taken, from a wheel at the same pose, slipped in under
        # the PRIZE's fills (08g's)
        bare = Wheel(prize=False)
        c, _, turn = w.pose()
        c0 = bare.ring.get_center()
        bare.rotate(turn, about_point=c0)
        # the scale ring to ring, both turned alike: a ring's width (its curves' control
        # points) changes as it turns, so a turned ring against an unturned one -- and
        # pose()'s own scale -- read 0.825 for a wheel scaled 0.8, and the $500 came out 3%
        # too big, into the ring (measured 2026-11-09)
        k = w.ring.width / bare.ring.width
        bare.scale(k, about_point=c0, scale_stroke=True)
        bare.shift(c - c0)
        first = min(w.fills.submobjects.index(f) for f in w._space_fills[PRIZE_POS])
        self.under = bare.space(PRIZE_POS).set_opacity(WHEEL_DIM)   # the wheel is dimmed
        for m in reversed(list(self.under)):
            w.fills.submobjects.insert(first, m)
        self.prize_space = w.space(PRIZE_POS)
        return self._take_held(PRIZE_POS)

    def _take_held(self, i):
        """take_wedge's move, ending at the HELD spot instead of the corner: a held wedge
        sits by the board's top-left corner (the user, 2026-11-09), its left edge where the
        corner wedge's is and its top level with the board's."""
        v, w = self.view, self.wheel
        wedge, move = take_wedge(v, w, i)
        _, _, turn = w.pose()
        angle = (PI / 2 - w.space_angle(i) - turn + PI) % TAU - PI
        upright = wedge.copy().rotate(angle).scale(WEDGE_SCALE, scale_stroke=True)
        corner = v.wedge_spot(upright.width, upright.height)
        held = np.array([corner[0], v.full_board_top - upright.height / 2, 0])
        to_corner = move.update_function

        def step(m, a):
            to_corner(m, a)
            m.shift((held - corner) * a)
        return wedge, UpdateFromAlphaFunc(wedge, step)

    @subscene
    def spin(self):
        # straight to the PRIZE, no extra turn (the user)
        self.play_spin(self.view, self.wheel, self.pointers, self.rise, PRIZE_POS, SEAT,
                       spin_time=2.0, settle=0.8, peak=SPIN_PEAK, in_place=True, turns=0)
        wedge, move = self._setup_take()
        self.prize_looks = _looks(self.prize_space)
        _set_looks(self.prize_space, self.prize_looks, 0)   # off the wheel as its copy lifts
        self.play_return(self.view, self.wheel, self.pointers, self.rise, move, run_time=1.0)
        self.view.set_wedge(wedge)

    # c : yellow solves; the PRIZE into yellow's box, which goes up by the prize (the user)
    def _bank_flight(self, wedge, into):
        """The PRIZE between its held spot and yellow's box: shrinking into the box and
        fading at the end (`into`), or the same run backwards out of it. Both ends are
        read from the view each frame, so the view can move meanwhile (e)."""
        v = self.view
        box = v.boxes.box(SEAT)
        held = self.held_shape                 # at its held spot, the view at full size
        looks = _looks(held)
        s = BANK_SHRINK * box.rect.height / held.height

        def step(m, a):
            t = a if into else 1 - a
            k = v.board.frame.width / self.full_board_w     # the view's size now
            at_held = v.core().get_center() + (held.get_center() - self.full_core) * k
            m.become(held).scale(k * interpolate(1, s, t), scale_stroke=True)
            m.move_to(interpolate(at_held, box.get_center(), t))
            _set_looks(m, looks, 1 - np.clip((t - 0.75) / 0.25, 0, 1))
        return UpdateFromAlphaFunc(wedge, step)

    @subscene
    def solve(self):
        self._guess(ANSWER, run_time=0.3)
        self._solve()
        box = self.view.boxes.box(SEAT)
        self.prize_wedge = self.view.drop_wedge()
        self.held_shape = self.prize_wedge.copy()       # for e, which takes it back out
        self.full_core = self.view.core().get_center()
        self.full_board_w = self.view.board.frame.width
        self.quick_whoosh_sfx(0.8)
        self.play(self._bank_flight(self.prize_wedge, into=True), run_time=0.8)
        self.remove(self.prize_wedge)
        self.sfx(REGISTER[0], gain=REGISTER[1])
        self.play(box.count_anim(START_MONEY + PRIZE), run_time=0.8)
        box.end_count()

    # d : the view to the left half; Prize Values on the right
    def _setup_prizes(self):
        bands = {lo // PRIZES["bin"]: n for lo, n in PRIZES["bands"].items()}
        assert max(bands) < HIST_TOP_BAND
        self.hist = get_histogram(None, counts=bands, min_val=0, max_val=HIST_TOP_BAND - 1,
                                  center=HIST_CENTER, width=HIST_W, height=HIST_H,
                                  bar_color=LIGHT_BLUE, ink_color=WHITE,
                                  x_tick_step=10 ** 9, bar_ratio=0.85)
        self.hist.remove(self.hist.x_labels)     # its own "0" (band 0): the $ labels below
        left = self.hist.x_axis.get_left()[0]
        band_w = HIST_W / HIST_TOP_BAND
        y = self.hist.x_axis.get_y() - 0.35
        ticks = VGroup(*[crisp_text(f"${d // 1000}K", font_size=MONEY_LABEL_SIZE, color=WHITE)
                         .move_to([left + d / PRIZES["bin"] * band_w, y, 0]) for d in HIST_TICKS])
        self.p_title = crisp_text(P_TITLE, font_size=TITLE_SIZE, color=WHITE,
                                  weight=BOLD).move_to([HIST_CENTER[0], TITLE_Y, 0])
        self.hist.add(ticks)
        self.hist_rest = VGroup(self.hist.x_axis, ticks, self.p_title)
        fits(VGroup(self.hist, self.p_title), "d's histogram")
        self.hist_rest.set_opacity(0)

    def _view_to(self, scale, center, rate_func=smooth):
        """The view scaled about its core and its core moved to `center` (an animation),
        a step each frame: an `.animate` would put back every opacity in the view, so the
        undo's letters (e) could not hide as it moves."""
        v = self.view
        c0 = v.core().get_center()
        done = [1.0]

        def step(_, a):
            s = interpolate(1, scale, a)
            c = v.core().get_center()
            v.scale(s / done[0], about_point=c, scale_stroke=True)
            v.shift(interpolate(c0, center, a) - c)
            done[0] = s
        return UpdateFromAlphaFunc(v, step, rate_func=rate_func)

    @subscene
    def prizes(self):
        # one play: the view moves over its first MOVE_SHARE, the bars grow from BARS_FROM
        # (the user: the graph starts while the board is still moving)
        self._setup_prizes()
        self.view_home = self.view.core().get_center()
        run_time, move_share, bars_from = 1.6, 0.6, 0.35
        self.move_sfx(run_time * move_share)
        self.sfx(BAR_UP[0][0], at=run_time * bars_from, gain=BAR_UP[0][1])
        self.add(self.hist, self.p_title)
        late = squish_rate_func(smooth, bars_from, 1)
        grow_bars(self, self.hist.bars, run_time, lag=0.02, rate_func=late,
                  extra=[self._view_to(VIEW_D, VIEW_D_CENTER,
                                       squish_rate_func(smooth, 0, move_share)),
                         self.hist_rest.animate(rate_func=late).set_opacity(1)])

    # e : in one move (the user): the histogram off the right, the view back, the board
    #     back to T, and c's banking undone with it, the PRIZE out of the box to its held
    #     spot and the box counting down, so f-h have it in hand
    @subscene
    def undo(self):
        gone = VGroup(self.hist, self.p_title)
        box = self.view.boxes.box(SEAT)
        self.quick_whoosh_sfx(1.4)
        self._undo(FIRST, 1.4, 0.15, gone.animate.shift(RIGHT * OFF),
                   self._view_to(1 / VIEW_D, self.view_home),
                   pass_turn(self.view.boxes, SEAT),
                   self._bank_flight(self.prize_wedge, into=False),
                   box.count_anim(START_MONEY, follow=True))
        box.end_count()
        self.remove(gone)                        # off the frame: gone for good
        self.hist = self.p_title = self.hist_rest = None
        self.view.set_wedge(self.prize_wedge)
        self.prize_wedge = self.held_shape = None

    # f : yellow buys the model's three vowels, in order, as quick fills (the user)
    def _quick(self, letter, run_time):
        """A QUICK FILL as 07's `_reveal` (07vowel_cost.py:881-890): every tile of `letter`
        lit at once with ONE glock, every letter shown at once QUICK_STEP later with ONE
        thud (the user: each letter all at the same time, with the sound); yellow's box
        counting down by the vowel's cost meanwhile. `run_time` scales the whole."""
        reveal = self.view.board.reveal(letter, run_time, step=0, delay=QUICK_STEP)
        self.sfx(GLOCK[0], gain=GLOCK[1])
        self.sfx(LETTER_THUD[0], at=reveal.show_times[0], gain=LETTER_THUD[1])
        box = self.view.boxes.box(SEAT)
        to = box.counter.tracker.get_value() - VOWEL_COST
        self.play(reveal, box.count_anim(to), run_time=reveal.run_time)
        box.end_count()

    @subscene
    def vowels(self):
        self._quick(VOWELS[0], run_time=0.35)
        self._quick(VOWELS[1], run_time=0.35)
        self._quick(VOWELS[2], run_time=0.35)

    # g : yellow's bubble with the answer, and no more (the user, 2026-11-09)
    @subscene
    def answer(self):
        self._guess(ANSWER, run_time=0.3)

    # h : yellow solves, as c: the tada as the rest of the letters show, and the PRIZE into
    #     yellow's box, which goes up by the prize (the user, 2026-11-13)
    def _bank_prize(self, *, flight_run_time, count_run_time):
        """c's banking: the held PRIZE into yellow's box over `flight_run_time` with the quick
        whoosh, then the box up by the prize over `count_run_time` with the register. Keeps
        the held shape for i, which takes it back out."""
        self.prize_wedge = self.view.drop_wedge()
        self.held_shape = self.prize_wedge.copy()
        self.full_core = self.view.core().get_center()
        self.full_board_w = self.view.board.frame.width
        self.quick_whoosh_sfx(flight_run_time)
        self.play(self._bank_flight(self.prize_wedge, into=True), run_time=flight_run_time)
        self.remove(self.prize_wedge)
        self.prize_wedge = None
        box = self.view.boxes.box(SEAT)
        self.sfx(REGISTER[0], gain=REGISTER[1])
        self.play(box.count_anim(box.counter.tracker.get_value() + PRIZE), run_time=count_run_time)
        box.end_count()

    @subscene
    def solve_again(self):
        # the tada as the rest of the letters show (the bubble fading, the others' boxes back)
        self._solve()
        # the PRIZE into yellow's box, which goes up by $9,000
        self._bank_prize(flight_run_time=0.8, count_run_time=0.8)

    # i : all in one move (the script's "while"): the whole board back to T and yellow's
    #     money, the wheel view, and the PRIZE out of yellow's box back onto its space
    def _to_wheel_view(self):
        """scoreboard.to_wheel_view's move, a step each frame (_view_to), so the undo's
        letters can hide during it."""
        v = self.view
        core = v.core()
        v.full_center = core.get_center()
        y = config.frame_y_radius - v.box_gap * VIEW_SCALE - core.height * VIEW_SCALE / 2
        return self._view_to(VIEW_SCALE, UP * y)

    def _out_of_box(self):
        """The PRIZE as h left it in yellow's box: the held shape at the box's size there,
        hidden (`_home(from_box=True)` fades it in)."""
        box = self.view.boxes.box(SEAT)
        wedge = self.held_shape.copy()
        wedge.scale(BANK_SHRINK * box.rect.height / wedge.height, scale_stroke=True)
        wedge.move_to(box.get_center())
        _set_looks(wedge, _looks(self.held_shape), 0)
        return wedge

    def _home(self, wedge, by, from_box=False):
        """The PRIZE's flight from where `wedge` is to its space on the wheel, the wheel
        moving `by` meanwhile: take_wedge's move run backwards, landing where the space
        ends up. `from_box`: it starts in yellow's box, read each frame as the view moves,
        and fades in over the first quarter (c's banking run backwards, as e)."""
        w = self.wheel
        target = self.prize_space.copy().set_z_index(WEDGE_Z).shift(by)
        _set_looks(target, self.prize_looks)    # as it looked on the wheel, outline and all
        _, _, turn = w.pose()
        angle = (PI / 2 - w.space_angle(PRIZE_POS) - turn + PI) % TAU - PI
        k = wedge.width / target.copy().rotate(angle).width
        start, end = wedge.get_center(), target.get_center()
        box = self.view.boxes.box(SEAT)

        def step(m, a):
            b = 1 - a
            m.become(target).rotate(angle * b).scale(interpolate(1, k, b), scale_stroke=True)
            m.move_to(interpolate(end, box.get_center() if from_box else start, b))
            if from_box:
                _set_looks(m, self.prize_looks, np.clip(a / 0.25, 0, 1))
        return UpdateFromAlphaFunc(wedge, step)

    @subscene
    def undo_prize(self):
        box = self.view.boxes.box(SEAT)
        # the wheel below the frame, back to full but for the PRIZE's own space
        self.wheel.undim()
        _set_looks(self.prize_space, self.prize_looks, 0)
        wedge = self._out_of_box()               # banked in h: back out of yellow's box
        self.add(wedge)
        self.held_shape = None
        self.whoosh_sfx(1.6)
        self._undo(FIRST, 1.6, 0.15, self._to_wheel_view(),
                   VGroup(self.wheel, self.pointers).animate.shift(self.rise),
                   self._home(wedge, self.rise, from_box=True),
                   pass_turn(self.view.boxes, SEAT),
                   box.count_anim(START_MONEY, follow=True))
        box.end_count()
        self.remove(wedge)                       # the wheel's own space in its place
        _set_looks(self.prize_space, self.prize_looks)
        # and the $500 out from under it: the wheel had nothing under the PRIZE before b,
        # and its purple showed round the PRIZE's edge at the rim
        for m in self.under:
            self.wheel.fills.remove(m)
        self.under = None
        self.bubble = None

    # j : the wheel off the bottom; the view (board, boxes, pill) shrinks to the left; 08's
    #     table, titled (Prize on Wheel), in from the right meanwhile (the user)
    def _title_line(self, text, k):
        """Line k (0 first) of the table's title, as 08's `_title_line`: centred over the
        table, on evenly spaced baselines from T_TOP, at 08's table-title size."""
        cap = crisp_text("H", font_size=P08.T_TITLE_SIZE, weight=BOLD).height
        y = P08.T_TOP - cap - k * P08.TITLE_PITCH
        return crisp_text(text, font_size=P08.T_TITLE_SIZE, color=WHITE, weight=BOLD,
                          baseline_at=(P08.TITLE_X, y)).set_x(P08.TITLE_X)

    def _setup_table(self):
        # the view: its board to 05's half size, the whole view centred in the left part
        self.view_k = FRAME_WIDTH * P08.P05.HALF / self.view.board.frame.width
        core = self.view.core()
        right = TABLE_VIEW_CENTER[0] + core.width * self.view_k / 2
        assert right < P08.STRIPE_L, "the view meets the table"
        assert core.height * self.view_k < 2 * config.frame_y_radius, "the view's too tall"
        title = VGroup(*[self._title_line(s, k) for k, s in
                         enumerate([*P08.T_TITLE, T_SUFFIX])])
        ys = [P08.ROW_Y0 - (k - 1) * P08.ROW_PITCH for k in WIN]
        rows = VGroup()
        for k, y in zip(WIN, ys):
            copies = crisp_text(str(k), font_size=P08.TABLE_SIZE,
                                color=WHITE).move_to([P08.COPY_X, y, 0])
            cut = CrispCounter("", ValueTracker(WIN[k]["cutoff"]), left=P08.CUT_RIGHT, y=y,
                               font_size=P08.TABLE_SIZE, color=WHITE, fmt=_dollars,
                               align=RIGHT)
            rows.add(copies, cut.mob)
        stripes = row_stripes(ys, P08.STRIPE_L, P08.STRIPE_R, P08.ROW_PITCH).set_z_index(-1)
        fits(VGroup(title, rows, stripes), "i's table")
        self.table_new = VGroup(title, rows, stripes).shift(RIGHT * OFF)

    @subscene
    def table(self):
        self._setup_table()
        self.whoosh_sfx(1.5)
        self.play(VGroup(self.wheel, self.pointers).animate.shift(-self.rise),
                  self._view_to(self.view_k, TABLE_VIEW_CENTER),
                  self.table_new.animate.shift(LEFT * OFF), run_time=1.5)
        self.remove(self.wheel, self.pointers)   # below the frame: gone for good
        self.wheel = self.pointers = self.rise = None
        self.under = self.prize_space = None
