"""Scene 15: the bonus round's letters. The old rule (pick five consonants and a vowel), the
RSTLNE everyone settled on, the rule since 1988 (RSTLNE given, pick three and a vowel); how
much of a puzzle RSTLNE covers; CDMA; and the bonus round's letter frequencies over time.

  a board_in       — 14's table off the top as the empty LIKE AND SUBSCRIBE board (FAMOUS DUO)
                     comes up from the bottom
  b old_box        — a box up from the bottom, bottom right: five consonant dashes and a vowel
                     dash; B C D F G and A replace them one at a time, a ping each
  c old_show       — every tile of those letters, in board order, lit then shown
  d undo           — one at a time, last first, each box letter back to its dash with its
                     letters on the board, a thud each
  e given_r        — R into the box, a ping
  f given_s        — S, the same
  g given_t        — T
  h given_l        — L
  i given_n        — N
  j given_e        — E (the old e, R S T L N E, split a letter a beat: the user)
  k rstlne_show    — RSTLNE on the board, in board order
  l given_left     — the RSTLNE box to the bottom left
  m new_box        — a three-and-one box up, bottom right (l and m: one beat, split by the user)
  n freq_title     — the board off the top as Letter Frequency comes up from the bottom
  o pie_english    — RSTLNE in English text: the left pie fans in with its title
  p pie_regular    — in regular rounds: the middle pie
  q pie_bonus      — in bonus rounds (2022-2026): the right pie
  r back_to_board  — the pies off the bottom as the board and both boxes come back down
  s cdma_c         — C into the right box, a ping (0.2 s each, the user)
  t cdma_d         — D
  u cdma_m         — M
  v cdma_a         — A
  w cdma_show      — their tiles on the board, in board order (M has none)
  x letter_charts  — the board off the top as Bonus Round Letter Frequencies, its subtitle
                     and Consonant / Vowel Guesses come up; the lines drawn with CDMA already
                     lit and the rest faded, the end tiles with them; no line sound (the user)
  y appear_to_2003 — the top charts dim as Consonant / Vowel Frequency come up; their lines
                     drawn, CDMA lit, to the window ending 2003 (the user: a pause there)
  z appear_rest    — the rest of the way, the end tiles with them
  za deemph        — everything back to plain
  zb emph_ghpo     — G, H, P and O emphasised on all four
  zc mark_2015     — a line through 2015 on the two appearance charts
  zd emph_top      — the 2015 lines out as every vowel and the six most-guessed consonants (C M D H P G, the
                     latest window's) emphasised on all four (the user)

THE SCRIPT HAS ONE BEAT FOR y AND z (its 15o, "De-emph top charts while bringing Consonant
Appearances ..."): the user split it at 2003, so the script's 15p-r are za-zc here.

The puzzle is the script's, LIKE AND SUBSCRIBE (FAMOUS DUO, 14's chosen category).

Follows scene 14 (animated), so it opens on 14's last frame (14p: the five rows by Adjusted
Odds, Win Rate and Category Use), rebuilt in setup_scene from 14's own builders and constants
(as 10 opens on 09) and sent off the top in a. Checked against a render of 14p's last frame.
Scene 16 is animated and unwritten, so 15 ends with the four charts up, for 16 to send off.

NUMBERS: all from assets/bonus_letters_cache.json (assets/bonus_letters_data.py), each
checked against the notebooks' saved output where one exists:
  pies (o-q)    — each of R S T L N E as a % of all letters, and Other the rest.
                  English text: `next_letter.letter_shares` over hangman's word list weighted
                  by `hangman_weights` (the user's approval; no saved figure): RSTLNE 45.0%.
                  Regular rounds: `letter_shares` over every regular puzzle's answer, no final
                  spin (regular.ipynb cell 23, 18,586 puzzles): 44.2%. Bonus rounds: the
                  window 2022-2026 of bonus.ipynb cell 17 (`bonus_analysis.window_shares`,
                  weighted by letters): 29.7% (the VO's "below 30%").
  lines (x-zc)   — trailing 5-year windows by their last year, 1996-2026, over `load_filtered`'s
                  dated rounds: Guesses, a letter's % of the 6,036 rounds whose base pick
                  (`base_pick`, three consonants and a vowel, the Wild Card letter out) chose it
                  (bonus.ipynb cell 15); Appearances, its % of the window's answer letters
                  (cell 17). Every choosable letter: 16 consonants (Y one), A I O U.

REUSE MAP
  14's end (setup)  — to come: 14's own builders, once 14 is settled
  board + pill (a)  — board `Board.show_puzzle` at scoreboard BOARD_SCALE, `CategoryPill`
                      (scoreboard.py:145); the swap 12a's (12express.py:320-330): what is
                      there off the top as the new comes up from the bottom, whoosh_sfx
  letter boxes (b-m) — assets/letter_box.py `LetterBox` (NEW, the user's): a rounded box, navy, white border; dashes and letters
                      LIGHT_BLUE for a consonant, LIGHT_RED for a vowel (07's VOWEL_BAR,
                      07vowel_cost.py:271; the user: the light palette on navy); letters
                      crisp_text bold; up from the bottom with quick_whoosh_sfx (14b's,
                      14bonus_categories.py:182-183); moved with move_sfx (14k's, :317)
  box fill (b, e-j)   — each dash fading to its letter, PING (as config `play_bubble`)
  reveal (c, k)     — board `reveal_letters` (added for 15c), 05's timing (step 0.4, delay
                      0.6, 05tier_list.py:165) with a glock per tile lit and the thud per
                      letter shown (09prize_wedge.py:231-235)
  undo (d)          — the scene's `_undo`, after 09's (09prize_wedge.py:246-270): one letter at a
                      time, last first, the box's letter and its board letters together, the
                      letter thud each (the user)
  title (n, x)      — crisp_text 44 bold white at y 3.5 (03j's, 14's TITLE_SIZE, TITLE_Y); x's
                      subtitle smaller under it (the script's)
  pies (o-q)        — tiles `legend_pie`'s build, Other's key row left out (the user), with 03's grid-pie sizes (03first_guess.py:194-196),
                      03's PIE_COLORS and 04's LIGHT_GREEN for the sixth, Other MUTED_GREY;
                      `hide_all` then `fan_all(extra=[its title's FadeIn])` (03first_guess.py:
                      899-911); titles 32 bold over each (the user's names)
  back (r)          — 07t's reverse swap (07vowel_cost.py:1140-1146), whoosh_sfx
  CDMA (s-w)        — b's fill, then c's board-order reveal
  charts (x-zc)      — bpkfigures `get_line_graph`, WHITE ink, as 14l's (14bonus_categories.py:
                      436-467): % y ticks and years at CHART_TEXT_SIZE, titles 28 bold, x ticks
                      2000 / 2010 / 2020; frame in with a's swap; lines drawn left to right (as Create)
                      (yahtzee 08line_graph.py:142-156, wordle 16multiwordle.py:1158-1170),
                      no sound (the user); emphasis yahtzee 08's `_focus` (thick, the rest at DIM_OP,
                      08line_graph.py:99-111), a letter tile at a lit line's end
                      (`spread_label_ys`); y's bottom charts in with a rising FadeIn
  2015 (zc)          — 07d's line: Create over LINE50_DRAW's length, its sound (07vowel_cost.py:
                      637-648), WHITE

SETTLED (the user, 2026-11-10): blank start until 14 existed (it does now); the undo one
letter at a time, box and board together, with the thud (no undo sound exists); the box filled one letter at a time, a ping each; a navy
box with a white border, the light palette; the full board raised with the boxes below; the
reveal in board order; 15n dropped from the script; six slices and Other; the bonus pie over
2022-2026; titles above the pies; line charts by window end year, every letter, each its own
colour, equal widths, end tiles on lit lines; the letter-share functions in the pipeline.

FLAGGED (guesses the script and the user did not settle):
  - letter_box.py's sizes, BOX_EDGE; the box's letters' size; PILL_GAP
  - the pies' and charts' sizes and places; the pie titles' size (32); the subtitle's (30)
  - the line colours: C D M G H P A O fixed and far apart, the rest the light palette in turn
  - y's two plays: the bottom charts in, then their lines to 2003; the draws' run times

Render:  render 15a --very-fast
"""
import importlib.util
from types import SimpleNamespace
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from assets.board import Board
from assets.scoreboard import CategoryPill, BOARD_SCALE
from bpkfigures.line_graph import get_line_graph, line_point, spread_label_ys
from bpkfigures.pie_chart import get_pie_chart
from assets.tiles import fits, tiles, LegendLabel
from assets.letter_box import LetterBox, BOX_H
from assets.bonus_letters_data import load

DATA = load()
LINES = DATA["lines"]


def _module(name, file):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).resolve().parent / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


P14 = _module("bonus_categories_14", "14bonus_categories.py")   # its last frame

OFF = 9.5                                # 05's: a shift that takes a thing off the frame
TITLE_Y, TITLE_SIZE = 3.5, 44            # 03j's title

# a: the board (the script's puzzle and category)
PHRASE, CATEGORY = "LIKE AND\nSUBSCRIBE", "FAMOUS DUO"   # on 2 lines (the user)
PILL_GAP = 0.2                           # the board's bottom to the pill's top

# b-l: the letter boxes
BOX_EDGE = 7.2                           # a box's outer edge, from the frame's centre
OLD_PICK = ("BCDFG", "A")                # the script's
GIVEN = ("RSTLN", "E")                   # the script's
NEW_SLOTS = (3, 1)                       # m: three consonants and a vowel

FILL_SHARE = 0.6                         # of each letter's turn, spent fading in
REVEAL_STEP, REVEAL_DELAY = 0.4, 0.6     # 05's


# o-q: the pies (03's grid pies: radius, legend tile scale, label size)
PIE_NAMES = ["R", "S", "T", "L", "N", "E", "Other"]
PIE_COLORS = [ACCENT_GOLD, ManimColor(WHEEL_PINK), ManimColor(LIGHT_TEAL), LIGHT_PURPLE,
              LIGHT_ORANGE, LIGHT_GREEN]  # 03's five, then 04's LIGHT_GREEN for the sixth
OTHER_COLOR = MUTED_GREY                 # 03's
PIES = [("english", "English Text"), ("regular", "Regular Rounds"),
        ("bonus", "Bonus Rounds")]       # the user's titles, left to right
PIE_X = (-5.3, 0.0, 5.3)                 # each pie and its legend centred here
PIE_Y, PIE_R = -0.7, 1.1
PIE_TILE, PIE_LABEL, PIE_GAP = 0.38, 24, 0.4   # 03's GRID_TILE, GRID_LABEL; a gap to fit
PIE_TITLE_GAP, PIE_TITLE_SIZE = 0.45, 32   # a title over its pie and key

# x-zc: the line charts, 2 x 2, equal widths (the user's)
SUBTITLE = "(5-Year Running Average)"    # the script's parenthetical, smaller
SUBTITLE_SIZE = 30
SUBTITLE_GAP = 0.12
CHARTS = [("guess_cons", "Consonant Guesses"), ("guess_vowels", "Vowel Guesses"),
          ("appear_cons", "Consonant Frequency"), ("appear_vowels", "Vowel Frequency")]
CHART_X = (-4.1, 4.1)                    # the plot boxes' centres: left and right
CHART_Y = (0.75, -2.75)                  # top and bottom
CHART_W, CHART_H = 5.6, 2.1
CHART_TITLE_SIZE = 28                    # 13's corner chart title
CHART_TEXT_SIZE = 22                     # 14l's (13's ROUNDS_TEXT_SIZE)
CHART_TITLE_GAP = 0.3
YEAR_TICKS = [2000, 2010, 2020]
# each letter its own colour (the user's), the same on every chart. The letters the script
# emphasises take fixed colours, far apart in hue within each set (C D M A; G H P O); the
# rest take the light palette in turn
LINE_PALETTE = [ACCENT_GOLD, ManimColor(WHEEL_PINK), ManimColor(LIGHT_TEAL), LIGHT_PURPLE,
                LIGHT_ORANGE, LIGHT_GREEN, LIGHT_RED, LIGHT_YELLOW, LIGHT_BLUE]
FIXED_COLORS = {"C": ManimColor(WHEEL_PINK), "D": ManimColor(LIGHT_TEAL), "M": LIGHT_YELLOW,
                "G": LIGHT_ORANGE, "H": LIGHT_GREEN, "P": LIGHT_PURPLE,
                "A": ACCENT_GOLD, "O": ManimColor(LIGHT_TEAL),
                "U": LIGHT_PURPLE}   # U: the cycle gave it O's teal, and zd lights both (the user)
BASE_SW, FOCUS_SW, DIM_OP = 4.0, 7.0, 0.16   # yahtzee 08line_graph's _focus
END_TILE = 0.3                           # an emphasised line's letter tile at its end
END_GAP = 0.2
CDMA = ["C", "D", "M", "A"]              # the script's
GHPO = ["G", "H", "P", "O"]              # the script's
PAUSE_YEAR = 2003                        # y: the user's "about 2003"
MARK_YEAR = 2015                         # zc: the script's
# zd: every vowel, and the six most-guessed consonants in the latest window (the user's)
TOP_GUESSED = sorted(LINES["guess_cons"], key=lambda l: -LINES["guess_cons"][l][-1])[:6]
VOWEL_LINES = list(LINES["guess_vowels"])
END_FOCUS = VOWEL_LINES + TOP_GUESSED   # zd's look, the scene's last: 16 rebuilds it from this
MARK_STROKE = 4


def _no_other_key(chart):
    """`chart` (a legend pie, Other last) without Other's key row, the other rows moved down
    half a row so the key stays centred on the pie."""
    chart.labels.submobjects[-1] = VGroup()
    for row in chart.labels[:-1]:
        row.shift(DOWN * PIE_GAP / 2)
    return chart


class BonusLetters(WheelOfFortuneScene):
    """BEAT MAP
    board_in     — a: 14's table off the top; the empty board up from the bottom
    old_box      — b: the five-and-one box up; B C D F G, A into it
    old_show     — c: those letters on the board, in board order
    undo         — d: off the board; the box back to dashes
    given_r      — e: R into the box
    given_s      — f: S
    given_t      — g: T
    given_l      — h: L
    given_n      — i: N
    given_e      — j: E
    rstlne_show  — k: RSTLNE on the board
    given_left   — l: the RSTLNE box to the bottom left
    new_box      — m: the three-and-one box up, bottom right
    freq_title   — n: the board off the top; Letter Frequency up from the bottom
    pie_english  — o: English text's pie
    pie_regular  — p: regular rounds' pie
    pie_bonus    — q: bonus rounds' pie
    back_to_board — r: the pies off the bottom; the board back down
    cdma_c       — s: C into the box
    cdma_d       — t: D
    cdma_m       — u: M
    cdma_a       — v: A
    cdma_show    — w: C, D, A on the board
    letter_charts — x: the board off; the title and the Guesses charts up; lines, CDMA lit
    appear_to_2003 — y: the top charts dim; the Frequency charts up; lines to 2003
    appear_rest  — z: the lines the rest of the way
    deemph       — za: everything plain
    emph_ghpo    — zb: G, H, P, O
    mark_2015    — zc: a line through 2015 on the appearance charts
    emph_top     — zd: every vowel and the top six guessed consonants
    """

    def setup_scene(self):
        # 14's last frame (14p), rebuilt from 14's own builders and constants (as 10 opens
        # on 09): the five rows by Adjusted Odds, Win Rate's column gone, both charts with
        # every line drawn and labelled, every row at full
        S, ns = P14.BonusCategories, SimpleNamespace()
        kept = [r for r in P14.CATS if r["puzzles"] >= P14.COMMON]
        ranked = sorted(kept, key=lambda r: -r["odds"])
        cells, heads, stripes = S._five_layout(ns, ranked)
        table = [*heads, *[m for cs in cells.values() for m in cs], stripes]
        win = [{"label": "Win Rate", "color": P14.WIN_LINE, "values": P14.YEARS["win_rate"]}]
        win_frame, win_lines, _ = S._chart(ns, P14.CHART_TITLES[0], win, P14.CHART_Y[0], False)
        use = [{"label": c, "color": P14.USE_COLORS[c], "values": v}
               for c, v in P14.YEARS["use"].items()]
        use_frame, use_lines, labels = S._chart(ns, P14.CHART_TITLES[1], use, P14.CHART_Y[1], True)
        # the labels where 14m-p leave them: drawn PHRASE, THING, WHAT ARE YOU DOING?, then
        # the rest, spread over all of them
        order = ["PHRASE", "THING", "WHAT ARE YOU DOING?"]
        order += [c for c in use_lines if c not in order]
        ys = spread_label_ys([(labels[c].natural_y, labels[c].height) for c in order],
                             P14.LINE_GAP)
        for c, y in zip(order, ys):
            labels[c].set_y(y)
        self.tbl = VGroup(*table, win_frame, *win_lines.values(), use_frame,
                          *use_lines.values(), *labels.values())
        self.add(self.tbl)

    # ── the beats' steps ──────────────────────────────────────────────────────────────
    def _fill(self, box, letters, run_time, also=()):
        """`letters` into `box`'s empty slots, in order, one at a time across `run_time`,
        each dash fading to its letter with the ping as it starts. `also`: animations
        played alongside (s: the letter's tiles on the board)."""
        slots = [k for k, l in enumerate(box.letters) if l is None][:len(letters)]
        each = run_time / len(slots)
        news = []
        for i, (k, ch) in enumerate(zip(slots, letters)):
            new = box.letter(k, ch).set_opacity(0)
            new.char = ch
            box.letters[k] = new
            box.add(new)
            news.append((k, new, i * each))
            self.sfx(PING[0], at=i * each, gain=PING[1])

        # one update on the box itself, never a FadeOut of its parts (a remover pulls a
        # part out of its group)
        def step(_, a):
            for k, new, t0 in news:
                f = smooth(np.clip((a * run_time - t0) / (FILL_SHARE * each), 0, 1))
                new.set_opacity(f)
                box.dashes[k].set_stroke(opacity=1 - f)
        # linear: `a` is the clock the pings are placed on (the default smooth eased it, so
        # the letters drifted off their pings)
        self.play(UpdateFromAlphaFunc(box, step, rate_func=linear), *also, run_time=run_time)

    def _show(self, letters, run_time=None):
        """Every tile of `letters` on the board, in board order, lit then shown."""
        reveal = self.view.board.reveal_letters(letters, run_time, step=REVEAL_STEP,
                                                delay=REVEAL_DELAY)
        for t in reveal.light_times:
            self.sfx(GLOCK[0], at=t, gain=GLOCK[1])
        for t in reveal.show_times:
            self.sfx(LETTER_THUD[0], at=t, gain=LETTER_THUD[1])
        self.play(reveal, run_time=reveal.run_time)

    # a : 14's table off the top; the empty board (FAMOUS DUO) up from the bottom (12a's)
    def _setup_board_in(self):
        board = Board()
        board.show_puzzle(PHRASE)                # before scaling: its letters scale too
        board.scale(BOARD_SCALE, scale_stroke=True)
        pill = CategoryPill(CATEGORY)
        # equal gaps (the user): the frame's top to the board, the pill to the boxes, the
        # boxes to the frame's bottom
        h = config.frame_y_radius
        gap = (2 * h - board.frame.height - PILL_GAP - pill.height - BOX_H) / 3
        board.move_to([0, h - gap - board.frame.height / 2, 0])
        pill.next_to(board.frame, DOWN, buff=PILL_GAP)
        self.box_y = -h + gap + BOX_H / 2
        self.view = VGroup(board, pill)
        self.view.board, self.view.pill = board, pill
        fits(self.view, "a's board")
        self.view.shift(DOWN * OFF)

    @subscene
    def board_in(self):
        self._setup_board_in()
        self.whoosh_sfx(1.5)
        self.play(self.tbl.animate.shift(UP * OFF), self.view.animate.shift(UP * OFF),
                  run_time=1.5)
        self.remove(self.tbl)
        self.tbl = None

    # b : the five-and-one box up from the bottom, bottom right; B C D F G, A into it
    def _setup_old_box(self):
        self.box = LetterBox(len(OLD_PICK[0]), len(OLD_PICK[1]))
        self.box.move_to([BOX_EDGE - self.box.width / 2, self.box_y, 0])
        self.box_home = self.box.get_center()
        fits(self.box, "b's box")
        self.box.shift(DOWN * (self.box.get_top()[1] + config.frame_y_radius))

    @subscene
    def old_box(self):
        self._setup_old_box()
        self.quick_whoosh_sfx(0.8)
        self.play(self.box.animate.move_to(self.box_home), run_time=0.8)
        self.wait(0.4)
        self._fill(self.box, "".join(OLD_PICK), run_time=2.4)

    # c : every tile of those letters, left to right
    @subscene
    def old_show(self):
        self._show("".join(OLD_PICK))

    # d : the box's letters back to dashes one at a time, last in first, each taking its
    #     tiles' letters off the board with it, a thud each (the user)
    def _undo(self, box, run_time, each):
        """`box`'s letters, last first, each fading back to its dash over `each` seconds with
        every one of its letters on the board, the starts spread across `run_time`, the letter
        thud at each start. A linear clock, so each fade lands on its thud."""
        b = self.view.board
        filled = [(k, l) for k, l in enumerate(box.letters) if l is not None][::-1]
        starts = [i * (run_time - each) / max(1, len(filled) - 1) for i in range(len(filled))]
        glyphs = []
        for k, l in filled:
            spots = [(r, c) for r, c, ch in b.puzzle if ch == l.char and (r, c) in b._shown]
            glyphs.append([b.letters[rc] for rc in spots])
            b._shown.difference_update(spots)

        def step(_, a):
            t = a * run_time
            for (k, l), gs, t0 in zip(filled, glyphs, starts):
                f = smooth(np.clip((t - t0) / each, 0, 1))
                l.set_opacity(1 - f)
                box.dashes[k].set_stroke(opacity=f)
                for g in gs:
                    g.set_opacity(1 - f)
        for t0 in starts:
            self.sfx(LETTER_THUD[0], at=t0, gain=LETTER_THUD[1])
        self.play(UpdateFromAlphaFunc(box, step, rate_func=linear),
                  UpdateFromAlphaFunc(b, lambda *_: None), run_time=run_time)
        for _, l in filled:
            box.remove(l)
        box.letters = [None] * len(box.letters)

    @subscene
    def undo(self):
        self._undo(self.box, run_time=2.0, each=0.25)

    # e-j : R S T L N and E into the box, a letter a beat (the user), each 0.4 s (the
    #       old e's 2.4 s over six)
    # e : R
    @subscene
    def given_r(self):
        self._fill(self.box, "R", run_time=0.2)

    # f : S
    @subscene
    def given_s(self):
        self._fill(self.box, "S", run_time=0.2)

    # g : T
    @subscene
    def given_t(self):
        self._fill(self.box, "T", run_time=0.2)

    # h : L
    @subscene
    def given_l(self):
        self._fill(self.box, "L", run_time=0.2)

    # i : N
    @subscene
    def given_n(self):
        self._fill(self.box, "N", run_time=0.2)

    # j : E
    @subscene
    def given_e(self):
        assert "".join(GIVEN) == "RSTLNE"
        self._fill(self.box, "E", run_time=0.4)

    # k : RSTLNE on the board
    @subscene
    def rstlne_show(self):
        self._show("".join(GIVEN))

    # l : the RSTLNE box to the bottom left
    @subscene
    def given_left(self):
        self.given_box = self.box
        self.move_sfx(1.0)
        self.play(self.given_box.animate.move_to(
            [-BOX_EDGE + self.given_box.width / 2, self.box_y, 0]), run_time=1.0)

    # m : the three-and-one box up, bottom right
    def _setup_new_box(self):
        self.box = LetterBox(*NEW_SLOTS)
        self.box.move_to([BOX_EDGE - self.box.width / 2, self.box_y, 0])
        self.box_home = self.box.get_center()
        fits(self.box, "m's box")
        self.box.shift(DOWN * (self.box.get_top()[1] + config.frame_y_radius))

    @subscene
    def new_box(self):
        self._setup_new_box()
        self.quick_whoosh_sfx(0.8)
        self.play(self.box.animate.move_to(self.box_home), run_time=0.8)

    # n : the board and boxes off the top; Letter Frequency up from the bottom
    def _setup_freq_title(self):
        self.f_title = crisp_text("Letter Frequency", font_size=TITLE_SIZE, color=WHITE,
                                  weight=BOLD).move_to([0, TITLE_Y, 0])
        fits(self.f_title, "n's title")
        self.f_title.shift(DOWN * OFF)
        self.board_frame = VGroup(self.view, self.given_box, self.box)

    @subscene
    def freq_title(self):
        self._setup_freq_title()
        self.whoosh_sfx(1.5)
        self.play(self.board_frame.animate.shift(UP * OFF),
                  self.f_title.animate.shift(UP * OFF), run_time=1.5)
        self.remove(self.board_frame, *self.board_frame.submobjects)   # kept for l

    # o-q : the pies, one a beat, each with its title (03's fan_all)
    def _pie(self, k):
        key, title = PIES[k]
        pie = DATA["pies"][key]
        values = [pie[l] for l in PIE_NAMES[:-1]] + [pie["other"]]
        # tiles.legend_pie's build (measure, then build in place: a PieChart redraws round
        # its own centre), with Other's slice kept and its key row left out (the user), the
        # six rows moved down half a step to centre on the pie again
        kw = dict(colors=PIE_COLORS + [OTHER_COLOR], labels=PIE_NAMES, radius=PIE_R,
                  label_mode="legend", legend_side="right", legend_gap=PIE_GAP,
                  label_factory=LegendLabel(PIE_TILE, PIE_LABEL))
        probe = _no_other_key(get_pie_chart(values, center=[0, PIE_Y, 0], **kw))
        dx = PIE_X[k] - probe.get_center()[0]
        chart = fits(_no_other_key(get_pie_chart(values, center=[dx, PIE_Y, 0], **kw)),
                     f"the {key} pie")
        chart.hide_all()
        # on a baseline (style.py), so the three titles line up whatever their descenders
        head = crisp_text(title, font_size=PIE_TITLE_SIZE, color=WHITE, weight=BOLD,
                          baseline_at=(PIE_X[k], chart.get_top()[1] + PIE_TITLE_GAP))
        assert head.get_top()[1] < self.f_title.get_bottom()[1] - 0.2, f"{title} meets the title"
        return chart, head

    def _setup_pies(self):
        self.pies = [self._pie(k) for k in range(len(PIES))]
        for (a, _), (b, _) in zip(self.pies, self.pies[1:]):
            assert a.get_right()[0] < b.get_left()[0] - 0.1, "two pies meet"

    @subscene
    def pie_english(self):
        self._setup_pies()
        pie, head = self.pies[0]
        pie.fan_all(self, 1.2, extra=[FadeIn(head)])

    @subscene
    def pie_regular(self):
        pie, head = self.pies[1]
        pie.fan_all(self, 1.2, extra=[FadeIn(head)])

    @subscene
    def pie_bonus(self):
        pie, head = self.pies[2]
        pie.fan_all(self, 1.2, extra=[FadeIn(head)])

    # r : the pies off the bottom; the board and both boxes back down from the top (07t's)
    @subscene
    def back_to_board(self):
        leaving = VGroup(self.f_title, *[m for p in self.pies for m in p])
        self.add(self.board_frame)
        self.whoosh_sfx(1.5)
        self.play(leaving.animate.shift(DOWN * OFF), self.board_frame.animate.shift(DOWN * OFF),
                  run_time=1.5)
        self.remove(leaving, *leaving.submobjects)
        self.remove(self.board_frame)
        self.add(*self.board_frame.submobjects)
        self.pies = self.f_title = None

    # s-v : C, D, M, A into the box, a letter a beat, 0.2 s each (the user)
    # s : C
    @subscene
    def cdma_c(self):
        assert CDMA == ["C", "D", "M", "A"]
        self._fill(self.box, "C", run_time=0.2)

    # t : D
    @subscene
    def cdma_d(self):
        self._fill(self.box, "D", run_time=0.2)

    # u : M
    @subscene
    def cdma_m(self):
        self._fill(self.box, "M", run_time=0.2)

    # v : A
    @subscene
    def cdma_a(self):
        self._fill(self.box, "A", run_time=0.2)

    # w : their tiles on the board, in board order (the user)
    @subscene
    def cdma_show(self):
        self._show("".join(CDMA))

    # x : the board off the top; the title, its subtitle and the top two charts up from
    #     the bottom; the lines drawn; C, D, M and A emphasised
    def _chart(self, k):
        """Chart k (CHARTS order): its plot box at its slot, every letter a line in its own
        colour. Returns a VGroup of its frame (axes, ticks, title), with `.lines`,
        `.tiles` (an end tile per letter, not added), `.plot`, `.shown` (letters whose tile
        is up) and `.dimmed` (the chart as a whole dimmed)."""
        key, title = CHARTS[k]
        letters = list(LINES[key])
        series = [{"label": l, "values": LINES[key][l], "color": self.letter_color[l]}
                  for l in letters]
        center = [CHART_X[k % 2], CHART_Y[k // 2], 0]
        plot = get_line_graph(series, LINES["ends"], center=center, width=CHART_W,
                              height=CHART_H, x_tick_values=YEAR_TICKS, line_stroke=BASE_SW,
                              ink_color=WHITE)
        plot.remove(plot.lines, plot.dots)
        # 14l's axis text: each y tick's label with its % (read off its height), the years at
        # the video's chart text size
        geom = plot.plot_geom
        for tick, lab in plot.y_ticks:
            v = (tick.get_y() - geom["shift"][1]) / CHART_H * geom["y_max"]
            lab.become(crisp_text(f"{round(v, 1):g}%", font_size=CHART_TEXT_SIZE, color=WHITE)
                       .next_to(tick, LEFT, buff=0.1))
        for (tick, lab), v in zip(plot.x_ticks, YEAR_TICKS):
            lab.become(crisp_text(str(v), font_size=CHART_TEXT_SIZE, color=WHITE)
                       .next_to(tick, DOWN, buff=0.12))
        head = crisp_text(title, font_size=CHART_TITLE_SIZE, color=WHITE, weight=BOLD)
        head.next_to(plot.y_axis.get_top(), UP, buff=CHART_TITLE_GAP).set_x(center[0])
        frame = VGroup(plot, head)
        frame.plot, frame.head, frame.key = plot, head, key
        frame.lines = {l: plot.lines[i] for i, l in enumerate(letters)}
        frame.tiles = {l: tiles(l, END_TILE) for l in letters}
        frame.shown, frame.dimmed = set(), False
        frame.drawn, frame.full = {}, {}   # how far each line is drawn; its whole line
        return frame

    def _tile_spot(self, chart, letter):
        """Where `letter`'s tile sits beside its line's last point (before spreading)."""
        geom = chart.plot.plot_geom
        end = line_point(geom, geom["xmax"], LINES[chart.key][letter][-1])
        return end + RIGHT * (END_GAP + chart.tiles[letter].width / 2)

    def _line_style(self, chart, letter, focus):
        """(stroke width, opacity) of `letter`'s line on `chart` with `focus` lit."""
        top = DIM_OP if chart.dimmed else 1.0
        on = focus is None or letter in focus
        return (FOCUS_SW if focus is not None and on else BASE_SW,
                min(top, 1.0 if on else DIM_OP))

    def _tiles(self, chart, focus):
        """The animations taking `chart`'s end tiles to `focus`'s: each lit letter's tile
        beside its line's end (spread apart), the others' out."""
        top = DIM_OP if chart.dimmed else 1.0
        anims = []
        up = [l for l in (focus or []) if l in chart.lines]
        spots = {l: self._tile_spot(chart, l) for l in up}
        ys = spread_label_ys([(spots[l][1], chart.tiles[l].height) for l in up])
        for l, y in zip(up, ys):
            tile, spot = chart.tiles[l], spots[l].copy()
            spot[1] = y
            if l in chart.shown:
                anims.append(tile.animate.move_to(spot).set_opacity(top))
            else:
                tile.move_to(spot).set_opacity(0)
                self.add(tile)
                anims.append(tile.animate.set_opacity(top))
        for l in list(chart.shown):
            if l not in up:
                anims.append(FadeOut(chart.tiles[l]))
        chart.shown = set(up)
        fits(VGroup(chart, *[chart.tiles[l] for l in up]), "a chart and its tiles")
        return anims

    def _look(self, chart, focus):
        """The animations taking `chart` to: the `focus` letters thick and full with their
        end tiles, every other line thin at DIM_OP (focus None: every line plain, no
        tiles); with `chart.dimmed`, everything on it at DIM_OP."""
        anims = [chart.animate.set_opacity(DIM_OP if chart.dimmed else 1.0)]
        for l, line in chart.lines.items():
            w, o = self._line_style(chart, l, focus)
            anims.append(line.animate.set_stroke(width=w, opacity=o))
        return anims + self._tiles(chart, focus)

    def _draw(self, charts, focus, upto, run_time, *, tiles=False):
        """Every line of `charts` drawn left to right together (yahtzee 08's draw), from
        where it stands to the window ending `upto`, already in `focus`'s look (the user:
        the other letters faded from the start); with `tiles`, the lit letters' end tiles
        fading in with it. No sound (the user, x-z)."""
        ends = LINES["ends"]
        stop = (upto - ends[0]) / (ends[-1] - ends[0])   # the share of a line's segments
        anims = []
        for c in charts:
            for l, line in c.lines.items():
                if l not in c.drawn:                     # first draw: styled, from nothing
                    c.full[l] = line.copy()
                    w, o = self._line_style(c, l, focus)
                    line.set_stroke(width=w, opacity=o)
                    line.pointwise_become_partial(c.full[l], 0, 0)
                    self.add(line)
                    c.drawn[l] = 0.0
                start, full = c.drawn[l], c.full[l]
                anims.append(UpdateFromAlphaFunc(
                    line, lambda m, a, f=full, s0=start: m.pointwise_become_partial(
                        f, 0, s0 + (stop - s0) * a)))
                c.drawn[l] = stop
            if tiles:
                anims += self._tiles(c, focus)
        self.play(*anims, run_time=run_time)

    def _setup_charts(self):
        cons = list(LINES["guess_cons"])
        vowels = list(LINES["guess_vowels"])
        rest = [l for l in cons + vowels if l not in FIXED_COLORS]
        self.letter_color = {l: LINE_PALETTE[i % len(LINE_PALETTE)] for i, l in enumerate(rest)}
        self.letter_color.update(FIXED_COLORS)
        for group in (CDMA[:3], GHPO[:3], [CDMA[3], GHPO[3]], VOWEL_LINES, TOP_GUESSED):
            assert len({str(self.letter_color[l]) for l in group}) == len(group), group
        self.charts = [self._chart(k) for k in range(len(CHARTS))]
        self.l_title = crisp_text("Bonus Round Letter Frequencies", font_size=TITLE_SIZE,
                                  color=WHITE, weight=BOLD).move_to([0, TITLE_Y, 0])
        self.l_sub = crisp_text(SUBTITLE, font_size=SUBTITLE_SIZE, color=WHITE)
        self.l_sub.next_to(self.l_title, DOWN, buff=SUBTITLE_GAP)
        for c in self.charts[:2]:
            assert c.head.get_top()[1] < self.l_sub.get_bottom()[1] - 0.1, "a chart meets the subtitle"
        for a, b in zip(self.charts[:2], self.charts[2:]):
            assert a.plot.x_ticks.get_bottom()[1] > b.head.get_top()[1] + 0.1, "the rows meet"
        fits(VGroup(self.l_title, self.l_sub, *self.charts), "the charts")
        self.coming = VGroup(self.l_title, self.l_sub, *self.charts[:2]).shift(DOWN * OFF)

    @subscene
    def letter_charts(self):
        self._setup_charts()
        leaving = Group(*self.mobjects)
        self.whoosh_sfx(1.5)
        self.play(leaving.animate.shift(UP * OFF), self.coming.animate.shift(UP * OFF),
                  run_time=1.5)
        self.remove(leaving, *leaving.submobjects)
        self.remove(self.coming)
        self.add(self.l_title, self.l_sub, *self.charts[:2])
        self.view = self.box = self.given_box = self.board_frame = self.coming = None
        self._draw(self.charts[:2], CDMA, LINES["ends"][-1], 1.5, tiles=True)

    # y : the top charts dim as the bottom two come up; their lines drawn to 2003
    @subscene
    def appear_to_2003(self):
        top, bottom = self.charts[:2], self.charts[2:]
        for c in top:
            c.dimmed = True
        self.play(*self._look(top[0], CDMA), *self._look(top[1], CDMA),
                  *[FadeIn(c, shift=UP * 0.3) for c in bottom], run_time=0.8)
        self._draw(bottom, CDMA, PAUSE_YEAR, 0.8)

    # z : the rest of the way, the end tiles with them
    @subscene
    def appear_rest(self):
        self._draw(self.charts[2:], CDMA, LINES["ends"][-1], 1.2, tiles=True)

    # za : everything back to plain
    @subscene
    def deemph(self):
        for c in self.charts:
            c.dimmed = False
        self.play(*[a for c in self.charts for a in self._look(c, None)], run_time=0.5)

    # zb : G, H, P and O emphasised on all four
    @subscene
    def emph_ghpo(self):
        self.play(*[a for c in self.charts for a in self._look(c, GHPO)], run_time=0.5)

    # zc : a line through 2015 on the appearance charts (07d's line, its sound)
    def _setup_marks(self):
        self.marks = []
        for c in self.charts[2:]:
            g = c.plot.plot_geom
            self.marks.append(Line(line_point(g, MARK_YEAR, g["y_min"]),
                                   line_point(g, MARK_YEAR, g["y_max"]), color=WHITE,
                                   stroke_width=MARK_STROKE).set_z_index(2))

    @subscene
    def mark_2015(self):
        self._setup_marks()
        self.sfx(LINE50_DRAW[0], gain=LINE50_DRAW[1])
        self.play(*[Create(m) for m in self.marks], run_time=0.24)   # LINE50_DRAW's length

    # zd : every vowel and the six most-guessed consonants emphasised on all four (the user)
    @subscene
    def emph_top(self):
        focus = END_FOCUS
        # zc's 2015 lines fade out with it (the user)
        self.play(*[a for c in self.charts for a in self._look(c, focus)],
                  *[FadeOut(m) for m in self.marks], run_time=0.5)
        self.marks = None
