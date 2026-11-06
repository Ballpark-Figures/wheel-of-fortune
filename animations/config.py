from bpkfigures.scene import *

# The wheel's outer ring and the pegs on it.
WHEEL_SILVER = "#D8D8D8"       # silver wedges (PRIZE, the $5,000 Top Dollar): lighter
RING_SILVER = "#C0C0C0"        # the ring round the wheel
PEG_GRAY = "#3A3A3A"
HUB_TEAL = "#127070"        # the wheel's centre
WHEEL_PINK = "#FF7EB6"      # the light palette has no pink; this matches its brightness
LIGHT_TEAL = "#3FD0C4"      # nor a teal (HUB_TEAL is too dark on navy); at its brightness,
                            # for 03's gold / pink / teal (the user's call, 2026-11-05)
TD_MAGENTA = "#B5429E"      # the $3,500 Top Dollar, sampled from a photo of the S44 wheel
BLACK_BACKING = "#808080"   # behind a black (BANKRUPT) space, so it fades to grey when the
                            # wheel dims, not toward the navy (the user's call, 2026-11-04)


# The puzzle board.
BOARD_GREEN = "#2E8B4A"        # an empty tile
BOARD_SLIVER = "#8FD9A0"       # the light green between the tiles' black borders
BOARD_GOLD = "#F2C230"         # the pill-shaped frame round the board
LETTER_GREEN = "#17552B"       # a dark green letter on a white tile: the letters a word adds
                               # to its pattern (04's table; the user asked for darker than
                               # BOARD_GREEN)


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
WRONG = ("error", 0.0)          # (name, gain): a letter not in the puzzle (the user's
                                # Error, Wrong, Negative 02, 2026-11-05, over Code Fail 06)
LOSE_A_TURN = ("lose-turn", 0.0)    # (name, gain): a spin landing on LOSE A TURN (the
                                    # user's Code Fail 09, 2026-11-05)
BANKRUPT = ("bankrupt-whistle", 0.0)    # (name, gain): a spin landing on BANKRUPT (the
                                        # user, 2026-11-05: Slide Whistle, Short Up and
                                        # Down, its 3s whistle, over whistle-down)
PING = ("notify-app-03", -9.0)  # (name, gain): a speech bubble appearing; wordle's
                                # PING_SFX/PING_GAIN (assets/stacks_view.py), its intro's
                                # ping for a word called out
# Every pie in the video (bpkfigures pie_chart), the user's calls, 2026-11-05:
# - a fan-in: ONE swish, centred in it: the first swish of "Short Swish, Swipe, Open,
#   Close, Variations 04" (swish-open, the eating sound's complement), pitched by the
#   first wedge it brings in: the first wedge 2 semitones DOWN, then up 2 a wedge
#   (tape-style, swish-open-down2 .. -up8; a seventh wedge and beyond the highest). So a
#   pie built slice by slice climbs and one that grows in one go plays the lowest. 10 dB
#   under the library level, as swish-open was; peaks measured, s into each file;
# - an eaten wedge (resize_sectors): the second swish (swish-close), 10 dB under the
#   library level, its loudest moment (measured, 0.14s into the file) at the middle.
# (Tried before: swish-open alone; the four pops pop-rise-1..4; and in 04 only the
#  Bright Chime chime1-up0..12, all still in the library.)
PIE_OPEN = [("swish-open-down2", -10.0, 0.299), ("swish-open", -10.0, 0.266),
            ("swish-open-up2", -10.0, 0.239), ("swish-open-up4", -10.0, 0.214),
            ("swish-open-up6", -10.0, 0.189), ("swish-open-up8", -10.0, 0.167)]
PIE_EAT = ("swish-close", -10.0, 0.14)
# A bar chart's bars going up (the user's call, 2026-11-05): the first bubble of "Water,
# Bubbles, Bubble Burst, Drip" as they start, loudest 0.02s in. Bars that grow in
# several steps (03g, word by word) climb 2 semitones a step, tape-style, as the pies;
# bars going DOWN (03e) play it reversed, its swell (0.087s in) ending as they land.
# 10 dB under the library level, as the pie swishes (a guess, by analogy).
BAR_UP = [("bubble", -10.0, 0.023), ("bubble-up2", -10.0, 0.020),
          ("bubble-up4", -10.0, 0.017)]
BAR_DOWN = ("bubble-rev", -10.0, 0.109)    # (name, gain, length: it ends as the bars do)
LIST_ITEM = ("tut", None, 0.0)  # (name, gain, peak): a list item showing up (the user's
                                # "Voices, Reaction, Tut, Single 01", 2026-11-05); played
                                # by play_items as each item's fade starts
WAVE_VISIBLE = 1 / 3            # in a wave of list items, each sound this far into its
                                # item's fade, when the item shows (play_items)
from bpkfigures.pie_chart import set_sounds as _pie_sounds
_pie_sounds(open=PIE_OPEN, eat=PIE_EAT)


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

    def play_items(self, items, *also, run_time, lag_ratio=0.12, shift=UP * 0.3):
        """List items showing up: each fades in, rising by `shift`, one after another
        (LaggedStart, `lag_ratio`), as the tables in 03 and 04 do, with LIST_ITEM for
        each item (the user's call: every list item gets the sound). A lone item's sound
        plays as its fade starts. In a WAVE (several items, overlapping fades) each plays
        WAVE_VISIBLE of the way into its item's fade, when the row can be seen: at its
        start, the sound ran ~0.35s ahead of the rows (03e/03r, the user's call).
        `also`: animations alongside, over the whole `run_time`."""
        n = len(items)
        d = run_time / (1 + lag_ratio * (n - 1))    # each item's fade, within LaggedStart
        into = WAVE_VISIBLE * d if n > 1 else 0.0
        name, gain, peak = LIST_ITEM
        for k in range(n):
            self.sfx(name, at=max(0.0, k * lag_ratio * d + into - peak), gain=gain)
        self.play(LaggedStart(*[FadeIn(m, shift=shift) for m in items], lag_ratio=lag_ratio),
                  *also, run_time=run_time)

    def play_cost(self, box, amount, run_time):
        """A cost (e.g. a vowel): scoreboard.money_out's "−$amount" popping out of
        `box` as it counts down, with the cash register as it starts (the user's call)."""
        from assets.scoreboard import money_out
        self.sfx(REGISTER[0], gain=REGISTER[1])
        self.play(money_out(box, amount), run_time=run_time)

    def play_bubble(self, bubble, *also, run_time, grow_time=None):
        """A speech bubble (scoreboard.guess_bubble) growing from its tail's tip, as in
        hangman, with the ping; `also`: animations to play alongside, over the whole
        `run_time`; the bubble grows over its first `grow_time` (default: all of it)."""
        grow = {} if grow_time is None else {
            "rate_func": squish_rate_func(smooth, 0, min(1, grow_time / run_time))}
        self.sfx(PING[0], gain=PING[1])
        self.play(GrowFromPoint(bubble, bubble.tip_dot.get_center(), **grow), *also,
                  run_time=run_time)

    def play_spin(self, view, wheel, pointers, rise, landing, seat, *also, spin_time,
                  settle, peak=2.0, rise_share=1.0, in_place=False, turns=None):
        """`seat` spins: the scoreboard view shrinks up as `wheel` (below the frame, placed
        by scoreboard.place_wheel; `rise` its rise) comes up already spinning, the last
        `spin_time` seconds of a regular spin, and stops with space `landing` under
        `seat`'s pointer; the play runs on `settle` seconds more as the flapper swings
        upright. scoreboard.spin_dims dims the other seats' pointers and boxes and, as it
        lands, the rest of the wheel; the wheel is put back to full first (off screen),
        so it can spin again. `also`: animations to play alongside, after the spin (e.g.
        a relabel, which reads the wheel's pose). Peg sounds from the start. `peak`: the
        spin's top speed, revs a second (2.5x a regular spin's 0.8, so more of it turns);
        `rise_share`: the share of the spin spent rising (all of it: it stops as it
        arrives).
        `in_place`: the view is already the wheel view (the last spin lost the turn and
        it stayed): the wheel spins from rest where it is, the whole spin in `spin_time`,
        and the last landing's dims lift as it starts (spin_dims). `turns`: its whole
        extra revolutions (Wheel.spin's; by default as many as `peak` gives)."""
        from assets.scoreboard import to_wheel_view, spin_dims
        from assets.wheel import REGULAR_SPIN
        total = spin_time + settle
        f = spin_time / total       # the spin's share of the play
        if in_place:
            moves = [wheel.spin(wheel.top_for(landing, seat), run_time=spin_time,
                                peak=peak, turns=turns,
                                rate_func=squish_rate_func(linear, 0, f))]
        else:
            wheel.undim()
            self.add(wheel, pointers)
            moves = [to_wheel_view(view, rate_func=squish_rate_func(smooth, 0, f)),
                     wheel.spin(wheel.top_for(landing, seat), run_time=spin_time,
                                full=REGULAR_SPIN, peak=peak, rise=rise,
                                rise_share=rise_share, riders=[pointers],
                                rate_func=squish_rate_func(linear, 0, f))]
        pointers.track(wheel)
        self.play(*moves,
                  *spin_dims(wheel, pointers, landing, seat, spin_time, total,
                             boxes=view.boxes),
                  *also,
                  run_time=total)
        for at in pointers.take_hits():
            self.sfx("peg", at=at, gain=-12)
        pointers.untrack()

    def play_return(self, view, wheel, pointers, rise, *also, run_time):
        """The wheel back down below the frame and the scoreboard view back to full
        screen, under the standard whoosh; `also`: animations alongside (e.g. take_wedge's
        move, which carries the landed wedge to the corner)."""
        from assets.scoreboard import from_wheel_view
        self.sfx(WHOOSH_SFX, at=max(0, run_time / 2 - WHOOSH_PEAK), gain=WHOOSH_GAIN)
        self.play(from_wheel_view(view), VGroup(wheel, pointers).animate.shift(-rise),
                  *also, run_time=run_time)

    def play_send(self, leaving, big, run_time):
        """Everything in `leaving` off the left as the TOTAL boxes `big`
        (scoreboard.total_boxes) come in from the right, under the standard whoosh."""
        from assets.scoreboard import OFF_LEFT
        self.sfx(WHOOSH_SFX, at=run_time / 2 - WHOOSH_PEAK, gain=WHOOSH_GAIN)
        self.play(leaving.animate.shift(OFF_LEFT), big.animate.shift(OFF_LEFT),
                  run_time=run_time)

    def play_bump(self, view, big, solver, final, *, bump_time, count_time):
        """The view's small boxes bump into the TOTAL boxes `big`: the big ones rise to
        the frame's vertical centre as the small ones slide in behind them, the others'
        ticking down to $0 on the way (only `solver` banks), with the letter thud as
        they meet; then the big ones count to `final` ({seat: money}), with the
        register. The small boxes are gone after."""
        from assets.scoreboard import SEATS, slide
        small = view.boxes
        small.set_z_index(-0.5)     # behind the big boxes, so each slides in under its own
        lift = UP * -big.get_y()    # the big boxes, up to the frame's vertical centre
        anims = [big.animate(rate_func=rush_into).shift(lift)]   # moving until they meet
        for s in SEATS:
            box, b = small.box(s), big.box(s)
            anims.append(slide(box, b.get_center() + lift - box.get_center(),
                               rate_func=rush_into))
            if s != solver:                 # their round money is lost: down to $0
                anims.append(box.count_anim(0, follow=True))
        self.sfx(LETTER_THUD[0], at=bump_time, gain=LETTER_THUD[1])    # as they meet
        # the register starts as the totals start counting, in the play after this one
        self.sfx(REGISTER[0], at=bump_time, gain=REGISTER[1])
        self.play(*anims, run_time=bump_time)
        for s in SEATS:
            small.box(s).end_count()
        self.play(*[big.box(s).count_anim(final[s]) for s in SEATS], run_time=count_time)
        for s in SEATS:
            big.box(s).end_count()
        # hidden behind the big boxes now, and they will move away: gone for good
        view.remove(small)
        self.remove(small, *small)

    def play_miss(self, view, letter, seat, *also, run_time):
        """`letter` is not in the puzzle: the wrong sound, as its box (scoreboard.miss_box)
        comes in from the right to the view's wrong letters and the turn passes to `seat`
        (scoreboard.pass_turn), together; `also`: animations alongside (e.g. the bubble
        leaving, the wedge leaving)."""
        from assets.scoreboard import miss_box, pass_turn
        box, rise = miss_box(view, letter)
        self.sfx(WRONG[0], gain=WRONG[1])
        self.play(rise, pass_turn(view.boxes, seat), *also, run_time=run_time)
        view.add_miss(box)
