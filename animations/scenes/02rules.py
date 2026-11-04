"""Scene 02: the rules. The board for WHEEL OF FORTUNE, the score boxes coming in, red's
spin landing on a $500, and that wedge going to the view's bottom-left corner.

BEAT MAP
  a boxes  — the board and category on from the first frame; the red, yellow and blue
             $0 boxes come down from the top one at a time, a short whoosh each
  b spin   — everything shrinks up as the wheel rises already spinning, as in 01d, for
             red: yellow's and blue's pointers and boxes dim (red's turn), and it lands on a $500 under red's
             pointer, the rest of the wheel dimming as it stops
  c wedge  — the wheel goes back down and the board returns to full screen, as in 01e,
             while the $500 wedge turns upright, grows and moves to the bottom-left corner

NUMBERS: none from the pipeline. The phrase and category are the script's; the $500 is
a label of the S44 Round 1 wheel (wheel.LAYOUT), and WHICH $500 (LANDING) is the agent's
pick, flagged for the user.

REUSE MAP
  board, category, boxes  — assets/scoreboard.py `ScoreboardView` (01intro.py:117), the
                            phrase's line break by board.layout's "\\n"
  wheel view              — assets/scoreboard.py `to_wheel_view` / `from_wheel_view`,
                            `place_wheel` (01intro.py:144, 177)
  wheel, spin, pointers   — assets/wheel.py `Wheel()` (the S44 Round 1 wheel),
                            `Wheel.spin` as 01intro.py:160-166 (its constants copied
                            below), `Wheel.top_for` to land under red, `Pointers.track`,
                            peg sounds as 01intro.py:172-173
  dims                    — assets/scoreboard.py `spin_dims(boxes=)` (01d's, for any seat)
  the current wedge       — assets/scoreboard.py `take_wedge` / `ScoreboardView.set_wedge`
  sounds                  — config.py's QUICK_WHOOSH_* for each box (as 01c's pill,
                            01intro.py:133), WHOOSH_* under (c) (as 01e, 01intro.py:176)
  ENTRANCES / EXITS
    boxes in (a)          — a shift down from above the frame, as the script asks (01c's
                            pill rise, 01intro.py:130-135, the other way)
    view, wheel (b, c)    — as 01d / 01e (01intro.py:160, 177-179)
    wedge (c)             — `take_wedge`, with the wheel's move down

Render:  render 02a --fast
"""
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from assets.scoreboard import (ScoreboardView, to_wheel_view, from_wheel_view,
                               place_wheel, take_wedge, spin_dims)
from assets.wheel import Wheel, Pointers, LAYOUT, REGULAR_SPIN

PHRASE = "WHEEL OF\nFORTUNE"        # the script: WHEEL OF on one line
CATEGORY = "FUN & GAMES"
SPINNER = "red"
LANDING = 7                 # the purple $500 (LAYOUT[7]); the agent's pick of the four
assert LAYOUT[LANDING] == "$500"
RISE_SHARE = 1.0            # as 01intro.py: the wheel stops as the move up ends
SETTLE = 0.3                # the play runs on this long after the wheel stops
SPIN_PEAK = 2.0             # as 01intro.py: revs a second at top speed


class Rules(WheelOfFortuneScene):
    """BEAT MAP
    boxes — the $0 boxes come down from the top, one at a time
    spin  — shrink up as the wheel rises spinning; lands on $500 under red; dims
    wedge — the wheel down, the board back; the wedge to the bottom-left corner
    """

    def setup_scene(self):
        self.view = ScoreboardView(PHRASE, CATEGORY)
        self.add(self.view.board, self.view.category)

    def _setup_boxes(self):
        for box in self.view.boxes:     # each from just above the frame
            box.drop = config.frame_y_radius - box.get_bottom()[1]
            box.shift(UP * box.drop)

    def _drop(self, seat, run_time):
        box = self.view.boxes.box(seat)
        self.sfx(QUICK_WHOOSH_SFX, at=max(0, run_time / 2 - QUICK_WHOOSH_PEAK),
                 gain=QUICK_WHOOSH_GAIN)
        self.play(box.animate.shift(DOWN * box.drop), run_time=run_time)

    # a : the $0 boxes come down from the top, one at a time
    @subscene
    def boxes(self):
        self._setup_boxes()
        self._drop("red", 0.5)
        self._drop("yellow", 0.5)
        self._drop("blue", 0.5)

    def _setup_spin(self):
        self.wheel = Wheel()
        self.pointers = Pointers(self.wheel)
        self.wheel.show_at_top(0)
        self.rise = place_wheel(self.wheel, self.pointers)

    # b : shrink up as the wheel rises spinning; it lands on the $500 under red
    @subscene
    def spin(self):
        self._setup_spin()
        self.add(self.wheel, self.pointers)
        self.pointers.track(self.wheel)
        spin_time = 2.5             # the end of a regular spin (its length on screen)
        total = spin_time + SETTLE
        f = spin_time / total       # the spin's share of the play
        self.play(to_wheel_view(self.view, rate_func=squish_rate_func(smooth, 0, f)),
                  self.wheel.spin(self.wheel.top_for(LANDING, SPINNER), run_time=spin_time,
                                  full=REGULAR_SPIN, peak=SPIN_PEAK, rise=self.rise,
                                  rise_share=RISE_SHARE, riders=[self.pointers],
                                  rate_func=squish_rate_func(linear, 0, f)),
                  *spin_dims(self.wheel, self.pointers, LANDING, SPINNER, spin_time, total,
                             boxes=self.view.boxes),
                  run_time=total)
        for at in self.pointers.take_hits():
            self.sfx("peg", at=at, gain=-12)
        self.pointers.untrack()

    # c : the wheel down and the board back, the wedge to the bottom-left corner
    @subscene
    def wedge(self):
        wedge, move = take_wedge(self.view, self.wheel, LANDING)
        self.sfx(WHOOSH_SFX, at=max(0, 1.0 / 2 - WHOOSH_PEAK), gain=WHOOSH_GAIN)
        self.play(from_wheel_view(self.view),
                  VGroup(self.wheel, self.pointers).animate.shift(-self.rise),
                  move, run_time=1.0)
        self.view.set_wedge(wedge)
