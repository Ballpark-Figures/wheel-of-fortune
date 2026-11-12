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
  f solve    — the remaining letters show, left to right (no blue; the letter thud),
               red's and blue's boxes coming back to full (the turn is over)
  g send     — all but the score boxes leave left; larger boxes with the pre-round
               scores come in from the right
  h bump     — the large boxes rise to the vertical centre as the small ones come down
               and slide in behind them, red's and blue's ticking down to $0 on the
               way (only the solver banks); the large count to the final scores
  i replay   — the TOTAL boxes move up to where the small boxes were; the board and
               category come back from the left as they were before the solve
  j w        — the Ws light blue and show, with their sounds, as yellow's total counts
               up by their money (what calling a W would have paid); red's and blue's
               totals fade (yellow's turn)
  k finish   — the rest of the letters show, left to right, as in f, red's and blue's
               totals coming back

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
  wheel view              — config.py `play_spin` / `play_return` (scoreboard.py
                            `to_wheel_view` / `from_wheel_view`), `place_wheel` (all
                            scale strokes, so borders keep their proportions)
  wheel, spin, pointers   — assets/wheel.py `Wheel` from `spaces_layout`, `Wheel.spin`
                            (the last 2.5s of a REGULAR_SPIN, rising), `Pointers.track`
                            / `others`, peg sounds as
                            95wheel_test.py:85-89, quieter
  dim, $ to 1             — scoreboard.py `spin_dims` (the other spaces, ring, pegs
                            and the other seats' pointers to WHEEL_DIM, 0.45: the user
                            found the house 0.2 too strong); `Wheel.relabel_anim` on
                            `landing_rate`
  sounds                  — config.py's WHOOSH_* (wordle's standard whoosh: e, g, i) and
                            QUICK_WHOOSH_* (whoosh-mids: c), each peaking mid-move;
                            config.py's play_solve in f and k (each letter's thud, and
                            the solve's tada in f only: k has `tada=False`, the
                            user's call 2026-11-12); the letter thud as the boxes meet in h; the register as yellow's total starts counting
                            in h
  TOTAL boxes             — scoreboard.py `total_boxes`; config.py `play_send` (g) and
                            `play_bump` (h), shared with 02
  ENTRANCES / EXITS (no content scene in this video yet to copy):
    category in (c)       — a rise from below the frame, as the script asks
    pointers, boxes dim (d) — `spin_dims(boxes=)`: red's and blue's, as the wheel rises
    boxes back (f, k)     — `turn_undim`, alongside play_solve
    wedge to corner (e)   — scoreboard `take_wedge` with play_return, then `set_wedge`,
                            as 02c (02rules.py `_return`; the user, 2026-11-12)
    wedge off (g)         — `drop_wedge`, in play_send's leaving group with the board
    totals dim (j)        — `pass_turn`, over the reveal's first 0.5s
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
from assets.scoreboard import (ScoreboardView, SEATS, WHEEL_DIM, BOX_W, BOX_H,
                               place_wheel, landing_rate, turn_undim, pass_turn,
                               total_boxes, OFF_LEFT, take_wedge)
from assets.wheel import Wheel, Pointers, spaces_layout

DATA = load()
RISE_SHARE = 1.0            # the share of the spin spent rising (and the view shrinking):
                            # all of it, so the wheel stops as the move ends
LABEL_LENGTH = 0.93         # the 1700, as a share of the $700 label's length
SPIN_PEAK = 2.0             # (d) the spin's top speed, revs a second: 2.5x a regular
                            # spin's (wheel.SPIN_PEAK_RPS, 0.8), so more of it turns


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
                self.sfx(GLOCK[0], at=t, gain=GLOCK[1])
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
        # a glock at -10 dB stayed above the edit's -60 dBFS cut-off for ~2.8s; GLOCK is -15 now)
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
        # the dim and the 1700 over the last DIM_OVERLAP of the spin and the settle after
        # it, while the flapper makes its last swing upright
        spin_time, settle = 2.5, 0.3
        self.play_spin(self.view, self.wheel, self.pointers, self.rise, DATA["landing"],
                       "yellow",
                       self.wheel.relabel_anim(DATA["landing"], str(DATA["rate"]),
                                               LABEL_LENGTH,
                                               rate_func=landing_rate(spin_time,
                                                                      spin_time + settle)),
                       spin_time=spin_time, settle=settle, peak=SPIN_PEAK,
                       rise_share=RISE_SHARE)

    # e : the wheel goes back down and the board returns to full screen
    @subscene
    def back(self):
        # the landed wedge to the bottom-left corner, as 02c's (02rules.py `_return`)
        wedge, move = take_wedge(self.view, self.wheel, DATA["landing"])
        self.play_return(self.view, self.wheel, self.pointers, self.rise, move,
                         run_time=1.0)
        self.view.set_wedge(wedge)

    # f : the rest of the letters show, left to right
    @subscene
    def solve(self):
        self.play_solve(self.view.board, step=0.1,
                        also=[turn_undim(self.view.boxes, DATA["solver"])])

    def _setup_send(self):
        self.big = total_boxes(DATA["pre_round"])

    # g : all but the score boxes off left; the pre-round boxes in from the right
    @subscene
    def send(self):
        self._setup_send()
        wedge = self.view.drop_wedge()      # the corner wedge (e) goes off with the board
        leaving = VGroup(self.view.board, self.view.category, self.wheel, self.pointers,
                         wedge)
        self.play_send(leaving, self.big, run_time=1.5)
        self.remove(wedge)                  # off the frame now: gone for good

    # h : the small boxes bump into the large ones, which count to the final scores
    @subscene
    def bump(self):
        self.home = [box.get_center() for box in self.view.boxes]     # for (i)
        self.play_bump(self.view, self.big, DATA["solver"], DATA["final"], bump_time=0.7,
                       count_time=0.8)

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
            self.sfx(GLOCK[0], at=t, gain=GLOCK[1])
        for t in reveal.show_times:
            self.sfx("thud", at=t, gain=-18)
        total = self.big.box(DATA["solver"])
        # yellow's turn again: red's and blue's totals fade over the first 0.5s
        self.play(reveal, total.count_anim(DATA["missed"]["total"]),
                  pass_turn(self.big, DATA["solver"],
                            rate_func=squish_rate_func(smooth, 0, min(1, 0.5 / reveal.total))),
                  run_time=reveal.total)
        total.end_count()
        self.wait(1.5)              # the last glock rings out, as at the end of (b)

    # k : the rest of the letters show, left to right, as in (f)
    @subscene
    def finish(self):
        self.play_solve(self.view.board, step=0.1, tada=False,
                        also=[turn_undim(self.big, DATA["solver"])])
