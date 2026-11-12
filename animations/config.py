from bpkfigures.scene import *

# The wheel's outer ring and the pegs on it.
WHEEL_SILVER = "#D8D8D8"       # silver wedges (PRIZE, the $5,000 Top Dollar): lighter
RING_SILVER = "#C0C0C0"        # the ring round the wheel
PEG_GRAY = "#3A3A3A"
HUB_TEAL = "#127070"        # the wheel's centre
WHEEL_PINK = "#FF7EB6"      # the light palette has no pink; this matches its brightness
TD_MAGENTA = "#B5429E"      # the $3,500 Top Dollar, sampled from a photo of the S44 wheel
# The 1983 wheel's $1,000: a lighter green (the user's call, 2026-11-06; its olive spaces
# take LIGHT_GREEN, and every other 1983 colour reuses the S44 wheel's). LIGHT_GREEN 45%
# to white.
WHEEL_PALE_GREEN = "#95EAB6"
BLACK_BACKING = "#808080"   # behind a black (BANKRUPT) space, so it fades to grey when the
                            # wheel dims, not toward the navy (the user's call, 2026-11-04)


# The puzzle board.
BOARD_GREEN = "#2E8B4A"        # an empty tile
BOARD_SLIVER = "#8FD9A0"       # the light green between the tiles' black borders
BOARD_GOLD = "#F2C230"         # the pill-shaped frame round the board
LETTER_GREEN = "#1D7A3B"       # a dark green letter on a white tile: the letters a word adds
                               # to its pattern (04's table; the user asked for darker than
                               # BOARD_GREEN, then, 2026-11-10, a little less dark than the
                               # first #17552B, which read as black)
INFERRED_FILL = "#C5F4D7"      # a predicted letter's tile behind LETTER_GREEN (16f): LIGHT_GREEN
                               # 70% to white, paler than WHEEL_PALE_GREEN's 45% (the user)
LIGHT_TEAL = "#3FD0C4"         # a teal at the light palette's brightness: in place of
                               # LIGHT_BLUE in every multi-part bar and pie (the user,
                               # 2026-11-06), since LIGHT_BLUE is the board's own blue (its
                               # frame and a lit tile), so a word tinted it reads as lit
# A puzzle's words, word 1 first: their tiles and their parts of a stacked bar (gold / pink /
# teal, the user's; 03 and 05)
WORD_COLORS = [ACCENT_GOLD, ManimColor(WHEEL_PINK), ManimColor(LIGHT_TEAL)]


# Sound settings (effects, gains, peaks, the pie sounds) are in sounds.py, which the
# snapshot cache leaves out of its key: see that file.
from sounds import *



class WheelOfFortuneScene(BpkScene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        super().construct()

    def play_solve(self, board, step, run_time=None, also=(), tada=True):
        """The puzzle on `board` solved: every letter not yet shown appears, left to
        right, `step` seconds apart (no blue lead-in), each with the letter thud, and
        SOLVE_SFX as the first appears. `run_time` (default: the letters' own timetable)
        scales the whole thing. `also`: animations to play alongside (e.g. turn_undim).
        `tada=False`: the thuds only, no SOLVE_SFX (01k, the user's call)."""
        reveal = board.reveal_rest(run_time, lit=False, step=step)
        for t in reveal.show_times:
            self.sfx(LETTER_THUD[0], at=t, gain=LETTER_THUD[1])
        if tada:
            self.sfx(SOLVE_SFX, gain=SOLVE_GAIN)
        self.play(reveal, *also, run_time=reveal.run_time)

    def play_items(self, items, *also, run_time, lag_ratio=0.12, shift=UP * 0.3,
                   sound=True):
        """List items showing up: each fades in, rising by `shift`, one after another
        (LaggedStart, `lag_ratio`), as the tables in 03 and 04 do, with LIST_ITEM for
        each item (the user's call: every list item gets the sound). A lone item's sound
        plays as its fade starts. In a WAVE (several items, overlapping fades) each plays
        WAVE_VISIBLE of the way into its item's fade, when the row can be seen: at its
        start, the sound ran ~0.35s ahead of the rows (03e/03r, the user's call).
        `also`: animations alongside, over the whole `run_time`. `sound=False`: no
        LIST_ITEM (08r-s, the user: the row comes in under another sound)."""
        n = len(items)
        d = run_time / (1 + lag_ratio * (n - 1))    # each item's fade, within LaggedStart
        into = WAVE_VISIBLE * d if n > 1 else 0.0
        name, gain, peak = LIST_ITEM
        for k in range(n if sound else 0):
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

    # Sounds for a move, called just before its play. Promoted from 03's and 05's private
    # copies (which keep theirs) when 06 needed them too.
    def whoosh_sfx(self, run_time):
        """A BIG move: a whole frame sent off as the next comes on. WHOOSH, loudest
        mid-move."""
        self.sfx(WHOOSH_SFX, at=max(0, run_time / 2 - WHOOSH_PEAK), gain=WHOOSH_GAIN)

    def quick_whoosh_sfx(self, run_time):
        """A smaller move: one element (a title, a tier list, a board) coming on or going
        off. QUICK_WHOOSH, loudest mid-move (the user's call, 2026-11-06)."""
        self.sfx(QUICK_WHOOSH_SFX, at=max(0, run_time / 2 - QUICK_WHOOSH_PEAK),
                 gain=QUICK_WHOOSH_GAIN)

    def move_sfx(self, run_time):
        """A move with no sound of its own: MOVE, loudest mid-move."""
        name, gain, peak = MOVE
        self.sfx(name, at=max(0, run_time / 2 - peak), gain=gain)

    def bars_up_sfx(self, step=0):
        """Bars going up: BAR_UP, `step` 2-semitone steps up, starting as the bars start."""
        name, gain, _ = BAR_UP[step]
        self.sfx(name, gain=gain)

    def play_spin(self, view, wheel, pointers, rise, landing, seat, *also, spin_time,
                  settle, peak=2.0, rise_share=1.0, in_place=False, turns=None, land=0.0,
                  ease=None):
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
        extra revolutions (Wheel.spin's; by default as many as `peak` gives).
        `land`: where in the space it stops (Wheel.spin's: -0.5 to 0.5, +1/3 the first
        third the pointer reaches); `ease`: Wheel.spin's, larger to creep longer at the
        end (default SPIN_EASE). Added for 08d; the defaults change nothing."""
        from assets.scoreboard import to_wheel_view, spin_dims
        from assets.wheel import REGULAR_SPIN
        total = spin_time + settle
        f = spin_time / total       # the spin's share of the play
        shape = {"land": land} if ease is None else {"land": land, "ease": ease}
        if in_place:
            moves = [wheel.spin(wheel.top_for(landing, seat), run_time=spin_time,
                                peak=peak, turns=turns, **shape,
                                rate_func=squish_rate_func(linear, 0, f))]
        else:
            wheel.undim()
            self.add(wheel, pointers)
            moves = [to_wheel_view(view, rate_func=squish_rate_func(smooth, 0, f)),
                     wheel.spin(wheel.top_for(landing, seat), run_time=spin_time,
                                full=REGULAR_SPIN, peak=peak, rise=rise,
                                rise_share=rise_share, riders=[pointers], **shape,
                                rate_func=squish_rate_func(linear, 0, f))]
        pointers.track(wheel)
        self.play(*moves,
                  *spin_dims(wheel, pointers, landing, seat, spin_time, total,
                             boxes=view.boxes),
                  *also,
                  run_time=total)
        for at in pointers.take_hits():
            self.sfx(PEG[0], at=at, gain=PEG[1])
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
        """`solver`'s small box bumps into its TOTAL box in `big`: the big ones rise to
        the frame's vertical centre as the solver's slides in behind its own, with the
        letter thud as they meet, while the other small boxes stay where they are,
        ticking down to $0 (only `solver` banks) as they fade out (the user, 2026-11-12);
        then the big ones count to `final` ({seat: money}), with the register. The small
        boxes are gone after."""
        from assets.scoreboard import SEATS, slide
        small = view.boxes
        small.set_z_index(-0.5)     # behind the big boxes, so each slides in under its own
        lift = UP * -big.get_y()    # the big boxes, up to the frame's vertical centre
        anims = [big.animate(rate_func=rush_into).shift(lift)]   # moving until they meet
        for s in SEATS:
            box, b = small.box(s), big.box(s)
            if s == solver:
                anims.append(slide(box, b.get_center() + lift - box.get_center(),
                                   rate_func=rush_into))
                continue
            # their round money is lost: down to $0 where they are, fading as it counts.
            # The readout is rebuilt each frame at full opacity, so its fade is an updater
            # added after the count's.
            anims.append(box.count_anim(0))
            fade = {"a": 0.0}

            def step(m, a, fade=fade):
                fade["a"] = a
                m.set_opacity(1 - a)
            anims.append(UpdateFromAlphaFunc(box, step))
            box.counter.mob.add_updater(lambda m, fade=fade: m.set_opacity(1 - fade["a"]))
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


class WheelOfFortune3DScene(WheelOfFortuneScene, ThreeDScene):
    """A scene with a 3D camera (bpkfigures.three_d). With the camera straight overhead it
    renders like any 2D scene, so a scene that turns 3D partway (06) is one of these from the
    start. BpkScene saves the 3D camera into each snapshot."""
