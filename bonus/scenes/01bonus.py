"""BONUS video graphics — no script. Each graphic is one @still method, added on
request, and renders as one PNG.

Render from bonus/scenes/ with --stills so it lands in DaVinci:

    render 01a --stills

That copies the PNG to <repo>/edit_clips_bonus/ and imports it into the `Bonus`
bin of the open DaVinci project; a re-render refreshes it in place, including any
copy already on the timeline. The main video's edit_clips/ and bins are untouched.

Every number shown is READ from bonus/cards_cache.json, written by bonus/cards_data.py
from the math/ pipeline, never typed in.

BEAT MAP (one line per graphic, in the video's order; [NOT BUILT] slots raise until
built, so every letter is fixed from the start):
  a   wheel_of_fortune   — title card "Wheel of Fortune"
  b   the_data           — title card "The Data"
  c   compendium         — the Puzzle Compendium page (scene 19's window)
  d   compendium_answers — the Compendium's Season 44 answer list (the user's screenshot,
                           2026-11-18)
  e   blog               — andynwof's blog homepage (scene 19's window)
  f   blog_recap         — andynwof's newest episode recap, 2026-11-17 (web_shots.py)
  g   first_guess        — title card "First Guess Analysis"
  h   letter_rankings    — letters by % of puzzles holding them | by % of all letters
  i   first_choice       — every consonant that is sometimes the model's first choice, %
                           of puzzles (consonants only: the user, 2026-11-18)
  j   tossups            — title card "Toss-Up Rounds"
  k   letter_patterns    — title card "Letter Patterns"
  l   letters_by_length  — 03e's table with its %s: top 5 letters per word length
  m   words_by_length    — top 5 words per word length, under 1% left out
  n   words_one_letter   — whole words, one letter called: pattern, top word, %
  o   parts_one_letter   — starts, endings, middles, one letter called: the same
  p   next_one_letter    — [NOT BUILT] whole words, one letter called: the next letter
  q   next_parts_one_letter — starts, endings, middles: the next letter
  r   word_pairs         — whole words, one letter called: the top two words
  s   part_pairs         — starts, endings, middles: the top two
  t   tier_title         — title card "Alphabet Tier List"
  u   tier_list          — 05f's last frame
  v   categories_title   — title card "Puzzle Categories"
  w   category_counts    — categories with 50+ puzzles, # Appearances (categories.ipynb)
  x   category_letters   — the same categories, top 5 letters by % of puzzles
  y   same_letter        — SAME LETTER puzzles by the letter most words start with
  z   crossing_letters   — letters on crossword crossing squares (printed grids)
  za  vowels_title       — title card "Vowels and Consonants"
  zb  vowel_losses       — 07l's last frame (the blue stacked bar)
  zc  strategies         — 07w's last frame (every strategy)
  zd  strategies_median  — 07x's last frame (median consonant earnings)
  ze  solve_title        — title card "When to Solve Puzzles"
  zf  solve_chance       — 06t's last frame (the chart and its logistic line)
  zg  solve_chance_3d    — 06v's last frame (the 3D chart and its fitted surface)
  zh  wordle_before      — the Wordle video's 11d last frame (I_I_Y, B_F_T)
  zi  wordle_after       — its 11f last frame (ICILY, BEFIT)
  zj  wheel_values       — 07h's last frame (Season 44, both inflation lines)

FRAMES (u, zb-zj): bonus/frames/*.png, each the last frame of that beat's newest 1080p
render (`render <beat> --frames -0.02 --extract`; the Wordle two by ffmpeg from its
11d/11f renders), copied 2026-11-18. A copy, so a later change to the beat does not reach
it: re-extract and copy, then re-render the card.

REUSE MAP — every kind of still copies the MAIN VIDEO's own version of it.
  background  -> WheelOfFortuneScene's navy (BG_COLOR), as every main scene
  title card  -> wordle/bonus/scenes/01bonus.py `_title_card` (yahtzee 00transitions'
                 `_card`; this video has no title cards): crisp_text BOLD white, built at
                 TITLE_BASE_FS and scaled by TITLE_SCALE, centred
  table title -> 03i/04a/05f's: crisp_text TITLE_SIZE bold white at TITLE_Y
  browser     -> animations/assets/source_pages.py `window` (scene 19), its WIN_W and
                 ASPECT for the two new pages
  table       -> 03e/04b's hand-laid rows: puzzle tiles from assets/tiles.py (`tiles`,
                 TABLE_TILE 0.55), white crisp_text CELL_SIZE 30, row pitch 0.8,
                 bpkfigures.table `row_stripes` behind (03e); the whole then scaled down
                 to fit (assets/tiles `fits` checks it)
  patterns    -> 04b's: pattern tiles, the word with the letters the pattern does not
                 show in ADDED_COLOR (config LETTER_GREEN); a start/ending/middle has
                 04j's faded dotted tiles on its open side(s) (04letter_patterns.py
                 `_dotted`, loaded by path)
  letters     -> 03e's: a letter tile in its vowel/consonant colour (03's `_letter_color`)
  category table -> 14f's: category names white crisp_text, bold column headings
  a chart from the video -> that beat's own render, its last frame (FRAMES above)
"""
from pathlib import Path
import importlib.util
import math
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))

from config import *
from bpkfigures.table import row_stripes
from bpkfigures.browser import browser_window
from assets.tiles import tiles, fits
from assets import source_pages

import cards_data

DATA = cards_data.load()
SCENES = Path(__file__).resolve().parents[2] / "animations" / "scenes"


def _scene(name, file):
    spec = importlib.util.spec_from_file_location(name, SCENES / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


P04 = _scene("letter_patterns_04", "04letter_patterns.py")
P03 = P04.P03

# title cards: wordle bonus's (yahtzee 00transitions') values, carried over verbatim
TITLE_BASE_FS = 20     # built at this (under the crisp_text wrap threshold)...
TITLE_SCALE = 3.0      # ...then scaled to its final size

TITLE_Y, TITLE_SIZE = 3.5, 44          # 03i's table title
TABLE_TILE = 0.55                      # 03e's table tile
CELL_SIZE = 30                         # 03's table text
PITCH = 0.8                            # 03e's row pitch
COL_GAP = 0.35                         # between a row's cells
PCT_BUFF = 0.15                        # tiles.py's: a % right of its tiles
BLOCK_GAP = 1.0                        # between side-by-side blocks of one table
PANEL_GAP = 1.6                        # between two different tables on one card
STRIPE_PAD = 0.3                       # 03e's
MARGIN = 0.3                           # the table's clearance from the frame's edges
TITLE_CLEAR = 0.45                     # under the title
HEAD_SIZE = 30                         # a column heading: CELL_SIZE, bold
MAX_BLOCKS = 4
ADDED_COLOR = P04.ADDED_COLOR
DASH = "–"                             # bonus_analysis.DASH: a start's/ending's open side

# FLAGGED: titles and headings are Claude's wording, from the user's descriptions
TITLES = {
    "first_choice": "The Algorithm's First Choice",
    "letters_by_length": "Top Letters by Word Length",
    "words_by_length": "Top Words by Word Length",
    "words_one_letter": "Words, One Letter Called",
    "parts_one_letter": "Starts, Endings and Middles, One Letter Called",
    "next_parts_one_letter": "Next Letter: Starts, Endings and Middles",
    "word_pairs": "Top Two Words, One Letter Called",
    "part_pairs": "Top Two Starts, Endings and Middles",
    "category_letters": "Top 5 Letters by Category",
    "same_letter": "SAME LETTER: The Letter",
    "crossing_letters": "Crossword: Crossing Letters",
}
CAT_HEADS = ("Category", "# Appearances")      # the user's "# Appearances"; Category 14f's
CATS = DATA["categories"]
FRAMES = Path(__file__).resolve().parent.parent / "frames"
RANK_HEADS = ("% of Puzzles", "% of All Letters")


def _pct(v, places):
    return f"{v:.{places}f}%"


def _text(s, bold=False, size=CELL_SIZE):
    return crisp_text(s, font_size=size, color=WHITE, **({"weight": BOLD} if bold else {}))


def _letter(l):
    """03e's letter tile, in its vowel / consonant colour."""
    t = tiles(l, TABLE_TILE)
    t.cells[0][1].set_color(P03._letter_color(l))
    return t


def _with_pct(mob, v, places):
    """tiles.cell's shape: the tiles, the % PCT_BUFF to their right."""
    return VGroup(mob, _text(_pct(v, places)).next_to(mob, RIGHT, buff=PCT_BUFF))


def _pattern(key):
    """A pattern's tiles; a start, ending or middle with 04's faded dotted tiles on each
    open side, the furthest the most faded."""
    core = key.strip(DASH)
    word = tiles(core, TABLE_TILE)
    pitch = word.cells[1].get_x() - word.cells[0].get_x() if len(core) > 1 else \
        (P04.TILE_W + P04.TILE_GAP) * TABLE_TILE
    g = VGroup()
    for open_, end, side in ((key.startswith(DASH), word.cells[0], LEFT),
                             (key.endswith(DASH), word.cells[-1], RIGHT)):
        if not open_:
            continue
        for k, fade in enumerate(reversed(P04.DOT_FADES)):        # nearest first
            d = P04._dotted(TABLE_TILE, fade)
            d.shift(end.get_center() + side * pitch * (k + 1) - d.cells[0].get_center())
            g.add(d)
    return VGroup(g, word)


def _fill(key, word):
    """What is behind a pattern, 04b's way: its letters the pattern does not show in
    ADDED_COLOR."""
    core = key.strip(DASH)
    t = tiles(word, TABLE_TILE)
    for cell, ch in zip(t.cells, core):
        if ch == "_" and len(cell) > 1:
            cell[1].set_color(ADDED_COLOR)
    return t


def _block(rows, aligns, head=None, heads=None):
    """Rows of cells laid in columns (each column's cells LEFT or RIGHT aligned), row
    pitch PITCH, 03e's stripes behind every other row; `head` a bold heading over it;
    `heads` a bold heading per column (14f's table), aligned as its column."""
    if heads is not None:
        rows = [[_text(h, bold=True, size=HEAD_SIZE) for h in heads]] + rows
    n_cols = max(len(r) for r in rows)
    widths = [max((r[c].width for r in rows if c < len(r)), default=0) for c in range(n_cols)]
    xs, x = [], 0.0
    for w in widths:
        xs.append(x)
        x += w + COL_GAP
    g, ys = VGroup(), []
    for i, r in enumerate(rows):
        y = -i * PITCH
        ys.append(y)
        for c, cell in enumerate(r):
            if np.array_equal(aligns[c], LEFT):
                cell.move_to([0, y, 0]).align_to(np.array([xs[c], 0, 0]), LEFT)
            else:
                cell.move_to([0, y, 0]).align_to(np.array([xs[c] + widths[c], 0, 0]), RIGHT)
            g.add(cell)
    left, right = g.get_left()[0] - STRIPE_PAD, g.get_right()[0] + STRIPE_PAD
    if heads is not None:
        ys = ys[1:]                     # the stripes start under the headings
    stripes = row_stripes(ys, left, right, PITCH)
    stripes.set_z_index(-1)
    out = VGroup(stripes, g)
    if head is not None:
        h = _text(head, bold=True, size=HEAD_SIZE).next_to(g, UP, buff=PITCH / 2)
        out.add(h)
    return out


def _split(rows, k):
    per = math.ceil(len(rows) / k)
    return [rows[i:i + per] for i in range(0, len(rows), per)]


def _region(title):
    top = (title.get_bottom()[1] - TITLE_CLEAR) if title else config.frame_y_radius - MARGIN
    return 2 * (config.frame_x_radius - MARGIN), top - (-config.frame_y_radius + MARGIN), top


def _placed(group, title, what):
    """`group` scaled down (never up) to the region under `title`, centred in it."""
    w, h, top = _region(title)
    s = min(1.0, w / group.width, h / group.height)
    group.scale(s)
    group.move_to([0, top - h / 2, 0])
    return fits(group, what)


def _table(rows, aligns, title, what, heads=None):
    """One table, split into the number of side-by-side blocks (1..MAX_BLOCKS) that lets
    it be drawn biggest in the region; `heads` repeated over every block."""
    best = None
    for k in range(1, min(MAX_BLOCKS, len(rows)) + 1):
        blocks = VGroup(*[_block(r, aligns, heads=heads) for r in _split(rows, k)]).arrange(
            RIGHT, buff=BLOCK_GAP, aligned_edge=UP)
        w, h, _ = _region(title)
        s = min(w / blocks.width, h / blocks.height)
        if best is None or s > best[0]:
            best = (s, blocks)
        rows = [[c.copy() for c in r] for r in rows]       # fresh cells for the next try
    return _placed(best[1], title, what)


class Bonus(WheelOfFortuneScene):
    def setup_scene(self):
        pass

    # ── kinds of still ────────────────────────────────────────────────────────
    def _title_card(self, name):
        """A title card: wordle bonus's `_title_card`, white on the navy."""
        self.add(crisp_text(name, font_size=TITLE_BASE_FS, color=WHITE,
                            weight="BOLD").scale(TITLE_SCALE).move_to(ORIGIN))

    def _title(self, key):
        t = crisp_text(TITLES[key], font_size=TITLE_SIZE, color=WHITE,
                       weight=BOLD).move_to([0, TITLE_Y, 0])
        fits(t, "the title")
        self.add(t)
        return t

    def _page(self, image, url, title):
        """A page in scene 19's browser window."""
        self.add(browser_window(url, title, image=str(source_pages.MEDIA / f"{image}.png"),
                                width=source_pages.WIN_W, aspect=source_pages.ASPECT))

    def _frame(self, name):
        """A frame of a finished render (bonus/frames/<name>.png, 1920x1080), full frame."""
        self.add(ImageMobject(str(FRAMES / f"{name}.png")).scale_to_fit_height(config.frame_height))

    def _pattern_card(self, key, card, *, next_letter=False):
        title = self._title(key)
        d = DATA["patterns"][card]
        rows = []
        for r in d["rows"]:
            row = [_pattern(r["pattern"])]
            for opt, v in r["options"]:
                cell = _letter(opt) if next_letter else _fill(r["pattern"], opt)
                row.append(_with_pct(cell, v, 0))
            rows.append(row)
        aligns = [RIGHT] + [LEFT] * (len(rows[0]) - 1)
        self.add(_table(rows, aligns, title, card))

    # a : title card "Wheel of Fortune"
    @still
    def wheel_of_fortune(self):
        self._title_card("Wheel of Fortune")

    # b : title card "The Data"
    @still
    def the_data(self):
        self._title_card("The Data")

    # c : the Puzzle Compendium (scene 19's window)
    @still
    def compendium(self):
        self.add(source_pages.window(source_pages.COMPENDIUM))

    # d : the Compendium's Season 44 answer list
    @still
    def compendium_answers(self):
        # the user's Safari screenshot, 2026-11-18, cropped above the ad. Safari showed
        # only the domain; the tab cut the title to "Puzzle Compendium..." -- FLAGGED:
        # completed as scene 19's Compendium title
        self._page("compendium_answers", "buyavowel.boards.net",
                   "Wheel of Fortune Puzzle Compendium")

    # e : andynwof's blog homepage (scene 19's window)
    @still
    def blog(self):
        self.add(source_pages.window("andynwof_home"))

    # f : andynwof's newest episode recap
    @still
    def blog_recap(self):
        # address and title as web_shots.py read them off the page, 2026-11-18
        self._page("andynwof_recap",
                   "andynwof.wordpress.com/2026/11/17/wof-recap-november-17-2026",
                   "WoF Recap: November 17, 2026 – WHEEL of FORTUNE with Andy Nguyen")

    # g : title card "First Guess Analysis"
    @still
    def first_guess(self):
        self._title_card("First Guess Analysis")

    # h : letters by % of puzzles | by % of all letters
    @still
    def letter_rankings(self):
        panels = VGroup()
        for name, head in zip(("appear", "freq"), RANK_HEADS):
            rows = [[_with_pct(_letter(l), v, 1)] for l, v in DATA["letters"][name]]
            blocks = VGroup(*[_block(r, [LEFT]) for r in _split(rows, 2)]).arrange(
                RIGHT, buff=BLOCK_GAP, aligned_edge=UP)
            h = _text(head, bold=True, size=HEAD_SIZE).next_to(blocks, UP, buff=PITCH / 2)
            panels.add(VGroup(blocks, h))
        panels.arrange(RIGHT, buff=PANEL_GAP, aligned_edge=UP)
        self.add(_placed(panels, None, "the letter rankings"))

    # i : every consonant sometimes the model's first choice
    @still
    def first_choice(self):
        title = self._title("first_choice")
        rows = [[_with_pct(_letter(l), p, 2)] for l, _, p in DATA["top_consonant"]]
        self.add(_table(rows, [LEFT], title, "the first choices"))

    # j : title card "Toss-Up Rounds"
    @still
    def tossups(self):
        self._title_card("Toss-Up Rounds")

    # k : title card "Letter Patterns"
    @still
    def letter_patterns(self):
        self._title_card("Letter Patterns")

    # l : 03e's table with its %s
    @still
    def letters_by_length(self):
        title = self._title("letters_by_length")
        rows = []
        for n in range(1, 11):
            row = [tiles("_" * n, TABLE_TILE)]
            row += [_with_pct(_letter(l), v, 0) for l, v in DATA["by_length"][str(n)]
                    if v >= P03.MIN_PCT]
            rows.append(row)
        self.add(_table(rows, [RIGHT] + [LEFT] * 5, title, "the letters by length"))

    # m : top 5 words per word length
    @still
    def words_by_length(self):
        title = self._title("words_by_length")
        rows = []
        for n in range(1, 11):
            row = [tiles("_" * n, TABLE_TILE)]
            row += [_with_pct(tiles(w, TABLE_TILE), v, 1)
                    for w, v in DATA["words_by_length"][str(n)]]
            rows.append(row)
        self.add(_table(rows, [RIGHT] + [LEFT] * 5, title, "the words by length"))

    # n : whole words, one letter called
    @still
    def words_one_letter(self):
        self._pattern_card("words_one_letter", "words_whole")

    # o : starts, endings and middles, one letter called
    @still
    def parts_one_letter(self):
        self._pattern_card("parts_one_letter", "words_parts")

    # p : whole words, one letter called: the next letter
    @still
    def next_one_letter(self):
        raise NotImplementedError("p: 150 rows at 60% -- waiting on the user's call")

    # q : starts, endings and middles: the next letter
    @still
    def next_parts_one_letter(self):
        self._pattern_card("next_parts_one_letter", "next_parts", next_letter=True)

    # r : whole words, one letter called: the top two words
    @still
    def word_pairs(self):
        self._pattern_card("word_pairs", "pairs_whole")

    # s : starts, endings and middles: the top two
    @still
    def part_pairs(self):
        self._pattern_card("part_pairs", "pairs_parts")

    # t : title card "Alphabet Tier List"
    @still
    def tier_title(self):
        self._title_card("Alphabet Tier List")

    # u : the tier list, 05f's last frame
    @still
    def tier_list(self):
        self._frame("tier_list")

    # v : title card "Puzzle Categories"
    @still
    def categories_title(self):
        self._title_card("Puzzle Categories")

    # w : the most common categories and their puzzles
    @still
    def category_counts(self):
        rows = [[_text(c), _text(f"{n:,}")] for c, n in CATS["frequency"]]
        self.add(_table(rows, [LEFT, RIGHT], None, "the category counts",
                        heads=CAT_HEADS))

    # x : the most common categories' top 5 letters
    @still
    def category_letters(self):
        title = self._title("category_letters")
        rows = [[_text(c)] + [_with_pct(_letter(l), v, 1) for l, v in tops]
                for c, _, tops in CATS["top_letters"]]
        self.add(_table(rows, [LEFT] * 6, title, "the category letters"))

    # y : SAME LETTER's letter
    @still
    def same_letter(self):
        title = self._title("same_letter")
        rows = [[_with_pct(_letter(l), p, 1)] for l, _, p in CATS["same_letter"]]
        self.add(_table(rows, [LEFT], title, "the SAME LETTER letters"))

    # z : the crossword's crossing letters
    @still
    def crossing_letters(self):
        title = self._title("crossing_letters")
        rows = [[_with_pct(_letter(l), p, 1)] for l, _, p in CATS["crossing"]]
        self.add(_table(rows, [LEFT], title, "the crossing letters"))

    # za : title card "Vowels and Consonants"
    @still
    def vowels_title(self):
        self._title_card("Vowels and Consonants")

    # zb : 07l's last frame: Average Winnings, less vowel cost and didn't win
    @still
    def vowel_losses(self):
        self._frame("vowel_losses")

    # zc : 07w's last frame: every strategy
    @still
    def strategies(self):
        self._frame("strategies")

    # zd : 07x's last frame: the strategies on median consonant earnings
    @still
    def strategies_median(self):
        self._frame("strategies_median")

    # ze : title card "When to Solve Puzzles"
    @still
    def solve_title(self):
        self._title_card("When to Solve Puzzles")

    # zf : 06t's last frame: the chance by % filled, with the logistic line
    @still
    def solve_chance(self):
        self._frame("solve_chance")

    # zg : 06v's last frame: the 3D chart with its fitted surface
    @still
    def solve_chance_3d(self):
        self._frame("solve_chance_3d")

    # zh : the Wordle video's 11d last frame: I_I_Y and B_F_T
    @still
    def wordle_before(self):
        self._frame("wordle_11d")

    # zi : its 11f last frame: ICILY and BEFIT
    @still
    def wordle_after(self):
        self._frame("wordle_11f")

    # zj : 07h's last frame: Season 44's wheel values with both inflation lines
    @still
    def wheel_values(self):
        self._frame("wheel_values")
