"""Screenshot the pages shown in this video's browser mocks (scene 19, over THB).

    .venv/bin/python animations/assets/web_shots.py            # every recipe
    .venv/bin/python animations/assets/web_shots.py --list     # the recipes

The engine is `bpkfigures/web_shots.py` (ads blocked, 1920x1080, a point-in-time
capture of the live site); this file holds only the recipes. Output goes to
`animations/assets/web_media/<name>.png`.

The Puzzle Compendium (buyavowel.boards.net) is NOT a recipe and must never become one:
its robots.txt blocks Claude by name (see CLAUDE.md, Data sources). Its screenshot is
the user's own, `web_media/compendium.png`.
"""
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parents[3]))   # the umbrella, for bpkfigures

from bpkfigures.web_shots import main

OUT = Path(__file__).resolve().parent / "web_media"

# name -> (url, [steps], {options}); see bpkfigures/web_shots.py for both
RECIPES = {
    # andynwof's recap blog, its homepage as a visitor sees it (light), with the cookie
    # banner across the bottom HIDDEN (not accepted): Jetpack's EU cookie-law widget
    "andynwof_home": ("https://andynwof.wordpress.com/",
                      [("hide", ".widget_eu_cookie_law_widget")], {"scheme": "light"}),
    # the bonus video's card: the newest episode recap when captured (2026-11-18, read
    # from the WordPress API's newest post in "Season 44"), as the homepage is captured
    "andynwof_recap": ("https://andynwof.wordpress.com/2026/11/17/wof-recap-november-17-2026/",
                       [("hide", ".widget_eu_cookie_law_widget")], {"scheme": "light"}),
    # the bonus video's cards (2026-11-18): the user's links
    # the cookie dialog dismissed with its least-consent button
    "bandcamp_6884": ("https://6884.bandcamp.com/", [("text", "Accept necessary only")],
                      {"scheme": "light"}),
    # The Washington Post's 2015 "How to win Wheel of Fortune" is NOT a recipe: its archive.is
    # copy serves a CAPTCHA to automated browsers (2026-11-18), so the screenshot is the user's
}

if __name__ == "__main__":
    main(RECIPES, OUT)
