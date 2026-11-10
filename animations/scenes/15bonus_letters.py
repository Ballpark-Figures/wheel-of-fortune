"""Scene 15: the bonus round's letters. The old rule (pick five consonants and a vowel), the
RSTLNE everyone settled on, the rule since 1988 (RSTLNE given, pick three and a vowel); how
much of a puzzle RSTLNE covers; CDMA; and the bonus round's letter frequencies over time.

  a board_in       — 14's table off the top as the empty LIKE AND SUBSCRIBE board (FAMOUS DUO)
                     comes up from the bottom
  b old_box        — a box up from the bottom, bottom right: five consonant dashes and a vowel
                     dash; B C D F G and A replace them one at a time, a ping each
  c old_show       — every tile of those letters, in board order, lit then shown
  d undo           — the letters off the board (09's undo, a thud each); the box back to dashes
  e rstlne_box     — R S T L N and E into the box, a ping each
  f rstlne_show    — RSTLNE on the board, in board order
  g new_box        — the RSTLNE box to the bottom left; a three-and-one box up, bottom right
  h freq_title     — the board off the top as Letter Frequency comes up from the bottom

The puzzle is the script's, LIKE AND SUBSCRIBE (FAMOUS DUO, 14's chosen category).

Follows scene 14 (animated), so it should open on 14's last frame, rebuilt from 14's own
code (as 10 opens on 09) and sent off the top in a. NOT WIRED YET: 14's end was being
reworked in another thread when this was built, so a starts blank (the user's first call).

NUMBERS: none in a-h.

REUSE MAP
  14's end (setup)  — to come: 14's own builders, once 14 is settled
  board + pill (a)  — board `Board.show_puzzle` at scoreboard BOARD_SCALE, `CategoryPill`
                      (scoreboard.py:145); the swap 12a's (12express.py:320-330): what is
                      there off the top as the new comes up from the bottom, whoosh_sfx
  letter boxes (b-g) — assets/letter_box.py `LetterBox` (NEW, the user's): a rounded box, navy, white border; dashes and letters
                      LIGHT_BLUE for a consonant, LIGHT_RED for a vowel (07's VOWEL_BAR,
                      07vowel_cost.py:271; the user: the light palette on navy); letters
                      crisp_text bold; up from the bottom with quick_whoosh_sfx (14b's,
                      14bonus_categories.py:182-183); moved with move_sfx (14k's, :317)
  box fill (b, e)   — each dash fading to its letter, PING (as config `play_bubble`)
  reveal (c, f)     — board `reveal_letters` (added for 15c), 05's timing (step 0.4, delay
                      0.6, 05tier_list.py:165) with a glock per tile lit and the thud per
                      letter shown (09prize_wedge.py:231-235)
  undo (d)          — 09's `_undo` (09prize_wedge.py:246-270), as 12e calls it
                      (12express.py:411-414), the box's letters back to dashes alongside
  title (h)         — crisp_text 44 bold white at y 3.5 (03j's, 14's TITLE_SIZE, TITLE_Y)

SETTLED (the user, 2026-11-10): blank start until 14 existed (it does now); 09's undo with
its thud (no undo sound exists); the box filled one letter at a time, a ping each; a navy
box with a white border, the light palette; the full board raised with the boxes below; the
reveal in board order; 15n dropped from the script.

FLAGGED (guesses the script and the user did not settle):
  - letter_box.py's sizes, BOX_EDGE, BOX_Y; the box's letters' size; the board's height (BOARD_TOP)

Render:  render 15a --very-fast
"""
import importlib.util
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from assets.board import Board
from assets.scoreboard import CategoryPill, BOARD_SCALE
from assets.tiles import fits
from assets.letter_box import LetterBox


def _module(name, file):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).resolve().parent / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


P09 = _module("prize_wedge_09", "09prize_wedge.py")       # its undo

OFF = 9.5                                # 05's: a shift that takes a thing off the frame
TITLE_Y, TITLE_SIZE = 3.5, 44            # 03j's title

# a: the board (the script's puzzle and category)
PHRASE, CATEGORY = "LIKE AND SUBSCRIBE", "FAMOUS DUO"
BOARD_TOP = 4.2                          # the board's frame's top, leaving room below
PILL_GAP = 0.2                           # the board's bottom to the pill's top

# b-g: the letter boxes
BOX_EDGE = 7.2                           # a box's outer edge, from the frame's centre
BOX_Y = -3.35
OLD_PICK = ("BCDFG", "A")                # the script's
GIVEN = ("RSTLN", "E")                   # the script's
NEW_SLOTS = (3, 1)                       # g: three consonants and a vowel

FILL_SHARE = 0.6                         # of each letter's turn, spent fading in
REVEAL_STEP, REVEAL_DELAY = 0.4, 0.6     # 05's
GLOCK = ("glock", -10)                   # 09's


class BonusLetters(WheelOfFortuneScene):
    """BEAT MAP
    board_in     — a: 14's table off the top; the empty board up from the bottom
    old_box      — b: the five-and-one box up; B C D F G, A into it
    old_show     — c: those letters on the board, in board order
    undo         — d: off the board; the box back to dashes
    rstlne_box   — e: R S T L N, E into the box
    rstlne_show  — f: RSTLNE on the board
    new_box      — g: the box to the bottom left; the three-and-one box up, bottom right
    freq_title   — h: the board off the top; Letter Frequency up from the bottom
    """

    def setup_scene(self):
        # 14's last frame goes here, rebuilt from 14's own code, once 14 is settled (its
        # end was being reworked in another thread, 2026-11-10): until then a starts blank
        self.tbl = VGroup()

    # ── the beats' steps ──────────────────────────────────────────────────────────────
    def _fill(self, box, letters, run_time):
        """`letters` into `box`'s empty slots, in order, one at a time across `run_time`,
        each dash fading to its letter with the ping as it starts."""
        slots = [k for k, l in enumerate(box.letters) if l is None][:len(letters)]
        each = run_time / len(slots)
        news = []
        for i, (k, ch) in enumerate(zip(slots, letters)):
            new = box.letter(k, ch).set_opacity(0)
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
        self.play(UpdateFromAlphaFunc(box, step), run_time=run_time)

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
        board.move_to([0, BOARD_TOP - board.frame.height / 2, 0])
        pill = CategoryPill(CATEGORY)
        pill.next_to(board.frame, DOWN, buff=PILL_GAP)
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
        self.box.move_to([BOX_EDGE - self.box.width / 2, BOX_Y, 0])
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

    # d : 09's undo, a thud each; the box's letters back to dashes alongside
    def _box_back(self, box):
        """The animation of `box`'s letters fading back to their dashes, all together."""
        filled = [(k, l) for k, l in enumerate(box.letters) if l is not None]

        def step(_, a):
            for k, l in filled:
                l.set_opacity(1 - smooth(a))
                box.dashes[k].set_stroke(opacity=smooth(a))
        return UpdateFromAlphaFunc(box, step)

    @subscene
    def undo(self):
        P09.PrizeWedge._undo(self, "", 1.6, 0.15, self._box_back(self.box))
        for l in self.box.letters:
            if l is not None:
                self.box.remove(l)
        self.box.letters = [None] * len(self.box.letters)

    # e : R S T L N, E into the box
    @subscene
    def rstlne_box(self):
        self._fill(self.box, "".join(GIVEN), run_time=2.4)

    # f : RSTLNE on the board
    @subscene
    def rstlne_show(self):
        self._show("".join(GIVEN))

    # g : the RSTLNE box to the bottom left; the three-and-one box up, bottom right
    def _setup_new_box(self):
        self.given_box = self.box
        self.box = LetterBox(*NEW_SLOTS)
        self.box.move_to([BOX_EDGE - self.box.width / 2, BOX_Y, 0])
        self.box_home = self.box.get_center()
        fits(self.box, "g's box")
        self.box.shift(DOWN * (self.box.get_top()[1] + config.frame_y_radius))

    @subscene
    def new_box(self):
        self._setup_new_box()
        self.move_sfx(1.0)
        self.play(self.given_box.animate.move_to(
            [-BOX_EDGE + self.given_box.width / 2, BOX_Y, 0]), run_time=1.0)
        self.quick_whoosh_sfx(0.8)
        self.play(self.box.animate.move_to(self.box_home), run_time=0.8)

    # h : the board and boxes off the top; Letter Frequency up from the bottom
    def _setup_freq_title(self):
        self.f_title = crisp_text("Letter Frequency", font_size=TITLE_SIZE, color=WHITE,
                                  weight=BOLD).move_to([0, TITLE_Y, 0])
        fits(self.f_title, "h's title")
        self.f_title.shift(DOWN * OFF)
        self.board_frame = VGroup(self.view, self.given_box, self.box)

    @subscene
    def freq_title(self):
        self._setup_freq_title()
        self.whoosh_sfx(1.5)
        self.play(self.board_frame.animate.shift(UP * OFF),
                  self.f_title.animate.shift(UP * OFF), run_time=1.5)
        self.remove(self.board_frame, *self.board_frame.submobjects)   # kept for l
