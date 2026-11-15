"""Scene 19 -- the answer archive and the recap blog, in a browser window, over talking
head THB ("the American version has a comprehensive answer archive and a really good fan
blog providing extremely detailed summaries of almost every episode for decades"). Not in
Script.md's column 2: the user's ask (2026-11-15), numbered after the last content scene
as wordle's extra scenes were. Navy background.

Opens on the WoF Puzzle Compendium in the browser window, on from frame 0, and swipes to
the andynwof.wordpress.com homepage. Ends with the window on screen; the cut back to THB
is the edit's.

BEAT MAP
  a blog -- the Compendium slides left inside the window, the blog in from the right;
            address and tab title cross-fade

REUSE MAP
  browser window  bpkfigures/browser.py `browser_window` via assets/source_pages.py
                  `window`, sized as wordle's sponsor windows (WIN_W 13.2, 16:9 page)
  on at frame 0   wordle 23's setup_scene (the window added, no entrance)
  page-to-page    source_pages `swipe` (`BrowserWindow.swipe_to`), as wordle 20e's
                  `sponsor_pages.swipe` (20calendars.py:289), run_time 1.0
  swipe sound     WheelOfFortuneScene.whoosh_sfx: a whole page replaced by the next
  pages           assets/web_media: andynwof_home.png from assets/web_shots.py; the
                  Compendium is the USER'S screenshot (its robots.txt blocks Claude),
                  a grey STAND-IN until it lands (source_pages.COMPENDIUM)
  addresses/titles  each page's own (source_pages.PAGES)
"""
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from assets import source_pages


class Scene19(WheelOfFortuneScene):
    def setup_scene(self):
        self.win = source_pages.window(source_pages.COMPENDIUM)    # on from frame 0
        self.add(self.win)

    # a : the Compendium swipes to the blog's homepage
    @subscene
    def blog(self):
        self.whoosh_sfx(1.0)
        self.play(source_pages.swipe(self.win, "andynwof_home"), run_time=1.0)
