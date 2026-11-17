"""BONUS video graphics — no script. Each graphic is one @still method, added on
request ("make a table of ..."), and renders as one PNG.

Render from bonus/scenes/ with --stills so it lands in DaVinci:

    render 01a --stills

That copies the PNG to <repo>/edit_clips_bonus/ and imports it into the `Bonus`
bin of the open DaVinci project; a re-render refreshes it in place, including any
copy already on the timeline. The main video's edit_clips/ and bins are untouched.

Every number shown is READ from the pipeline's committed files, never typed in.

BEAT MAP (one line per graphic, in order):

REUSE MAP — every kind of still (title card, table, browser mockup, board, ...)
copies the MAIN VIDEO's own version of it, never a fresh design or a bpkfigures
default. Before the FIRST still of a kind, find that version in
animations/scenes/ (its background, sizes, colours, helper) and add a line:
  <kind> -> <main-video scene/asset it copies>: <what that fixes>
If the main video is mostly on one background, change the base class below to
the one that sets it.
"""
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))

from config import *

DATA = Path(__file__).resolve().parents[2] / "math" / "data" / "shared"


class Bonus(WheelOfFortuneScene):
    def setup_scene(self):
        pass
