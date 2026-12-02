"""Scene 98 -- the CREDITS, the reserved slot every video gives its credits (00 is the
part-title transitions, 99 the thumbnails, tests take 97 and down). Not in Script.md:
the user's ask (2026-11-21). Follows talking head THK at the very end, so the first card
is on screen from frame 0, and the video ends on a fade to the navy background.

The text is the user's, verbatim, one entry of CARDS per card. A second card would get
its own beat (the previous card cross-faded into it) before the fade, which stays last.

BEAT MAP
  a fade -- the card fades out, leaving the navy background

REUSE MAP
  card          bpkfigures/credits.py `credits_card`: labels right-aligned in bold
                ACCENT_GOLD, names left-aligned in white, every line on a shared baseline
  text size     30, this video's table text (04letter_patterns.py:125 CELL_SIZE)
  on at frame 0 after a talking head (shared rules, "How a scene STARTS")
  exit          a plain FadeOut, no sound: the poof is for QUICK fades, and this is the
                video's ending
"""
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from bpkfigures.credits import credits_card

CARDS = [
    [
        ("Created By", ["Patrick Liscio", "patreon.com/cw/BallparkFigures"]),
        ("Music and Sounds", ["@6884", "6884.bandcamp.com", "patreon.com/cw/stefano6884"]),
        ("Special Thanks To", ["Daniel Khasanov", "Jeremy Frank", "@wayoshi"]),
    ],
]


class Credits(WheelOfFortuneScene):
    def setup_scene(self):
        self.card = credits_card(CARDS[0])                         # on from frame 0
        self.add(self.card)

    # a : the card fades out, leaving the navy background
    @subscene
    def fade(self):
        self.play(FadeOut(self.card), run_time=1.0)
        self.card = None
