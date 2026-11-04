from bpkfigures.scene import *

# The wheel's outer ring and the pegs on it.
WHEEL_SILVER = "#D8D8D8"       # silver wedges (PRIZE, the $5,000 Top Dollar): lighter
RING_SILVER = "#C0C0C0"        # the ring round the wheel
PEG_GRAY = "#3A3A3A"
HUB_TEAL = "#127070"        # the wheel's centre
WHEEL_PINK = "#FF7EB6"      # the light palette has no pink; this matches its brightness
TD_MAGENTA = "#B5429E"      # the $3,500 Top Dollar, sampled from a photo of the S44 wheel
BLACK_BACKING = "#808080"   # behind a black (BANKRUPT) space, so it fades to grey when the
                            # wheel dims, not toward the navy (the user's call, 2026-11-04)


# The puzzle board.
BOARD_GREEN = "#2E8B4A"        # an empty tile
BOARD_SLIVER = "#8FD9A0"       # the light green between the tiles' black borders
BOARD_GOLD = "#F2C230"         # the pill-shaped frame round the board


# Whooshes, as wordle plays them (wordle/animations/assets/stacks_view.py). Each is placed
# so its loudest moment lands at the middle of the move: at=run_time/2 - its PEAK.
WHOOSH_SFX = "whoosh"           # the standard whoosh, under a big move
WHOOSH_GAIN = -14.0
WHOOSH_PEAK = 0.5               # s into the file where it is loudest
QUICK_WHOOSH_SFX = "whoosh-mids"    # the short one
QUICK_WHOOSH_GAIN = -17.0
QUICK_WHOOSH_PEAK = 0.20


# A puzzle being solved: every solve in this video plays SOLVE_SFX as its letters start
# to show, over the letter thud for each one (the user's call, 2026-11-04). Use play_solve.
SOLVE_SFX = "tada"
SOLVE_GAIN = -10.0
LETTER_THUD = ("thud", -18.0)   # (name, gain): a tile showing its letter
REGISTER = ("register", -12.0)  # (name, gain): a box counting, as 01h's (COUNT_GAIN)
PING = ("notify-app-03", -9.0)  # (name, gain): a speech bubble appearing; wordle's
                                # PING_SFX/PING_GAIN (assets/stacks_view.py), its intro's
                                # ping for a word called out


class WheelOfFortuneScene(BpkScene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        super().construct()

    def play_solve(self, board, step, run_time=None, also=()):
        """The puzzle on `board` solved: every letter not yet shown appears, left to
        right, `step` seconds apart (no blue lead-in), each with the letter thud, and
        SOLVE_SFX as the first appears. `run_time` (default: the letters' own timetable)
        scales the whole thing. `also`: animations to play alongside (e.g. turn_undim)."""
        reveal = board.reveal_rest(run_time, lit=False, step=step)
        for t in reveal.show_times:
            self.sfx(LETTER_THUD[0], at=t, gain=LETTER_THUD[1])
        self.sfx(SOLVE_SFX, gain=SOLVE_GAIN)
        self.play(reveal, *also, run_time=reveal.run_time)

    def play_cost(self, box, amount, run_time):
        """A cost (e.g. a vowel): scoreboard.money_out's "−$amount" popping out of
        `box` as it counts down, with the cash register as the count starts."""
        from assets.scoreboard import money_out, OUT_COUNT
        self.sfx(REGISTER[0], at=OUT_COUNT[0] * run_time, gain=REGISTER[1])
        self.play(money_out(box, amount), run_time=run_time)

    def play_bubble(self, bubble, *also, run_time):
        """A speech bubble (scoreboard.guess_bubble) growing from its tail's tip, as in
        hangman, with the ping; `also`: animations to play alongside."""
        self.sfx(PING[0], gain=PING[1])
        self.play(GrowFromPoint(bubble, bubble.tip_dot.get_center()), *also,
                  run_time=run_time)
