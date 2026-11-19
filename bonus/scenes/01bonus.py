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
  m   words_by_length    — top 5 words per word length (1 letter: A and I only), longer lengths staggered over two lines
  n   words_one_letter   — whole words, one letter called: pattern, top word, %
  o   parts_one_letter   — starts, endings, middles, one letter called: the same
  p   next_one_letter    — whole words, one letter called: the next letter (60%, noted; letters already in 50%+ of words that long left out)
  q   next_parts_one_letter — starts, endings, middles: the next letter (60%, noted),
                            starts, a gap, middles | endings, as o
  r   word_pairs         — whole words, one letter called: the top two words
  s   part_pairs         — starts, endings, middles: the top two
  t   tier_title         — title card "Alphabet Tier List"
  u   tier_list          — 05f's last frame
  v   categories_title   — title card "Puzzle Categories"
  w   category_counts    — categories with 100+ puzzles, # Appearances (categories.ipynb)
  x   category_letters   — categories with 400+ puzzles, top 5 letters by % of puzzles
  y   same_letter        — SAME LETTER puzzles by the letter most words start with
  z   crossing_letters   — letters on crossword crossing squares (printed grids)
  za  crossword_letters  — every letter by % of crossword puzzles containing it
                           (the Compendium's word sets, categories.ipynb)
  zb  vowels_title       — title card "Vowels and Consonants"
  zc  vowel_losses       — 07l's last frame (the blue stacked bar)
  zd  strategies         — 07w's last frame (every strategy)
  ze  strategies_median  — 07x's last frame (median consonant earnings)
  zf  knowing_title      — title card "Knowing the Answer" (before When to Solve, with the solve-
                           chance cards after it: the user, 2026-11-19)
  zg  solve_chance       — 06t's last frame (the chart and its logistic line)
  zh  solve_chance_3d    — 06v's last frame (the 3D chart and its fitted surface)
  zi  wordle_before      — the Wordle video's 11d last frame (I_I_Y, B_F_T)
  zj  wordle_after       — its 11f last frame (ICILY, BEFIT)
  zk  wheel_values       — 07i's last frame (Season 44, both inflation lines and Vowel (2026))
  zl  solve_title        — title card "When to Solve Puzzles"
  zm  finish_table       — 08x's last frame ($4,050 / $8,100 / $12,150)
  zn  finish_table_win   — 08y's last frame (the Win % model's cutoffs)
  zo  margin_r1          — win chance by margin to the higher-ranked opponent, after Round 1
                           (regular.ipynb cells 16/18, before Round 2), 06t's chart look
  zp  margin_r2          — the same, after Round 2
  zq  margin_r3          — the same, after Round 3 (before the Triple Toss-Up: the user)
  zr  mystery_title      — title card "Mystery Wedges"
  zs  wins_this_turn     — the player whose turn it is: % of turn starts they solve the round
                           IN that turn, by 5% band filled (win_models.control_outcomes'
                           won_this_turn; the same turn starts as zt), 06q's chart look
  zt  who_wins           — the player whose turn it is: % of turn starts they go on to win the
                           round from, by 5% band filled (regular.ipynb's who-wins, collapsed:
                           the user's pick), 06q's chart look
  zu  mystery_table      — 10v's last frame (should / historical flip % by game margin)
  zv  prize_wedge_title  — title card "Prize Wedge"
  zw  prize_round_title  — title card "Prize Round"
  zx  win_table          — 11r's last frame (events and win %s)
  zy  round1_strips      — 11e's strips three times, Round 1's money to red, yellow, blue in
                           turn: ep170964, the most recent game where that makes each the winner
  zz  celebrity_title    — title card "Celebrity Wheel of Fortune"
  zza rstlne_pies        — 15o-q's RSTLNE pies, 2x2, bonus pies in the right column with
                           Celebrity Bonus Rounds (the user)
  zzb express_title      — title card "Express Wedge"
  zzc express_chart      — 12s's last frame (Riding Express Frequency)
  zzd final_spin_title   — title card "Final Spin"
  zze rounds_per_game    — 13b's last frame (Rounds per game, over the wheel view)
  zzf bonus_categories_title — title card "Bonus Round Categories"
  zzg category_success   — 14f's last frame (categories' win rates)
  zzh category_odds      — 14n's last frame (the five common ones, Adjusted Odds)
  zzi wapo               — The Washington Post, 2015, "How to win Wheel of Fortune": the
                           user's screenshot of the archive.is copy, in scene 19's window
  zzj category_words     — bonus.ipynb's category table: # puzzles, average words, average
                           word length (50+ puzzles, by puzzles)
  zzk bonus_round_title  — title card "Bonus Round"
  zzl bonus_share        — bonus.ipynb cell 30: % solved by 5% band showing after the
                           contestant's letters, 06q's chart look (no fit: none was made)
  zzm bonus_leaders      — 16e's table, top 10 sets with 3 and with 4 consonants, each with
                           its final EWMA % (scene 16's run)
  zzn patterns_cdpo      — 16f's table: OCDP's predictable patterns (identical to 16f)
  zzo unshown_patterns   — the 20 most common whole-word patterns after RSTLNE + CDPO that 16f
                           does not show, completed words left out, with their words
                           (bonus.ipynb's table, the user's request)
  zzp patterns_cdhpo     — zzn's table (16f's) for OCDHP at its best threshold
  zzq wild_card_title    — title card "Wild Card"
  zzr mdw_title          — title card "Million Dollar Wedge"
  zzs misc_title         — title card "Miscellaneous"
  zzt bandcamp           — 6884.bandcamp.com in scene 19's window (web_shots.py)
  zzu connect4           — 2swap's I Solved Connect 4, YouTube's dark watch page (05e's)
  zzv yahtzee            — I Solved Yahtzee*
  zzw wordle             — I Solved Wordle*
  zzx hangman            — I Tried to Solve Hangman
  zzy rober              — Mark Rober's I Solved Every Board Game

FRAMES (u, zc-ze, zg-zk, zm-zn, zu, zx, zzc, zze, zzg-zzh): bonus/frames/*.png, each the last frame of that beat's newest 1080p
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
from bpkfigures.bar_graph import get_bar_chart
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
P06 = _scene("vowels_consonants_06", "06vowels_consonants.py")
P11 = _scene("win_prob_11", "11win_prob.py")
P15 = _scene("bonus_letters_15", "15bonus_letters.py")
P16 = _scene("bonus_patterns_16", "16bonus_patterns.py")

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
FOOT_SIZE = 24                         # a footnote: Wordle bonus's FOOTNOTE_FS
FOOT_CLEAR = 0.3                       # its clearance above (Wordle bonus's FOOTNOTE_GAP)
CUT_NOTE = "*{}% threshold required here"   # the user's words, 2026-11-18; a card
                                             # whose cut is above the notebook's 50%
MAX_BLOCKS = 4
ADDED_COLOR = P04.ADDED_COLOR
# o, q, s: a column per list of kinds, a row's gap between kinds in one column (the user,
# 2026-11-19): o and q starts then middles | endings; s starts then endings | middles
SPLIT_PARTS = {"words_parts": [["start", "middle"], ["end"]],
               "next_parts": [["start", "middle"], ["end"]],
               "pairs_parts": [["start", "end"], ["middle"]]}
DASH = "–"                             # bonus_analysis.DASH: a start's/ending's open side

# FLAGGED: titles and headings are Claude's wording, from the user's descriptions
TITLES = {
    "first_choice": "The Algorithm's First Choice",
    "letters_by_length": "Top Letters by Word Length",
    "words_by_length": "Top Words by Word Length",
    "words_one_letter": "Words, One Letter Called",
    "parts_one_letter": "Starts, Endings and Middles, One Letter Called",
    "next_one_letter": "Next Letter: Words",
    "next_parts_one_letter": "Next Letter: Starts, Endings and Middles",
    "word_pairs": "Top Two Words, One Letter Called",
    "part_pairs": "Top Two Starts, Endings and Middles",
    "unshown_patterns": "Most Common Other Words After CDPO",   # the user's wording
    "category_letters": "Top 5 Letters by Category",
    "same_letter": "SAME LETTER: The Letter",
    "crossing_letters": "Crossword: Crossing Letters",
    "crossword_letters": "Crossword: Most Common Letters",
}
CAT_HEADS = ("Category", "# Appearances")      # the user's "# Appearances"; Category 14f's
CATS = DATA["categories"]
FRAMES = Path(__file__).resolve().parent.parent / "frames"

# margin charts (zh-zj): 06q-t's chart, a bar per $1,000 band of the margin to the
# higher-ranked opponent, -$10K to +$10K (the notebook's chart), its logistic line over them
MARGIN_TITLE = "Chances of Winning After {}"            # FLAGGED: Claude's wording
MARGIN_AXIS = "Margin to Higher-Ranked Opponent"        # FLAGGED: Claude's wording
MARGIN_TICKS = (-10, -5, 0, 5, 10)                      # $K, at those bands' middles
MARGIN_RANGE = 10                                       # bands -$10K..+$10K (cards_data's)
AXIS_TITLE_SIZE = 26
AXIS_TITLE_GAP = 0.25
# who-wins chart (zr): 06q's chart over the 5% bands (win_models.solver_by_share_filled)
WHO_WINS_TITLE = "Chance of Current Player Winning Round Eventually by % Filled"   # the user's
THIS_TURN_TITLE = "Chance of Winning Round this Turn by % Filled"                # the user's
# Round 1 strips (zw): 11e's strips, three sets, Round 1 given to red, yellow, blue in turn
R1_STRIP_H, R1_PITCH, R1_SET_GAP = 0.6, 0.72, 0.45
R1_TOP = 3.2                           # the first strip's centre (clear of Triple / Toss-Up)
R1_LABEL_Y = 4.05                      # the column labels' centre, once, at the top
R1_AMOUNT_SIZE = 22                    # 11's AMOUNT_SIZE, scaled with the strips
# pies (zza): 15o-q's pies in a 2x2 grid, the bonus pies in the right column (the user)
PIE_GRID = [("english", "English Text", -4.0, 0.95), ("bonus", "Bonus Rounds", 4.0, 0.95),
            ("regular", "Regular Rounds", -4.0, -2.35),
            ("celebrity", "Celebrity Bonus Rounds", 4.0, -2.35)]   # up 0.2 for the note
PIE_NOTE = "*It's actually only a little bit higher - 33% instead of 30%"   # zza: the user's words
PIE_R = 1.1                            # 15's
# zzh: bonus.ipynb's category table's words (14f's headings for the first two)
WORD_HEADS = ("Category", "# Puzzles", "Avg Words", "Avg Word Length")   # FLAGGED: last two Claude's
# zzj: bonus.ipynb cell 30's bars in 06q's look (no fit: the notebook has none)
BONUS_SHARE_TITLE = "Bonus Round Success by % Filled"                    # FLAGGED: Claude's wording
RANK_HEADS = ("% of Puzzles", "% of All Letters")
SAME_RANK_OPACITY = 0.45   # h: a letter ranked the same in both lists, only slightly faded
                           # (the user, 2026-11-19); scoreboard's WHEEL_DIM value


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


def _region(title, foot=None):
    top = (title.get_bottom()[1] - TITLE_CLEAR) if title else config.frame_y_radius - MARGIN
    bottom = (foot.get_top()[1] + FOOT_CLEAR) if foot else -config.frame_y_radius + MARGIN
    return 2 * (config.frame_x_radius - MARGIN), top - bottom, top


def _footnote(text):
    """A note at the bottom of the frame (the user's 60% note, 2026-11-18)."""
    return _text(text, size=FOOT_SIZE).move_to(
        [0, -config.frame_y_radius + MARGIN, 0], aligned_edge=DOWN)


def _placed(group, title, what, foot=None):
    """`group` scaled down (never up) to the region under `title` (and above `foot`),
    centred in it."""
    w, h, top = _region(title, foot)
    s = min(1.0, w / group.width, h / group.height)
    group.scale(s)
    group.move_to([0, top - h / 2, 0])
    return fits(group, what)


def _table(rows, aligns, title, what, heads=None, foot=None):
    """One table, split into the number of side-by-side blocks (1..MAX_BLOCKS) that lets
    it be drawn biggest in the region; `heads` repeated over every block."""
    best = None
    for k in range(1, min(MAX_BLOCKS, len(rows)) + 1):
        blocks = VGroup(*[_block(r, aligns, heads=heads) for r in _split(rows, k)]).arrange(
            RIGHT, buff=BLOCK_GAP, aligned_edge=UP)
        w, h, _ = _region(title, foot)
        s = min(w / blocks.width, h / blocks.height)
        if best is None or s > best[0]:
            best = (s, blocks)
        rows = [[c.copy() for c in r] for r in rows]       # fresh cells for the next try
    return _placed(best[1], title, what, foot)


def _staggered_words(cut):
    """Card m's table: a row per word length, its blank tiles then its top words with
    their %. A length of `cut` or more takes TWO lines, staggered (the user, 2026-11-19):
    words 1, 3, 5 on the first, 2 and 4 on the second, each still in its own column, so
    every row shares the same five columns; stripes as 03e's, one band per row (a
    two-line row's band covers both lines)."""
    rows = []
    for n in range(1, 11):
        cells = [_with_pct(tiles(w, TABLE_TILE), v, 1)
                 for w, v in DATA["words_by_length"][str(n)]]
        rows.append((n, tiles("_" * n, TABLE_TILE), cells, n >= cut))
    label_w = max(r[1].width for r in rows)
    x0 = label_w + COL_GAP
    # ONE set of five columns for every row (the user, 2026-11-19): a two-line row puts
    # word i in column i, on its line. So column i+1 clears the widest one-line word i,
    # and column i+2 clears the widest two-line word i (the next on its line).
    def widest(two, i):
        return max((r[2][i].width for r in rows if r[3] == two and i < len(r[2])),
                   default=0)
    xs = []
    for i in range(5):
        x = x0
        if i >= 1:
            x = max(x, xs[i - 1] + widest(False, i - 1) + COL_GAP)
        if i >= 2:
            x = max(x, xs[i - 2] + widest(True, i - 2) + COL_GAP)
        xs.append(x)
    g, bands, y = VGroup(), [], 0.0
    for n, label, cells, two in rows:
        height = 2 * PITCH if two else PITCH
        mid = y - height / 2
        label.move_to([0, mid, 0]).align_to(np.array([label_w, 0, 0]), RIGHT)
        g.add(label)
        for i, c in enumerate(cells):
            line_y = mid if not two else (mid + PITCH / 2 if i % 2 == 0 else mid - PITCH / 2)
            c.move_to([0, line_y, 0]).align_to(np.array([xs[i], 0, 0]), LEFT)
        g.add(*cells)
        bands.append((mid, height))
        y -= height
    left, right = g.get_left()[0] - STRIPE_PAD, g.get_right()[0] + STRIPE_PAD
    stripes = VGroup(*[row_stripes([mid], left, right, height, first=0)
                       for k, (mid, height) in enumerate(bands) if k % 2 == 1])
    stripes.set_z_index(-1)
    return VGroup(stripes, g)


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

    def _youtube(self, key):
        """A video on YouTube's dark watch page, as 05e's (and wordle's bonus `_youtube`):
        title, channel, views and age from assets/youtube_data's committed cache (the
        analytics DB); thumbnail and avatar from assets/youtube_media."""
        from bpkfigures.youtube_card import youtube_watch
        from assets.youtube_data import get as yt_get
        self.add(youtube_watch(**yt_get(key), dark=True))

    def _frame(self, name, shift_px=0):
        """A frame of a finished render (bonus/frames/<name>.png, 1920x1080), full frame,
        moved right by `shift_px` of its pixels (the frame's own navy shows either side, the
        bonus background being the same BOARD_NAVY)."""
        img = ImageMobject(str(FRAMES / f"{name}.png")).scale_to_fit_height(config.frame_height)
        self.add(img.shift(RIGHT * shift_px * config.frame_width / 1920))

    def _margin_chart(self, k):
        """06q's bar chart over the margin's $1,000 bands (-$10K to +$10K), 06t's logistic
        line (the notebook's fit, evaluated) over them."""
        m = DATA["margins"][k]
        lim = MARGIN_RANGE
        rate = {b: r for b, r, _ in m["bands"]}
        items = [(str(b), rate.get(b, 0.0)) for b in range(-lim, lim + 1)]
        n = len(items)
        tick = lambda s: crisp_text(P06._pct(s) if not isinstance(s, str) else s,
                                    font_size=P06.TICK_SIZE, color=WHITE)
        label = lambda v: "$0" if v == 0 else f"{'+' if v > 0 else '-'}${abs(v)}K"
        chart = get_bar_chart(items, center=P06.CHART_CENTER, width=P06.CHART_W,
                              height=P06.CHART_H, y_max=1.0, n_slots=n, bar_color=P06.BAR_COLOR,
                              ink_color=WHITE, bar_ratio=P06.BAR_RATIO, show_labels=False,
                              x_axis=True, y_axis=True, y_ticks=[0, 0.25, 0.5, 0.75, 1.0],
                              y_tick_factory=tick,
                              x_ticks=[(v + lim + 0.5, label(v)) for v in MARGIN_TICKS],
                              x_tick_factory=tick)
        g = chart.chart_geom
        left = g["center"][0] - g["width"] / 2
        xs = np.linspace(-lim - 0.5, lim + 0.5, 211)
        curve = VMobject(stroke_color=WHITE, stroke_width=P06.LINE_STROKE)
        curve.set_points_smoothly([[left + (x + lim + 0.5) / n * g["width"],
                                    g["base"] + P06._logistic(m["a"] + m["b"] * x) * g["height"], 0]
                                   for x in xs])
        axis = _text(MARGIN_AXIS, size=AXIS_TITLE_SIZE)
        axis.next_to(chart, DOWN, buff=AXIS_TITLE_GAP).set_x(g["center"][0])
        title = P06._title(MARGIN_TITLE.format(m["after"]), 0)
        self.add(fits(VGroup(chart, curve, axis, title), "the margin chart"))

    def _r1_label(self, c):
        """11's column label (`_label`), at R1_LABEL_Y."""
        x = P11._col_x(c)
        lines = P11.LABELS.get(c, (c,))
        cap = crisp_text("H", font_size=P11.MONEY_LABEL_SIZE).height
        base0 = R1_LABEL_Y - cap / 2 + (len(lines) - 1) * P11.LINE_PITCH / 2
        return VGroup(*[crisp_text(s, font_size=P11.MONEY_LABEL_SIZE, color=WHITE,
                                   baseline_at=(x, base0 - i * P11.LINE_PITCH)).set_x(x)
                        for i, s in enumerate(lines)])

    def _round1_strips(self):
        """Three sets of 11e's strips, one per player holding Round 1's money (red, yellow,
        blue), a green check by each set's winner."""
        ex = DATA["round1"]
        orig, amount = ex["visits"][0]["holder"], ex["amount"]
        out = VGroup(*[self._r1_label(c) for c in P11.COLUMNS])
        for i, holder in enumerate(P11.SEATS):
            visit = next(v for v in ex["visits"] if v["holder"] == holder)
            money = {s: dict(ex["money"][s]) for s in P11.SEATS}
            money[orig]["R1"] -= amount
            money[holder]["R1"] += amount
            for k, s in enumerate(P11.SEATS):
                y = R1_TOP - (3 * i + k) * R1_PITCH - i * R1_SET_GAP
                total = sum(money[s].values())
                assert total == visit["totals"][s], f"{holder}: {s} {total} vs {visit['totals'][s]}"
                out.add(RoundedRectangle(width=P11.STRIP_W, height=R1_STRIP_H,
                                         corner_radius=P11.BOX_CORNER,
                                         stroke_color=P11.BOX_STROKE[0],
                                         stroke_width=P11.BOX_STROKE[1],
                                         fill_color=P11.SEAT_COLORS[s], fill_opacity=1)
                        .move_to([0, y, 0]))
                for c, v in money[s].items():
                    if v:
                        out.add(crisp_text(f"{v:,}", font_size=R1_AMOUNT_SIZE, color=BG_COLOR,
                                           weight=BOLD).move_to([P11._col_x(c), y, 0]))
                out.add(crisp_text(P11.money(total), font_size=R1_AMOUNT_SIZE, color=BG_COLOR,
                                   weight=BOLD).move_to([P11._col_x("Total"), y, 0]))
                if s == visit["winner"]:
                    out.add(P11._check().move_to([P11.CHECK_X0, y, 0]))
        self.add(out)

    def _pies(self):
        """15o-q's pies (tiles.legend_pie's build, Other's key row left out), 2x2, under
        15n's Letter Frequency title."""
        from bpkfigures.pie_chart import get_pie_chart
        from assets.tiles import LegendLabel
        pies = {**P15.DATA["pies"], "celebrity": DATA["celebrity"]["pie"]}
        title = crisp_text("Letter Frequency", font_size=TITLE_SIZE, color=WHITE,
                           weight=BOLD).move_to([0, TITLE_Y, 0])
        out = VGroup(title)
        for key, head, x, y in PIE_GRID:
            pie = pies[key]
            values = [pie[l] for l in P15.PIE_NAMES[:-1]] + [pie["other"]]
            kw = dict(colors=P15.PIE_COLORS + [P15.OTHER_COLOR], labels=P15.PIE_NAMES,
                      radius=PIE_R, label_mode="legend", legend_side="right",
                      legend_gap=P15.PIE_GAP, label_factory=LegendLabel(P15.PIE_TILE, P15.PIE_LABEL))
            probe = P15._no_other_key(get_pie_chart(values, center=[0, y, 0], **kw))
            dx = x - probe.get_center()[0]
            chart = P15._no_other_key(get_pie_chart(values, center=[dx, y, 0], **kw))
            h = crisp_text(head, font_size=P15.PIE_TITLE_SIZE, color=WHITE, weight=BOLD,
                           baseline_at=(x, chart.get_top()[1] + P15.PIE_TITLE_GAP))
            assert h.get_top()[1] < title.get_bottom()[1] - 0.15 or y < 0, f"{head} meets the title"
            out.add(chart, h)
        self.add(fits(out, "the pies"))
        foot = _footnote(PIE_NOTE)
        assert out.get_bottom()[1] > foot.get_top()[1] + FOOT_CLEAR, \
            f"the pies ({out.get_bottom()[1]:.2f}) meet the note ({foot.get_top()[1]:.2f})"
        self.add(foot)

    def _pattern_card(self, key, card, *, next_letter=False):
        title = self._title(key)
        d = DATA["patterns"][card]
        foot = None
        if d["min_pct"] > 50:
            foot = _footnote(CUT_NOTE.format(d["min_pct"]))
            self.add(foot)
        rows, kinds = [], []
        for r in d["rows"]:
            row = [_pattern(r["pattern"])]
            for opt, v in r["options"]:
                cell = _letter(opt) if next_letter else _fill(r["pattern"], opt)
                row.append(_with_pct(cell, v, 0))
            rows.append(row)
            p = r["pattern"]
            kinds.append("middle" if p.startswith(DASH) and p.endswith(DASH) else
                         "end" if p.startswith(DASH) else
                         "start" if p.endswith(DASH) else "word")
        aligns = [RIGHT] + [LEFT] * (len(rows[0]) - 1)
        if card in SPLIT_PARTS:
            # each kind in the table's own order, laid out as SPLIT_PARTS says
            of = {kind: [row for row, k in zip(rows, kinds) if k == kind]
                  for kind in ("start", "end", "middle", "word")}
            cols = []
            for kinds_in_col in SPLIT_PARTS[card] + [["word"]]:
                col = []
                for kind in kinds_in_col:
                    if col and of[kind]:
                        col.append([])                    # a row's gap between kinds
                    col += of[kind]
                cols.append(col)
            blocks = VGroup(*[_block(c, aligns) for c in cols if c]).arrange(
                RIGHT, buff=BLOCK_GAP, aligned_edge=UP)
            self.add(_placed(blocks, title, card, foot))
            return
        self.add(_table(rows, aligns, title, card, foot=foot))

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
        order = {name: [l for l, _ in DATA["letters"][name]] for name in ("appear", "freq")}
        same = {l for i, l in enumerate(order["appear"]) if order["freq"][i] == l}
        for name, head in zip(("appear", "freq"), RANK_HEADS):
            rows = [[_with_pct(_letter(l), v, 1)] for l, v in DATA["letters"][name]]
            for (l, _), (cell,) in zip(DATA["letters"][name], rows):
                if l in same:               # ranked the same in both: faded a little
                    cell.set_opacity(SAME_RANK_OPACITY)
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
        best = None
        for cut in range(1, 12):        # lengths >= cut on two staggered lines
            g = _staggered_words(cut)
            w, h, _ = _region(title)
            s = min(w / g.width, h / g.height)
            if best is None or s > best[0]:
                best = (s, g)
        self.add(_placed(best[1], title, "the words by length"))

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
        self._pattern_card("next_one_letter", "next_whole", next_letter=True)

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

    # za : every letter by % of crossword puzzles containing it
    @still
    def crossword_letters(self):
        title = self._title("crossword_letters")
        rows = [[_with_pct(_letter(l), p, 1)] for l, p in CATS["crossword_letters"]]
        self.add(_table(rows, [LEFT], title, "the crossword letters"))

    # zb : title card "Vowels and Consonants"
    @still
    def vowels_title(self):
        self._title_card("Vowels and Consonants")

    # zc : 07l's last frame: Average Winnings, less vowel cost and didn't win
    @still
    def vowel_losses(self):
        self._frame("vowel_losses")

    # zd : 07w's last frame: every strategy
    @still
    def strategies(self):
        self._frame("strategies")

    # ze : 07x's last frame: the strategies on median consonant earnings
    @still
    def strategies_median(self):
        self._frame("strategies_median")

    # zf : title card "Knowing the Answer"
    @still
    def knowing_title(self):
        self._title_card("Knowing the Answer")

    # zg : 06t's last frame: the chance by % filled, with the logistic line
    @still
    def solve_chance(self):
        self._frame("solve_chance")

    # zh : 06v's last frame: the 3D chart with its fitted surface
    @still
    def solve_chance_3d(self):
        self._frame("solve_chance_3d")

    # zi : the Wordle video's 11d last frame: I_I_Y and B_F_T
    @still
    def wordle_before(self):
        self._frame("wordle_11d")

    # zj : its 11f last frame: ICILY and BEFIT
    @still
    def wordle_after(self):
        self._frame("wordle_11f")

    # zk : 07i's last frame: Season 44's wheel values, both inflation lines and Vowel (2026)
    @still
    def wheel_values(self):
        self._frame("wheel_values")

    # zl : title card "When to Solve Puzzles"
    @still
    def solve_title(self):
        self._title_card("When to Solve Puzzles")

    # zm : 08x's last frame: the $4,050 / $8,100 / $12,150 table
    @still
    def finish_table(self):
        self._frame("finish_table")

    # zn : 08y's last frame: the table on the Win % model
    @still
    def finish_table_win(self):
        self._frame("finish_table_win")

    # zo : win chance by margin, after Round 1
    @still
    def margin_r1(self):
        self._margin_chart(0)

    # zp : after Round 2
    @still
    def margin_r2(self):
        self._margin_chart(1)

    # zq : after Round 3 (before the Triple Toss-Up)
    @still
    def margin_r3(self):
        self._margin_chart(2)

    # zr : title card "Mystery Wedges"
    @still
    def mystery_title(self):
        self._title_card("Mystery Wedges")

    # zs : the current player's chance of solving the round in this turn, by % filled
    @still
    def wins_this_turn(self):
        chart = P06._chart(DATA["wins_this_turn"], P06.CHART_CENTER, P06.CHART_W, P06.CHART_H,
                           P06.TICK_SIZE, [0, 0.25, 0.5, 0.75, 1.0], 4)
        title = fit_to_frame(P06._title(THIS_TURN_TITLE, 0), buff=MARGIN)   # a long title shrinks
        self.add(fits(VGroup(chart, title), "the this-turn chart"))

    # zt : the current player's chance of winning the round at all, by % filled
    @still
    def who_wins(self):
        chart = P06._chart(DATA["who_wins"], P06.CHART_CENTER, P06.CHART_W, P06.CHART_H,
                           P06.TICK_SIZE, [0, 0.25, 0.5, 0.75, 1.0], 4)
        title = fit_to_frame(P06._title(WHO_WINS_TITLE, 0), buff=MARGIN)   # a long title shrinks
        self.add(fits(VGroup(chart, title), "the who-wins chart"))

    # zu : 10v's last frame: should flip and historical flip %, by game margin
    @still
    def mystery_table(self):
        self._frame("mystery_table")

    # zv : title card "Prize Wedge"
    @still
    def prize_wedge_title(self):
        self._title_card("Prize Wedge")

    # zw : title card "Prize Round"
    @still
    def prize_round_title(self):
        self._title_card("Prize Round")

    # zx : 11r's last frame: the events and their win %s
    @still
    def win_table(self):
        self._frame("win_table")

    # zy : 11e's strips, three sets: Round 1 to red, yellow, blue in turn
    @still
    def round1_strips(self):
        self._round1_strips()

    # zz : title card "Celebrity Wheel of Fortune"
    @still
    def celebrity_title(self):
        self._title_card("Celebrity Wheel of Fortune")

    # zza : 15o-q's RSTLNE pies, 2x2, with Celebrity Bonus Rounds
    @still
    def rstlne_pies(self):
        self._pies()

    # zzb : title card "Express Wedge"
    @still
    def express_title(self):
        self._title_card("Express Wedge")

    # zzc : 12s's last frame: Riding Express Frequency, Actual and the models
    @still
    def express_chart(self):
        self._frame("express_chart")

    # zzd : title card "Final Spin"
    @still
    def final_spin_title(self):
        self._title_card("Final Spin")

    # zze : 13b's last frame: Rounds per game
    @still
    def rounds_per_game(self):
        self._frame("rounds_per_game")

    # zzf : title card "Bonus Round Categories"
    @still
    def bonus_categories_title(self):
        self._title_card("Bonus Round Categories")

    # zzg : 14f's last frame: the categories' win rates
    @still
    def category_success(self):
        self._frame("category_success")

    # zzh : 14n's last frame, the table centred: the five common categories with Adjusted Odds
    @still
    def category_odds(self):
        # the table centred (the user, 2026-11-19): in the frame its cells run x 57..1011 px
        # (measured off the PNG against the background), so it moves right 960 - 534 px
        self._frame("category_odds", shift_px=426)

    # zzi : The Washington Post's "How to win Wheel of Fortune" (2015)
    @still
    def wapo(self):
        # the user's Safari screenshot of the archive.is copy (2026-11-18), cropped as d's;
        # the address is the article's own (the archived URL, less archive.is's prefix) and
        # the title its headline -- FLAGGED: Claude's choice of what the window shows
        self._page("wapo_article", "washingtonpost.com/news/wonk/wp/2015/01/05/how-to-win-wheel-of-fortune",
                   "How to win Wheel of Fortune")

    # zzj : bonus categories: words and average word length
    @still
    def category_words(self):
        rows = [[_text(c), _text(f"{n:,}"), _text(f"{w:.2f}"), _text(f"{l:.2f}")]
                for c, n, w, l in DATA["bonus"]["words"]]
        self.add(_table(rows, [LEFT, RIGHT, RIGHT, RIGHT], None, "the category words",
                        heads=WORD_HEADS))

    # zzk : title card "Bonus Round"
    @still
    def bonus_round_title(self):
        self._title_card("Bonus Round")

    # zzl : bonus success by % of the puzzle showing after the contestant's letters
    @still
    def bonus_share(self):
        chart = P06._chart(DATA["bonus"]["share"], P06.CHART_CENTER, P06.CHART_W, P06.CHART_H,
                           P06.TICK_SIZE, [0, 0.25, 0.5, 0.75, 1.0], 4)
        title = P06._title(BONUS_SHARE_TITLE, 0)
        self.add(fits(VGroup(chart, title), "the bonus share chart"))

    # zzm : 16e's table, top 10 of each, with their %s
    @still
    def bonus_leaders(self):
        title = crisp_text(P16.LEAD_TITLE, font_size=TITLE_SIZE, color=WHITE,
                           weight=BOLD).move_to([0, TITLE_Y, 0])
        top = DATA["bonus_sets"]["top"]
        tables = VGroup(*[P16.lead_table(top[k], P16.LEAD_HEADS[k], x,
                                         pcts=[f"{r['ewma']:.1f}%" for r in top[k]],
                                         pct_size=CELL_SIZE)
                          for k, x in zip(P16.LEAD_HEADS, P16.LEAD_X)])
        self.add(title, _placed(tables, title, "the leaders"))

    # zzn : 16f's table: OCDP's predictable patterns
    @still
    def patterns_cdpo(self):
        self.add(P16.sure_table(DATA["bonus_sets"]["sure"]["OCDP"]["rows"]))

    # zzo : the most common whole-word patterns after CDPO that 16f does not show
    @still
    def unshown_patterns(self):
        title = self._title("unshown_patterns")
        rows = [[_pattern(r["pattern"])] + [_with_pct(_fill(r["pattern"], w), v, 0)
                                            for w, v in r["words"]]
                for r in DATA["unshown"]]
        self.add(_table(rows, [RIGHT] + [LEFT] * 5, title, "the unshown patterns"))

    # zzp : zzn's table for OCDHP
    @still
    def patterns_cdhpo(self):
        self.add(P16.sure_table(DATA["bonus_sets"]["sure"]["OCDHP"]["rows"]))

    # zzq : title card "Wild Card"
    @still
    def wild_card_title(self):
        self._title_card("Wild Card")

    # zzr : title card "Million Dollar Wedge"
    @still
    def mdw_title(self):
        self._title_card("Million Dollar Wedge")

    # zzs : title card "Miscellaneous"
    @still
    def misc_title(self):
        self._title_card("Miscellaneous")

    # zzt : 6884's Bandcamp page in scene 19's window
    @still
    def bandcamp(self):
        # address and tab title as web_shots.py read them off the page, 2026-11-18
        self._page("bandcamp_6884", "6884.bandcamp.com", "Music | 6884")

    # zzu : 2swap's I Solved Connect 4 on YouTube's dark watch page
    @still
    def connect4(self):
        self._youtube("connect4")

    # zzv : I Solved Yahtzee*
    @still
    def yahtzee(self):
        self._youtube("yahtzee")

    # zzw : I Solved Wordle*
    @still
    def wordle(self):
        self._youtube("wordle")

    # zzx : I Tried to Solve Hangman
    @still
    def hangman(self):
        self._youtube("hangman")

    # zzy : Mark Rober's I Solved Every Board Game
    @still
    def rober(self):
        self._youtube("rober")
