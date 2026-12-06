"""Scene 99 (bonus) — the bonus video's YouTube thumbnail (static, NOT animated).

    render 99a              # 4K PNG, the upload asset (media/images/99thumbnails/2160p/)
    render 99a --fast       # quick low-res check

Render the main video's no-logo thumbnail first (animations/scenes: `render 99b`): it
is the small copy here.

BEAT MAP
  a from_footage — a frame of the user from the bonus footage (FRAME_CLIP at
                   FRAME_SECONDS, picked from a contact sheet), full frame; the main
                   video's thumbnail without its logo, a third of the frame's width, in
                   the top-right corner, no border; the Insignificant Figures logo in the
                   top-left (the user, 2026-12-06)
  b from_footage_big — a with the main thumbnail at 2/5 of the frame's width (the user,
                   comparing)

REUSE MAP
  everything    bpkfigures.bonus_thumbnail.bonus_thumbnail (the template for every
                bonus thumbnail): video_frame, the inset, logo_mark.corner_insignificant
  small copy    animations/scenes/99thumbnails.py b, beating_the_odds_plain
"""
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))

from config import *
from bpkfigures.bonus_thumbnail import bonus_thumbnail

BONUS = Path(__file__).resolve().parent.parent
FOOTAGE = BONUS / "footage"
MAIN_THUMB = (BONUS.parent / "animations" / "scenes" / "media" / "images" / "99thumbnails"
              / "2160p" / "99b_beating_the_odds_plain.png")

# a: the user's pick from the contact sheet (#4)
FRAME_CLIP, FRAME_SECONDS = "B_data.mov", 162.0


class Thumbnails(WheelOfFortuneScene):

    # a : the user from the footage, the main thumbnail top right, the logo top left
    @thumbnail
    def from_footage(self):
        self.add(bonus_thumbnail(FOOTAGE / FRAME_CLIP, FRAME_SECONDS, MAIN_THUMB))

    # b : a with the main thumbnail at 2/5 of the frame's width
    @thumbnail
    def from_footage_big(self):
        self.add(bonus_thumbnail(FOOTAGE / FRAME_CLIP, FRAME_SECONDS, MAIN_THUMB,
                                 inset_width=2 / 5))
