"""Scene 01: the final spin of September 20, 2018 (S36), where yellow solves WATERPROOF
WADERS without calling a consonant and loses by $100.

BEAT MAP
  a open     — the blank board with the empty red, yellow and blue score boxes, on
               screen from the first frame (nothing moves)
  b letters  — S, T, R, D, E, P, F, every tile at the same interval, each player's
               round money counting
  c category — the category, in its pill, comes up from the bottom
  d spin     — everything shrinks up while the wheel rises already spinning; it lands
               on the yellow $700; as it stops, the rest of the wheel dims and $700
               becomes 1700
  e back     — the wheel goes back down and the board returns to full screen
  f solve    — the remaining letters show, left to right (no blue; the letter thud)
  g send     — all but the score boxes leave left; larger boxes with the pre-round
               scores come in from the right
  h bump     — the large boxes rise to the vertical centre as the small ones come down
               and slide in behind them, red's and blue's ticking down to $0 on the
               way (only the solver banks); the large count to the final scores
  i replay   — the TOTAL boxes move up to where the small boxes were; the board and
               category come back from the left as they were before the solve
  j w        — the Ws light blue and show, with their sounds, as yellow's total counts
               up by their money (what calling a W would have paid)
  k finish   — the rest of the letters show, left to right, as in f

NUMBERS: every one from assets/intro_cache.json, written by assets/intro_data.py (the
game summary's Speed-Up for episode 37283, the recap's seat colours, spaces.csv's S36
Round 4 wheel; see that file for each). The landing $700 is the user's choice. The W's
money in (j) is the cache's `missed`: the Ws in the answer times the Speed-Up rate.

COUNTERS NEVER FLASH (the user's call, 2026-11-04): ScoreBox.count_anim's default.

REUSE MAP
  board, letter reveals   — assets/board.py `Board.show_puzzle` / `reveal` (step ==
                            delay, played back to back; sounds as 94board_test.py:52-56,
                            quieter) / `reveal_rest(lit=False)`
  score boxes, category   — assets/scoreboard.py `ScoreboardView` (`ScoreBoxes`,
                            `CategoryPill`; money is a bpkfigures CrispCounter, centred)
  wheel view              — assets/scoreboard.py `to_wheel_view` / `from_wheel_view`,
                            `place_wheel` (all
                            scale strokes, so borders keep their proportions)
  wheel, spin, pointers   — assets/wheel.py `Wheel` from `spaces_layout`, `Wheel.spin`
                            (the last 2.5s of a REGULAR_SPIN, rising), `Pointers.track`
                            / `others`, peg sounds as
                            95wheel_test.py:85-89, quieter
  dim, $ to 1             — `Wheel.other_spaces`, the ring and pegs, and the red and
                            blue pointers to scoreboard.WHEEL_DIM (0.45: the user found
                            the house 0.2 too strong here); `Wheel.relabel`
  sounds                  — config.py's WHOOSH_* (wordle's standard whoosh: e, g, i) and
                            QUICK_WHOOSH_* (whoosh-mids: c), each peaking mid-move;
                            the letter thud for each letter in f and k and as the boxes
                            meet in h; the register as yellow's total starts counting
                            in h
  TOTAL boxes             — `ScoreBoxes(title="TOTAL")`
  ENTRANCES / EXITS (no content scene in this video yet to copy):
    category in (c)       — a rise from below the frame, as the script asks
    pointers dim (d)      — `fade_to` WHEEL_DIM, red and blue only, as the wheel rises
    view out, big boxes in (f) — a shift left, together
    small boxes out (g)   — `slide` in behind their big boxes (z below them), no fade,
                            counting as they go (`count_anim(follow=True)`)

Render:  render 01a --fast
"""
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from assets.intro_data import load
from assets.scoreboard import (ScoreboardView, ScoreBoxes, SEATS, WHEEL_DIM, BOX_W, BOX_H,
                               to_wheel_view, from_wheel_view, place_wheel, fade_to,
                               slide)
from assets.wheel import Wheel, Pointers, spaces_layout, REGULAR_SPIN

DATA = load()
BIG_SCALE = 1.3             # the pre-round boxes, relative to the small ones
BIG_SPACING = 5.0
BIG_Y = -0.6
OFF_LEFT = LEFT * 17        # far enough to clear the frame from anywhere on it
RISE_SHARE = 1.0            # the share of the spin spent rising (and the view shrinking):
                            # all of it, so the wheel stops as the move ends
LABEL_LENGTH = 0.93         # the 1700, as a share of the $700 label's length
SETTLE = 0.3                # (d) the play runs on this long after the wheel stops
OVERLAP = 0.5               # (d) the dim and the 1700 start this long before it stops
SPIN_PEAK = 2.0             # (d) the spin's top speed, revs a second: 2.5x a regular
                            # spin's (wheel.SPIN_PEAK_RPS, 0.8), so more of it turns
COUNT_GAIN = -12.0          # (h) the register as yellow's total counts up


class Intro(WheelOfFortuneScene):
    """BEAT MAP
    open     — the blank board and the empty score boxes, on from the first frame
    letters  — S, T, R, D, E, P, F at even intervals, the round money counting
    category — the category pill comes up from the bottom
    spin     — shrink up as the wheel rises spinning; lands on $700; dim; 1700
    back     — the wheel down, the board back to full screen
    solve    — the rest of the letters show
    send     — off left; the pre-round boxes in from the right
    bump     — small boxes into large; the large count to the final scores
    replay   — totals up top; the board back as it was before the solve
    w        — the Ws show as yellow's total counts up
    finish   — the rest of the letters show
    """

    def setup_scene(self):
        self.view = ScoreboardView(DATA["answer"], DATA["category"])
        self.add(self.view.board, self.view.boxes)

    # a : the blank board and the empty boxes, already on screen
    @subscene
    def open(self):
        pass

    # b : the letters at even intervals, the round money counting
    @subscene
    def letters(self):
        board, boxes = self.view.board, self.view.boxes
        step = 0.35                 # one tile to the next, across every call
        shown = {s: 0 for s in SEATS}
        for call in DATA["calls"]:  # lockstep: back to back, no wait
            reveal = board.reveal(call["letter"], step=step, delay=step)
            for t in reveal.light_times:
                self.sfx("glock", at=t, gain=-10)
            for t in reveal.show_times:
                self.sfx("thud", at=t, gain=-18)
            box = boxes.box(call["seat"])
            if call["round_money"] != shown[call["seat"]]:
                shown[call["seat"]] = call["round_money"]
                self.play(reveal, box.count_anim(call["round_money"]),
                          run_time=reveal.total)
                box.end_count()
            else:
                self.play(reveal, run_time=reveal.total)
        # a still hold, so the last glock rings out before the clip ends (the user's call;
        # a glock at -10 dB stays above the edit's -60 dBFS cut-off for ~2.8s)
        self.wait(1.5)

    # c : the category comes up from the bottom
    @subscene
    def category(self):
        pill = self.view.category
        rise = pill.get_top()[1] + config.frame_y_radius
        pill.shift(DOWN * rise)
        self.sfx(QUICK_WHOOSH_SFX, at=max(0, 0.5 / 2 - QUICK_WHOOSH_PEAK),
                 gain=QUICK_WHOOSH_GAIN)
        self.play(pill.animate.shift(UP * rise), run_time=0.5)

    def _setup_spin(self):
        layout, colors, td = spaces_layout(DATA["wheel"]["spaces"])
        self.wheel = Wheel(layout=layout, colors=colors, top_dollar_pos=td)
        self.pointers = Pointers(self.wheel)
        self.wheel.show_at_top(0)
        self.rise = place_wheel(self.wheel, self.pointers)

    # d : shrink up as the wheel rises spinning; it lands on $700; dim; 1700
    @subscene
    def spin(self):
        self._setup_spin()
        self.add(self.wheel, self.pointers)
        self.pointers.track(self.wheel)
        # one play: the spin (and the move up) over its first spin_time, the dim and the
        # 1700 over the last OVERLAP of the spin and SETTLE after it, while the flapper
        # makes its last swing upright
        spin_time = 2.5             # the end of a regular spin (its length on screen)
        total = spin_time + SETTLE
        f = spin_time / total       # the spin's share of the play
        rest = VGroup(self.wheel.other_spaces(DATA["landing"]), self.wheel.ring,
                      self.wheel.pegs)
        emphasis = squish_rate_func(smooth, (spin_time - OVERLAP) / total, 1)
        self.play(to_wheel_view(self.view, rate_func=squish_rate_func(smooth, 0, f)),
                  self.wheel.spin(DATA["landing"], run_time=spin_time, full=REGULAR_SPIN,
                                  peak=SPIN_PEAK, rise=self.rise, rise_share=RISE_SHARE,
                                  riders=[self.pointers],
                                  rate_func=squish_rate_func(linear, 0, f)),
                  fade_to(self.pointers.others(), WHEEL_DIM, self.pointers,
                          rate_func=squish_rate_func(smooth, 0.1 * f, 0.35 * f)),
                  fade_to(rest, WHEEL_DIM, self.wheel, rate_func=emphasis),
                  self.wheel.relabel_anim(DATA["landing"], str(DATA["rate"]), LABEL_LENGTH,
                                          rate_func=emphasis),   # after the spin: see doc
                  run_time=total)
        for at in self.pointers.take_hits():    # from the start, the user's call
            self.sfx("peg", at=at, gain=-12)
        self.pointers.untrack()

    # e : the wheel goes back down and the board returns to full screen
    @subscene
    def back(self):
        self.sfx(WHOOSH_SFX, at=max(0, 1.0 / 2 - WHOOSH_PEAK), gain=WHOOSH_GAIN)
        self.play(from_wheel_view(self.view),
                  VGroup(self.wheel, self.pointers).animate.shift(-self.rise),
                  run_time=1.0)

    # f : the rest of the letters show, left to right
    @subscene
    def solve(self):
        reveal = self.view.board.reveal_rest(lit=False, step=0.1)
        for t in reveal.show_times:                 # the letter sound, for each letter
            self.sfx("thud", at=t, gain=-18)
        self.play(reveal, run_time=reveal.total)

    def _setup_send(self):
        self.big = ScoreBoxes(scale=BIG_SCALE, spacing=BIG_SPACING,
                              title="TOTAL").move_to(UP * BIG_Y)
        for s in SEATS:
            self.big.box(s).set_value(DATA["pre_round"][s])
        self.big.shift(-OFF_LEFT)

    # g : all but the score boxes off left; the pre-round boxes in from the right
    @subscene
    def send(self):
        self._setup_send()
        leaving = VGroup(self.view.board, self.view.category, self.wheel, self.pointers)
        self.sfx(WHOOSH_SFX, at=1.5 / 2 - WHOOSH_PEAK, gain=WHOOSH_GAIN)
        self.play(leaving.animate.shift(OFF_LEFT), self.big.animate.shift(OFF_LEFT),
                  run_time=1.5)

    # h : the small boxes bump into the large ones, which count to the final scores
    @subscene
    def bump(self):
        small = self.view.boxes
        self.home = [box.get_center() for box in small]     # for (h)
        small.set_z_index(-0.5)     # behind the big boxes, so each slides in under its own
        lift = UP * -self.big.get_y()   # the big boxes, up to the frame's vertical centre
        anims = [self.big.animate(rate_func=rush_into).shift(lift)]   # moving until they meet
        for s in SEATS:
            box, big = small.box(s), self.big.box(s)
            anims.append(slide(box, big.get_center() + lift - box.get_center(),
                               rate_func=rush_into))
            if s != DATA["solver"]:         # their round money is lost: down to $0
                anims.append(box.count_anim(0, follow=True))
        self.sfx("thud", at=0.7, gain=-18)     # as they meet: the letter-appearing thud
        # the register starts as yellow's total starts counting up, in the play after
        # this one (bump_time from now)
        bump_time, count_time = 0.7, 0.8
        self.sfx("register", at=bump_time, gain=COUNT_GAIN)
        self.play(*anims, run_time=bump_time)
        for s in SEATS:
            small.box(s).end_count()
        self.play(*[self.big.box(s).count_anim(DATA["final"][s]) for s in SEATS],
                  run_time=count_time)
        for s in SEATS:
            self.big.box(s).end_count()
        # hidden behind the big boxes now, and they will move away: gone for good
        self.view.remove(small)
        self.remove(small, *small)

    # i : the totals up top; the board back as it was before the solve
    @subscene
    def replay(self):
        board = self.view.board
        board.undo_rest()               # off screen: the board as it was before the solve
        # the TOTALs at the small boxes' width, and the column re-spaced for their height:
        # top, boxes, board, category, bottom equally apart
        big = self.big.box(SEATS[0])
        k = BOX_W / big.rect.width
        y_boxes, y_board, y_category, _ = self.view.column(big.rect.height * k)
        moves = [self.big.box(s).animate.scale(k, scale_stroke=True)
                 .move_to([home[0], y_boxes, 0]) for s, home in zip(SEATS, self.home)]
        self.sfx(WHOOSH_SFX, at=1.5 / 2 - WHOOSH_PEAK, gain=WHOOSH_GAIN)
        self.play(*moves,
                  board.animate.shift(-OFF_LEFT + UP * (y_board - board.get_y())),
                  self.view.category.animate.shift(
                      -OFF_LEFT + UP * (y_category - self.view.category.get_y())),
                  run_time=1.5)

    # j : the Ws show as yellow's total counts up by what they would have paid
    @subscene
    def w(self):
        reveal = self.view.board.reveal(DATA["missed"]["letter"], step=0.35, delay=0.35)
        for t in reveal.light_times:
            self.sfx("glock", at=t, gain=-10)
        for t in reveal.show_times:
            self.sfx("thud", at=t, gain=-18)
        total = self.big.box(DATA["solver"])
        self.play(reveal, total.count_anim(DATA["missed"]["total"]), run_time=reveal.total)
        total.end_count()
        self.wait(1.5)              # the last glock rings out, as at the end of (b)

    # k : the rest of the letters show, left to right, as in (f)
    @subscene
    def finish(self):
        reveal = self.view.board.reveal_rest(lit=False, step=0.1)
        for t in reveal.show_times:                 # the letter sound, for each letter
            self.sfx("thud", at=t, gain=-18)
        self.play(reveal, run_time=reveal.total)
