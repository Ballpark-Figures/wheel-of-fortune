"""This video's SOUND SETTINGS: which effect, how loud, where it peaks. Imported by
config.py (`from sounds import *`), so every scene sees these names as before.

They live apart from config.py because a sound cannot change what is on screen: the
snapshot cache (bpkfigures/scene.py) leaves a file named sounds.py, and the names it
defines, out of its key, so retuning a sound no longer throws away every scene's
snapshots (the user, 2026-11-05: 03a and 03b rebuilt after a bubble timing changed).
The per-clip skip key (bpkfigures/render.py) still covers this file, so a changed
sound does re-render the clips that play it.

ONLY SOUND SETTINGS GO HERE. Anything that affects a frame belongs in config.py; put it
here and an edit to it would leave stale snapshots behind.
"""

# Whooshes, as wordle plays them (wordle/animations/assets/stacks_view.py). Each is placed
# so its loudest moment lands at the middle of the move: at=run_time/2 - its PEAK.
WHOOSH_SFX = "whoosh"           # the standard whoosh, under a big move
WHOOSH_GAIN = -17.0
WHOOSH_PEAK = 0.5               # s into the file where it is loudest
QUICK_WHOOSH_SFX = "whoosh-mids"    # the short one
QUICK_WHOOSH_GAIN = -17.0
QUICK_WHOOSH_PEAK = 0.20


# A puzzle being solved: every solve in this video plays SOLVE_SFX as its letters start
# to show, over the letter thud for each one (the user's call, 2026-11-04). Use play_solve.
SOLVE_SFX = "tada"
SOLVE_GAIN = -15.0              # was -10; the user: 5 dB quieter, 2026-11-12
LETTER_THUD = ("thud", -18.0)   # (name, gain): a tile showing its letter
GLOCK = ("glock", -15.0)        # (name, gain): a tile lighting up, the letter ding (was -10,
                                # typed in at each call; the user: 5 dB quieter, 2026-11-12)
PEG = ("peg", -12.0)           # (name, gain): each peg the flapper hits in a spin, play_spin
                                # and the bonus wheel (14c)
REGISTER = ("register", -12.0)  # (name, gain): a box counting, as 01h's (COUNT_GAIN)
WRONG = ("error", -5.0)         # (name, gain): a letter not in the puzzle (the user's
                                # Error, Wrong, Negative 02, 2026-11-05, over Code Fail 06)
LOSE_A_TURN = ("lose-turn", -5.0)   # (name, gain): a spin landing on LOSE A TURN (the
                                    # user's Code Fail 09, 2026-11-05)
BANKRUPT = ("bankrupt-whistle", -5.0)   # (name, gain): a spin landing on BANKRUPT (the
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
#   pie built slice by slice climbs and one that grows in one go plays the lowest. 21 dB
#   under the library level (10, then 11 down, the user 2026-11-12); peaks measured, s into each file;
# - an eaten wedge (resize_sectors): the second swish (swish-close), 21 dB under the
#   library level, its loudest moment (measured, 0.14s into the file) at the middle.
# (Tried before: swish-open alone; the four pops pop-rise-1..4; and in 04 only the
#  Bright Chime chime1-up0..12, all still in the library.)
PIE_OPEN = [("swish-open-down2", -21.0, 0.299), ("swish-open", -21.0, 0.266),
            ("swish-open-up2", -21.0, 0.239), ("swish-open-up4", -21.0, 0.214),
            ("swish-open-up6", -21.0, 0.189), ("swish-open-up8", -21.0, 0.167)]
PIE_EAT = ("swish-close", -21.0, 0.14)
# A bar chart's bars going up (the user's call, 2026-11-06): "Games, Video, Retro, Ascend,
# Climb, Jump, Synthesized" (ascend), loudest 0.05s in, fading over 0.85s. It replaced the
# last bubble of "Water, Bubbles, Bubble Burst, Drip" (2026-11-05), still in the library.
# Bars that grow in several steps (03g, word by word) climb 2 semitones a step,
# tape-style, as the pies; bars going DOWN (03e) play it reversed (ascend-rev), loudest
# at its end. Each sound STARTS with the bars, whose run_time is the sound's length
# (0.85s, 0.76s, 0.67s; the user's call, 2026-11-06, over the earlier loudest-mid-motion
# placement), so the two end together. 19 dB under the library level (10, as the pie swishes, then 9 down, the user 2026-11-12)
# (a guess, by analogy). Peaks are kept for reference; the bars no longer use them.
BAR_UP = [("ascend", -19.0, 0.05), ("ascend-up2", -19.0, 0.045),
          ("ascend-up4", -19.0, 0.04)]
BAR_DOWN = ("ascend-rev", -19.0, 0.835)    # (name, gain, peak), as BAR_UP
# a bar lowered a second time (07l, the user's call 2026-11-07): BAR_DOWN 2 semitones
# down, 0.95s
BAR_DOWN2 = ("ascend-rev-down2", -19.0, 0.93)
# Something moving that has no sound of its own (the user's call, 2026-11-05): the FIFTH
# whoosh of "Designed, Whoosh, Tonal Whoosh Bubbly Resonance Tonal 01" (the user swapped
# it for the first), loudest 0.355s in,
# placed so that lands at the middle of the move. 03c, e, i, p and s. At the standard
# whoosh's level (a guess, by analogy).
MOVE = ("tonal-whoosh", -14.0, 0.355)     # (name, gain, peak)
# A line being drawn on a chart (the user's call, 2026-11-06): the first stroke of
# "Objects, Writing, Pen, Marker, Write, Medium", 0.70s. It starts with the line, whose
# run_time is the sound's length, so the two end together (as BAR_UP). 06s. At
# the bars' level (a guess, by analogy).
LINE_DRAW = ("marker", -16.0, 0.70)        # (name, gain, length; 6 dB down 2026-11-12, the user)
# The triangle's two legs (the user's call, 2026-11-06): the two short marker ticks back to
# back near 12s in the same recording, one per leg, each starting with its leg, whose
# run_time is the tick's length. 06x. Gain as LINE_DRAW.
TRI_DRAW = [("marker-tick1", -16.0, 0.26), ("marker-tick2", -16.0, 0.24)]   # (name, gain, length; 6 dB down 2026-11-12)
# The 50% line (the user's call, 2026-11-06): the first of the two marks near 14s in the
# same recording, 0.24s, starting with the line, whose run_time is its length. 06v.
LINE50_DRAW = ("marker-stroke", -16.0, 0.24)   # (name, gain, length; 6 dB down 2026-11-12)
LIST_ITEM = ("tut", -14.0, 0.0) # (name, gain, peak): a list item showing up (14 dB down, 2026-11-12; the user's
                                # "Voices, Reaction, Tut, Single 01", 2026-11-05); played
                                # by play_items as each item's fade starts
WAVE_VISIBLE = 1 / 3            # in a wave of list items, each sound this far into its
                                # item's fade, when the item shows (play_items)
from bpkfigures.pie_chart import set_sounds as _pie_sounds
_pie_sounds(open=PIE_OPEN, eat=PIE_EAT)
