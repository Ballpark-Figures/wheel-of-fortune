"""Scene 16: choosing the bonus round's letters. Patterns already give some letters away (the
ING, the lone A), so the letters are better spent elsewhere; players' favourite combos; the
search model's best combos over time; the patterns its best set makes predictable, and the
common ones it leaves open.

  a board_in      — 15's four charts off the top as the board (WATCHING A VIDEO, WHAT ARE YOU
                    DOING) comes up with the RSTLNE box bottom left and an empty three-and-one
                    box bottom right
  b ing           — the I and G round the N lit blue, then shown in dark green
  c lone_a        — the I and G undone together as the lone A lights blue; the A shown dark
                    green, undone
  d combos        — players' six favourite combos, each into the right box and onto the board
                    in one play, a ping each, each replacing the last, with the letters its
                    patterns predict in dark green (CRIMSON where the prediction is wrong)
  e leaders       — the board off the top as the model's top 5 combos now come up, with 3
                    consonants and with the Wild Card
  f sure_patterns — the tables off the top as the predictable patterns come up, each filled in
                    (predicted letters dark green on pale green) with its dotted tiles, in
                    three columns: words; starts then middles; ends
  g open_patterns — those off to the left as the common open patterns come in from the right

The script (fetched from the Doc 2026-11-10; fetch-script.sh fails on row 27, scene 17, so
Script.md is stale for 16) has 7 beats, the em dash advancing the VO and the en dash before c
holding it.

Follows scene 15 (animated), so it opens on 15's last frame (15zd: the four charts, every vowel
and the six most-guessed consonants lit, 15's END_FOCUS; no 2015 marks), rebuilt in setup_scene from 15's own builders and constants (as 15 opens on
14). Followed by THJ (a talking head), so it ends with g's patterns up.

NUMBERS: all from assets/bonus_patterns_cache.json (assets/bonus_patterns_data.py), from
math/bonus_analysis.py, the search run the cache names (run7, the user's choice; run6 until
run7 is done, flagged by the cache's `run_current`):
  d   — the six combos players picked most in the last 5-year window (bonus.ipynb cell 15,
        `base_pick` + `window_shares`), checked against the notebook's saved output; with
        each, the letters its predictable patterns give on this board, the combo at its own
        best threshold in the run (the user's; `word_predictions`)
  e   — the search model's top 5 sets now, with 3 consonants and with the Wild Card (run7's
        results.csv, each at its best threshold, ranked unrounded; each #1 checked against
        `bonus_analysis.py leaders`' last leader)
  f   — every predictable pattern of the run's best 3-consonant set at its own threshold
        (`build_letters` + `score_letters`), the case and its %
  g   — the 8 open words, starts and endings (no interior runs, the user's) on that set's
        board whose top 3 cases cover the most puzzle words (the user's ranking;
        `pattern_table`), each with its top 3 cases (5% and up) and %

REUSE MAP
  15's end (setup)  — 15's `_setup_charts`, `_chart`, `_line_style`, `_tiles`
                      bound on a namespace (15bonus_letters.py:483-657; 15's own rebuild of 14,
                      :233-253); the lines in 15zd's look (END_FOCUS)
  send (a, e, f)    — 15's swap (15bonus_letters.py:313-317, 613-619): what is up goes off the
                      top as the new comes up from the bottom, whoosh_sfx(1.5)
  board + pill (a)  — 15's `_setup_board_in` (15bonus_letters.py:293-308), its equal gaps and
                      PILL_GAP; `Board.show_letters` for the RSTLNE already up (06k's)
  boxes (a)         — `LetterBox` at 15's places (15bonus_letters.py:389, 399), the RSTLNE box
                      as 15e left it (each dash replaced by its letter)
  lit / shown (b-c) — `Board.tint` with board.LIT_COLOR, the glock as each tile lights
                      (15's GLOCK); the letter in 04's dark green (LETTER_GREEN, 04's
                      ADDED_COLOR, 04letter_patterns.py:97) with the letter thud
  undo (c)          — 15's `_undo` (15bonus_letters.py:342-369): one at a time, last first,
                      a thud each, the board's letters only
  combos (d)        — 15's `_fill` (15bonus_letters.py:256-280): a dash or letter fading to the
                      new letter, the ping; the board's letters together with it (15m's)
  tables (e)        — the title at 15's size and place (15bonus_letters.py:138, the user's
                      title), coming up with the tables; headings bold; the letters as
                      `tiles`, no stripes (the user's)
  pattern rows (f-g) — 04's table rows (04letter_patterns.py:219-237): the pattern's tiles,
                      the word with its added letters dark green, `pct`; a start's, ending's
                      or interior run's dotted tiles from 04's `_dotted` and DOT_FADES
                      (04letter_patterns.py:120-140), on both sides for an interior run
  off left (g)      — 10's `_next_table` (10mystery.py:653-659): off to the left as the new
                      comes in from the right, SIDE_OFF, whoosh_sfx

SETTLED (the user, 2026-11-10): the A flashed, shown green and undone too; players' top 6
combos in the last window, each swapping the last in one play; e from the search model over
time, pattern tables from all puzzles, two tables of the last 5 runs with "3 Consonants" /
"With Wild Card" and From / To; f in two columns; g 8 words, starts and endings.
Later the same day: c's I and G go as the A lights; d's predicted letters, each combo at its
own best threshold, a wrong one in red (CRIMSON, scoreboard's MISS_BORDER); f in sections
(words, starts, ends, middles) with gaps, no headings; g ranked by the words its top 5 cover.
Then: c's I and G go together, one thud; f shows only the filled-in case, its predicted
letters on a pale green tile (config's INFERRED_FILL, paler than WHEEL_PALE_GREEN at the
user's ask), in three columns (words; starts and middles; ends); g leaves out cases under 5%
and shows at most 3 (its ranking unchanged: the words its top 5 cover). e shows the top 5
current combos for each, letters only, in place of the leaders over time (the user, who is
rewriting e's VO to match).

FLAGGED (guesses the script and the user did not settle):
  - every size and place below; the dates as YYYY-MM-DD
  - b's blue then green as two plays; d's 0.9s a combo with a 0.4s hold
  - the case column in f without dotted tiles (the pattern beside it has them)

Render:  render 16a --very-fast
"""
import importlib.util
from pathlib import Path
from types import MethodType, SimpleNamespace
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from assets.board import Board, LIT_COLOR, TILE_W, TILE_GAP, LETTER_FONT_SIZE
from assets.scoreboard import CategoryPill, BOARD_SCALE
from assets.tiles import fits, tiles, pct
from assets.letter_box import LetterBox, BOX_H
from assets.bonus_patterns_data import load

DATA = load()


def _module(name, file):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).resolve().parent / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


P15 = _module("bonus_letters_15", "15bonus_letters.py")       # its last frame, its layout
P04 = _module("letter_patterns_04", "04letter_patterns.py")   # its dotted tiles

OFF = P15.OFF                            # a shift that takes a thing off the frame
SIDE_OFF = 16.0                          # 10's: off to the side
DASH = "–"                               # bonus_analysis's: the word goes on past the pattern

# a: the board (the script's puzzle and category), 15's layout
PHRASE, CATEGORY = "WATCHING A\nVIDEO", "WHAT ARE YOU DOING?"   # on 2 lines (the script's); the ? as every other scene (the user)
GIVEN = ("RSTLN", "E")                   # 15's
NEW_SLOTS = (3, 1)                       # 15g's three consonants and a vowel

# b-c: the patterns' letters
ING_AT = (0, (5, 7))                     # the I and G of word 0, WATCHING
A_AT = (1, (0,))                         # word 1, the lone A
UNDO_EACH = 0.25                         # 15d's

# e: the leaders' tables
LEAD_TITLE = "Top Bonus Letter Picks"    # the user's; 15's title size and place
LEAD_HEADS = {"3": "3 Consonants", "4": "4 Consonants"}   # the user's
LEAD_X = (-3.6, 3.6)                     # each table's centre
LEAD_HEAD_Y = 2.25                       # its name
LEAD_ROW_Y0, LEAD_PITCH = 1.15, 0.95
LEAD_TILE = 0.7                          # the top set's tiles
LEAD_REST = 0.82                         # the rest, a little smaller (the user's)
LEAD_VOWEL_GAP = 0.6                     # consonants to vowel, in tile widths at that scale
LEAD_HEAD = 38

# f: the predictable patterns filled in, in sections, in three columns (the user's): words;
# starts and middles; ends
COLUMNS = (("whole",), ("start", "interior"), ("end",))
SECTION_GAP = 0.6                        # rows' worth of space between sections
SURE_TILE = 0.44
SURE_CELL = 26
SURE_TOP = 4.0                           # the first row's y
PCT_GAP = 0.25                           # a word's tiles to its %
COLUMN_MARGIN = 0.5                      # the outer columns' distance from the frame's edge

# g: the open patterns
OPEN_TILE = 0.48
OPEN_CELL = 28
OPEN_PITCH = 0.92
SECTIONS_G = ("whole", "start", "end")   # g's sections, in order (the user's)
OPEN_GAP = 0.6                           # the pattern to its first outcome
OUTCOME_GAP = 0.4                        # an outcome's % to the next outcome
PCT_BUFF = 0.12                          # a case's tiles to its %


def _dots(scale, n):
    """04's dotted tiles, `n` deep, nearest the word first, as a list."""
    return [P04._dotted(scale, f) for f in list(reversed(P04.DOT_FADES))[:n]]


def _mark_filled(word, core):
    """`word`'s tiles (a case of the pattern `core`, no dashes): each letter `core` leaves
    blank dark green on a pale green tile (f and g, the user's)."""
    for cell, ch in zip(word.cells, core):
        if ch == "_":
            cell[0].set_fill(INFERRED_FILL)
            cell[1].set_color(LETTER_GREEN)
    return word


def _pattern(key, scale, case=None):
    """`key`'s tiles (bonus_analysis's notation: `_` a blank, a leading DASH an ending, a
    trailing one a start, both an interior run), with 04's three dotted tiles on each side the
    word goes on. With `case`, its letters filled in instead, the ones `key` does not show
    dark green on a pale green tile (f, the user's). `.word` is the pattern's own tiles."""
    before, after = key.startswith(DASH), key.endswith(DASH)
    core = key.strip(DASH)
    word = tiles(core if case is None else case, scale)
    if case is not None:
        _mark_filled(word, core)
    pitch = (TILE_W + TILE_GAP) * scale
    g = VGroup(word)
    for on, end, side in ((before, word.cells[0], LEFT), (after, word.cells[-1], RIGHT)):
        if not on:
            continue
        for k, d in enumerate(_dots(scale, len(P04.DOT_FADES))):
            d.shift(end.get_center() + side * pitch * (k + 1) - d.cells[0].get_center())
            g.add(d)
    g.word = word
    return g


def lead_table(top, name, x, pcts=None, pct_size=None):
    """e's table centred on `x`: its name, then the sets `top` (best first, `letters` vowel
    first), each as tiles (consonants then the vowel, as players say them). Module level so the
    bonus video's cards draw the same table; `pcts`, a % right of each row (the cards')."""
    head = crisp_text(name, font_size=LEAD_HEAD, color=WHITE,
                      weight=BOLD).move_to([x, LEAD_HEAD_Y, 0])
    rows = VGroup()
    for k, r in enumerate(top):
        # the consonants, a gap, the vowel (the user's); all but the top a little smaller
        scale = LEAD_TILE * (1 if k == 0 else LEAD_REST)
        cons, vowel = tiles(r["letters"][1:], scale), tiles(r["letters"][0], scale)
        vowel.next_to(cons, RIGHT, buff=LEAD_VOWEL_GAP * scale)
        row = VGroup(cons, vowel)
        if pcts is not None:
            row.add(crisp_text(pcts[k], font_size=pct_size, color=WHITE)
                    .next_to(vowel, RIGHT, buff=LEAD_VOWEL_GAP * scale))
        # the same gap between every pair of rows, the bigger top row's included (the
        # user's): the gap the smaller rows have at LEAD_PITCH apart
        if k == 0:
            row.move_to([x, LEAD_ROW_Y0, 0])
        else:
            row.move_to([x, 0, 0]).align_to(rows[-1], UP).shift(
                DOWN * (rows[-1].height + LEAD_PITCH - row.height))
        rows.add(row)
    return VGroup(head, rows)                # no stripes (the user's)


def sure_table(sure):
    """f's predictable patterns `sure` in three columns: words; starts then middles; ends.
    Module level so the bonus video's cards draw the same table for another letter set."""
    # each row the case filled in with its dotted tiles (no blank pattern, the user's);
    # a column's sections in order, a gap between them, no headings (the user's)
    columns = [[[r for r in sure if r["kind"] == k] for k in kinds]
               for kinds in COLUMNS]
    columns = [[s for s in c if s] for c in columns]
    height = lambda c: sum(len(s) for s in c) + SECTION_GAP * (len(c) - 1)
    pitch = 2 * SURE_TOP / (max(height(c) for c in columns) - 1)
    built = []
    for column in columns:
        rows, y = [], SURE_TOP
        for s in column:
            for r in s:
                rows.append((_pattern(r["pattern"], SURE_TILE, case=r["case"]),
                             crisp_text(pct(r["pct"]), font_size=SURE_CELL, color=WHITE), y))
                y -= pitch
            y -= SECTION_GAP * pitch
        built.append(rows)
    # each column: the tiles right-aligned on a seam, the %s left-aligned after it; the
    # columns spread with equal gaps between their edges
    widths = [(max(p.width for p, _, _ in rows), max(t.width for _, t, _ in rows))
              for rows in built]
    span = 2 * (config.frame_x_radius - COLUMN_MARGIN)
    gap = (span - sum(a + PCT_GAP + b for a, b in widths)) / (len(widths) - 1)
    left = -span / 2
    out = VGroup()
    for rows, (a, b) in zip(built, widths):
        seam = left + a
        col = VGroup()
        for p, t, y in rows:
            p.shift([seam - p.get_right()[0], y - p.word.get_y(), 0])
            t.move_to([seam + PCT_GAP + t.width / 2, y, 0])
            col.add(VGroup(p, t))
        out.add(col)
        left = seam + PCT_GAP + b + gap
    assert gap > 0.4, f"f's columns are {gap:.2f} apart"
    assert pitch > SURE_TILE * 1.05, "f's rows are too tight"
    return fits(out, "f's patterns")


class BonusPatterns(WheelOfFortuneScene):
    """BEAT MAP
    board_in      — a: 15's charts off the top; the board and both boxes up from the bottom
    ing           — b: the I and G round the N lit blue, then shown dark green
    lone_a        — c: I and G undone; the A lit, shown dark green, undone
    combos        — d: players' six favourite combos, into the box and onto the board
    leaders       — e: the board off the top; the top 5 combos up
    sure_patterns — f: the tables off the top; the predictable patterns up
    open_patterns — g: those off to the left; the open patterns in from the right
    """

    def setup_scene(self):
        # 15's last frame (15zd), rebuilt from 15's own builders and constants: the title and
        # subtitle, the four charts with every line drawn in 15zd's look (P15.END_FOCUS) and
        # their end tiles; 15zd takes the 2015 marks off
        S = P15.BonusLetters
        ns = SimpleNamespace(add=lambda *m: None)
        for name in ("_chart", "_tile_spot", "_line_style", "_tiles", "_setup_charts"):
            setattr(ns, name, MethodType(getattr(S, name), ns))
        ns._setup_charts()
        ns.coming.shift(UP * OFF)                # _setup_charts readies them to come up
        lines, end_tiles = [], []
        for c in ns.charts:
            for l, line in c.lines.items():
                w, o = ns._line_style(c, l, P15.END_FOCUS)
                lines.append(line.set_stroke(width=w, opacity=o))
            ns._tiles(c, P15.END_FOCUS)          # places the lit letters' tiles
            end_tiles += [c.tiles[l].set_opacity(1) for l in c.shown]
        self.prev = VGroup(ns.l_title, ns.l_sub, *ns.charts, *lines, *end_tiles)
        self.add(self.prev)

    # ── the beats' steps ──────────────────────────────────────────────────────────────
    def _send(self, leaving, coming, run_time):
        """15's swap: `leaving` off the top as `coming` (built in place) comes up from the
        bottom."""
        coming.shift(DOWN * OFF)
        self.whoosh_sfx(run_time)
        self.play(leaving.animate.shift(UP * OFF), coming.animate.shift(UP * OFF),
                  run_time=run_time)
        self.remove(leaving, *leaving.submobjects)

    def _cells(self, at):
        """The board cells (row, col) of word `at[0]`'s letters at `at[1]`."""
        word = self.board.words()[at[0]]
        return [word[i] for i in at[1]]

    def _chars(self, cells):
        at = {(r, c): ch for r, c, ch in self.board.puzzle}
        return [at[rc] for rc in cells]

    def _light(self, cells, run_time, also=()):
        """`cells`' tiles lit blue together (Board.tint), the glock as they light; `also`:
        animations played alongside (c: the I and G undone)."""
        self.sfx(P15.GLOCK[0], gain=P15.GLOCK[1])
        self.play(self.board.tint(cells, LIT_COLOR, run_time), *also, run_time=run_time)

    def _green(self, cells, run_time):
        """`cells`' tiles back to white showing their letters in dark green, the thud."""
        b = self.board
        glyphs = [b.letters[rc].set_color(LETTER_GREEN) for rc in cells]
        b._shown.update(cells)
        self.sfx(LETTER_THUD[0], gain=LETTER_THUD[1])
        self.play(b.tint(cells, WHITE, run_time),
                  UpdateFromAlphaFunc(b, lambda _, a: [g.set_opacity(a) for g in glyphs]),
                  run_time=run_time)

    def _undo_anim(self, cells, run_time, each):
        """15's undo, the board only, as an animation to play (with `also` beside it): `cells`'
        letters, last first, each fading out over `each`, the starts spread across `run_time`,
        the thud at each start. Call `_undone(cells)` after the play."""
        b = self.board
        glyphs = [b.letters[rc] for rc in cells][::-1]
        starts = [i * (run_time - each) / max(1, len(glyphs) - 1) for i in range(len(glyphs))]

        def step(_, a):
            for g, t0 in zip(glyphs, starts):
                g.set_opacity(1 - smooth(np.clip((a * run_time - t0) / each, 0, 1)))
        for t0 in sorted(set(starts)):           # letters going together share one thud
            self.sfx(LETTER_THUD[0], at=t0, gain=LETTER_THUD[1])
        return UpdateFromAlphaFunc(b, step, rate_func=linear)

    def _undone(self, cells):
        """The undone letters back to black, hidden."""
        for rc in cells:
            self.board.letters[rc].set_color(BLACK)
        self.board._shown.difference_update(cells)

    def _undo(self, cells, run_time, each):
        self.play(self._undo_anim(cells, run_time, each), run_time=run_time)
        self._undone(cells)

    def _board_states(self, combo):
        """{cell: its look} for `combo` (a cache entry): 'plain' for the combo's letters,
        'green' for a letter its patterns predict rightly, ('red', letter) for a wrong one."""
        b = self.board
        words = b.words()
        states = {(r, c): "plain" for r, c, ch in b.puzzle if ch in combo["letters"]}
        for w, pos, ch, right in combo["inferred"]:
            states[words[w][pos]] = "green" if right else ("red", ch)
        return states

    def _red(self, rc, ch):
        """`ch` on cell `rc`'s tile in CRIMSON (scoreboard's MISS_BORDER, a wrong letter),
        set as the board's own letters are (Board._glyph, then the board's scale)."""
        tile = self.board.tile(*rc)
        return Board._glyph(ch, tile, LETTER_FONT_SIZE).set_color(CRIMSON).scale(
            BOARD_SCALE, about_point=tile.get_center())

    def _combo(self, combo, run_time):
        """`combo`'s letters (three consonants then the vowel) into the right box, each slot's
        dash or old letter fading to the new one, and onto the board with the letters its
        patterns predict (dark green, or CRIMSON where wrong), the last combo's going as these
        come: one play, the ping as it starts (15's `_fill`, 15m's board)."""
        letters = combo["letters"]
        box, b = self.box, self.board
        fades = []                               # (mobject, 1 fading in / 0 out, a stroke?)
        olds = []
        for k, ch in enumerate(letters):
            old = box.letters[k]
            if old is not None and old.char == ch:
                continue
            new = box.letter(k, ch).set_opacity(0)
            new.char = ch
            box.add(new)
            box.letters[k] = new
            fades.append((new, 1, False))
            if old is None:
                fades.append((box.dashes[k], 0, True))
            else:
                fades.append((old, 0, False))
                olds.append(old)
        # the board, cell by cell: the true letter shown plain or green, or a red guess
        color = {"plain": BLACK, "green": ManimColor(LETTER_GREEN)}
        was, now = self.board_states, self._board_states(combo)
        recolor, gone = [], []                   # (glyph, from, to); red glyphs to remove
        for rc in set(was) | set(now):
            o, n = was.get(rc), now.get(rc)
            if o == n:
                continue
            g = b.letters[rc]
            if o in color and n in color:        # shown both times: only its colour moves
                recolor.append((g, color[o], color[n]))
                continue
            if o in color:
                fades.append((g, 0, False))
            elif o is not None:                  # a red guess going
                red = self.reds.pop(rc)
                fades.append((red, 0, False))
                gone.append(red)
            if n in color:
                g.set_color(color[n])
                fades.append((g, 1, False))
            elif n is not None:                  # a red guess coming
                red = self._red(rc, n[1]).set_opacity(0)
                b.add(red)
                self.reds[rc] = red
                fades.append((red, 1, False))
            if n in color:
                b._shown.add(rc)
            else:
                b._shown.discard(rc)
        self.board_states = now

        def step(_, a):
            for m, up, stroke in fades:
                f = a if up else 1 - a
                if stroke:
                    m.set_stroke(opacity=f)
                else:
                    m.set_opacity(f)
            for g, c0, c1 in recolor:
                g.set_color(interpolate_color(c0, c1, a))
        self.sfx(PING[0], gain=PING[1])
        self.play(UpdateFromAlphaFunc(box, step), UpdateFromAlphaFunc(b, lambda *_: None),
                  run_time=run_time)
        for old in olds:
            box.remove(old)
        for red in gone:
            b.remove(red)
        for rc, s in was.items():                # a letter hidden again is black
            if rc not in now and s in color:
                b.letters[rc].set_color(BLACK)

    # a : 15's charts off the top; the board, the RSTLNE box and an empty box up
    def _setup_board_in(self):
        board = Board()
        board.show_puzzle(PHRASE)                # before scaling: its letters scale too
        board.scale(BOARD_SCALE, scale_stroke=True)
        board.show_letters("".join(GIVEN))       # RSTLNE given: on the board from the start
        pill = CategoryPill(CATEGORY)
        # 15's equal gaps: the frame's top to the board, the pill to the boxes, the boxes to
        # the frame's bottom
        h = config.frame_y_radius
        gap = (2 * h - board.frame.height - P15.PILL_GAP - pill.height - BOX_H) / 3
        board.move_to([0, h - gap - board.frame.height / 2, 0])
        pill.next_to(board.frame, DOWN, buff=P15.PILL_GAP)
        box_y = -h + gap + BOX_H / 2
        given = LetterBox(len(GIVEN[0]), len(GIVEN[1]))
        given.move_to([-P15.BOX_EDGE + given.width / 2, box_y, 0])
        for k, ch in enumerate("".join(GIVEN)):  # as 15e left it
            given.letters[k] = given.letter(k, ch)
            given.letters[k].char = ch
            given.add(given.letters[k])
            given.dashes[k].set_stroke(opacity=0)
        self.box = LetterBox(*NEW_SLOTS)
        self.box.move_to([P15.BOX_EDGE - self.box.width / 2, box_y, 0])
        assert DATA["puzzle"] == " ".join(PHRASE.split()), "the cache's puzzle is not a's"
        self.board, self.board_states, self.reds = board, {}, {}
        self.view = VGroup(board, pill, given, self.box)
        fits(self.view, "a's board")

    @subscene
    def board_in(self):
        self._setup_board_in()
        self._send(self.prev, self.view, 1.5)
        self.prev = None

    # b : the I and G round the N lit blue, then shown in dark green
    @subscene
    def ing(self):
        cells = self._cells(ING_AT)
        assert self._chars(cells) == ["I", "G"], "not the I and G"
        self._light(cells, 0.4)
        self.wait(0.3)
        self._green(cells, 0.4)

    # c : the I and G undone as the lone A lights blue (the user); the A shown dark green,
    #     then undone too (the user)
    @subscene
    def lone_a(self):
        ing, a = self._cells(ING_AT), self._cells(A_AT)
        assert self._chars(a) == ["A"], "not the A"
        undo = self._undo_anim(ing, 0.5, 0.5)    # together (the user): each over the whole
        self._light(a, 0.5, also=[undo])
        self._undone(ing)
        self.wait(0.3)
        self._green(a, 0.4)
        self.wait(0.8)
        self._undo(a, run_time=UNDO_EACH, each=UNDO_EACH)

    # d : players' six favourite combos, each into the box and onto the board in one play
    @subscene
    def combos(self):
        step = 0.9                               # the same for every combo (lockstep)
        for k, combo in enumerate(DATA["combos"]["predicted"]):
            if k:
                self.wait(0.4)
            self._combo(combo, step)

    # e : the board off the top; the model's top 5 combos now, with 3 consonants and with the
    #     Wild Card, up from the bottom (the user's)
    def _lead_table(self, size, x):
        return lead_table(DATA["top"][size], LEAD_HEADS[size], x)

    def _setup_leaders(self):
        title = crisp_text(LEAD_TITLE, font_size=P15.TITLE_SIZE, color=WHITE,
                           weight=BOLD).move_to([0, P15.TITLE_Y, 0])
        tables = [self._lead_table(s, x) for s, x in zip(LEAD_HEADS, LEAD_X)]
        a, b = tables
        assert a.get_right()[0] < b.get_left()[0] - 0.3, "the leaders' tables meet"
        assert max(t[0].get_top()[1] for t in tables) < title.get_bottom()[1] - 0.3, \
            "e's headings meet the title"
        self.lead = fits(VGroup(title, *tables), "e's tables")

    @subscene
    def leaders(self):
        self._setup_leaders()
        self._send(self.view, self.lead, 1.5)
        self.view = self.board = self.box = None

    # f : the tables off the top; every predictable pattern up, in two columns
    def _setup_sure(self):
        self.sure = sure_table(DATA["sure"])

    @subscene
    def sure_patterns(self):
        self._setup_sure()
        self._send(self.lead, self.sure, 1.5)
        self.lead = None

    # g : f off to the left as the open patterns, each with its top outcomes, come in from
    #     the right (10's _next_table)
    def _setup_open(self):
        # words, then starts, then ends, each its own section (the user's), ranked within
        kinds = [k for k in SECTIONS_G if any(r["kind"] == k for r in DATA["open"])]
        rows = [r for k in kinds for r in DATA["open"] if r["kind"] == k]
        built = []
        for r in rows:
            p = _pattern(r["pattern"], OPEN_TILE)
            outs = []
            for o in r["outcomes"]:
                t = _mark_filled(tiles(o["case"], OPEN_TILE), r["pattern"].strip(DASH))
                n = crisp_text(pct(o["pct"]), font_size=OPEN_CELL, color=WHITE)
                n.next_to(t, RIGHT, buff=PCT_BUFF)
                outs.append(VGroup(t, n))
            built.append((p, outs))
        # columns: the patterns right-aligned, each outcome column as wide as its widest
        pat_w = max(p.width for p, _ in built)
        n_out = max(len(o) for _, o in built)
        out_w = [max(o[i].width for _, o in built if len(o) > i) for i in range(n_out)]
        total = pat_w + OPEN_GAP + sum(out_w) + OUTCOME_GAP * (n_out - 1)
        x0 = -total / 2
        opn = VGroup()
        y = OPEN_PITCH
        for k, (p, outs) in enumerate(built):
            y -= OPEN_PITCH
            if k and rows[k]["kind"] != rows[k - 1]["kind"]:
                y -= SECTION_GAP * OPEN_PITCH    # a gap between sections, no headings (f's)
            p.shift([x0 + pat_w - p.get_right()[0], y - p.word.get_y(), 0])
            row = VGroup(p)
            left = x0 + pat_w + OPEN_GAP
            for o, w in zip(outs, out_w):
                o.shift([left - o.get_left()[0], y - o[0].get_y(), 0])
                row.add(o)
                left += w + OUTCOME_GAP
            opn.add(row)
        opn.set_y(0)                             # the block centred top to bottom
        self.open = fits(opn, "g's patterns")

    @subscene
    def open_patterns(self):
        self._setup_open()
        self.open.shift(RIGHT * SIDE_OFF)
        self.whoosh_sfx(1.5)
        self.play(self.sure.animate.shift(LEFT * SIDE_OFF),
                  self.open.animate.shift(LEFT * SIDE_OFF), run_time=1.5)
        self.remove(self.sure)
        self.sure = None
