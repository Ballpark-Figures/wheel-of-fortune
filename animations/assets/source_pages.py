"""The two source pages shown in scene 19's browser window, over THB: the WoF Puzzle
Compendium (the "comprehensive answer archive") and andynwof's recap blog ("a really
good fan blog").

One place for every page's screenshot, address and tab title, and for the window they
sit in; the same shape as wordle's `assets/sponsor_pages.py`.

Screenshots are `web_media/<name>.png`:
  * `andynwof_home` is made by `assets/web_shots.py` (recipe `andynwof_home`);
  * `compendium` is the USER'S OWN screenshot. Claude must not capture that site: its
    robots.txt blocks Claude by name (CLAUDE.md, Data sources).
Until `compendium.png` exists the window shows a flat grey STAND-IN
(`web_media/compendium_standin.png`, made by `make_standin()`), with the site's domain
as the address and a tab title reading STAND-IN. Both are replaced from the user's
screenshot.
"""
from pathlib import Path

from bpkfigures.browser import browser_window

MEDIA = Path(__file__).resolve().parent / "web_media"

# as wordle's sponsor windows: a 16:9 page plus browser.py's tab strip and toolbar is
# 0.6085 x its width tall, so 13.2 wide is 8.03 tall in the 9-tall frame
WIN_W = 13.2
ASPECT = 9 / 16

COMPENDIUM = "compendium" if (MEDIA / "compendium.png").exists() else "compendium_standin"

# screenshot -> (address, tab title): each the page's own
PAGES = {
    # STAND-IN until the user's screenshot: the domain, and a title that says it is a
    # stand-in (browser.py cannot draw an empty title) -- both FLAGGED
    "compendium_standin": ("buyavowel.boards.net", "STAND-IN: user's Compendium screenshot"),
    # the user's Firefox screenshot, 2026-11-15, cropped to the page (rows 237-2181 of
    # 3456x2234) and scaled to 1920x1080. Address as its bar showed it, less the
    # `?utm_source=google&utm_medium=organic` tracking tail. Its tab cut the title to
    # "Wheel of Fortune Puzzle Compe..."; the rest is completed, not read.
    "compendium":         ("buyavowel.boards.net/page/compendium",
                           "Wheel of Fortune Puzzle Compendium"),
    # read off the live page by web_shots.py, 2026-11-15
    "andynwof_home":      ("andynwof.wordpress.com",
                           "WHEEL of FORTUNE with Andy Nguyen – The One Place for Everything Wheel"),
}


def _image(name):
    return str(MEDIA / f"{name}.png")


def window(name):
    """The browser window, showing page `name`, centred on the frame."""
    url, title = PAGES[name]
    return browser_window(url, title, image=_image(name), width=WIN_W, aspect=ASPECT)


def swipe(win, name):
    """The window's page slides left to page `name` (an Animation; the caller's play
    sets its run_time)."""
    url, title = PAGES[name]
    return win.swipe_to(_image(name), url, title)


def make_standin():
    """Write the flat grey 1920x1080 stand-in page (run once; not committed)."""
    from PIL import Image
    Image.new("RGB", (1920, 1080), (128, 128, 128)).save(MEDIA / "compendium_standin.png")


if __name__ == "__main__":
    make_standin()
