"""Scene 05: the greedy strategy, played on a puzzle, and the tier list it gives. On the
left a blank BEATING THE ODDS (PHRASE); on the right the top letters by the puzzle's
chance of having them. The top one is called, the bars resize and re-rank, and so on to a
full board. Then the Hangman and Wordle videos side by side, and the Wheel of Fortune
tier list (consonant first), its tiers and letters spotlit in turn.

Follows scene 04 directly. THD follows, so it ends with the tier list up and nothing
dimmed.

BEAT MAP
  a bars       — the blank board and its category pill on the left from the first frame
                 (the script's "start with"); on the right, the top 10 consonants' rows
                 come in, then their bars grow
  b first_call — every row but the top one dims; its letter (T) is revealed on the board
  c calls      — the called row poofs away as the rest return to full; the bars resize to
                 the new chances; the rows re-rank (vowels now included), a row leaving
                 the top 10 going down off the bottom and one joining it coming up; then
                 the next call, the same way, until every letter is up
  d videos     — everything off the top as a split screen of two watch pages comes up
                 from the bottom, each on its clip's first frame; then the Hangman video
                 from 23:46 and the Wordle video from 35:37 play side by side
  e tier_list  — the videos off the top; the Wheel of Fortune tier list up from the bottom
  f mid_top    — every tier but MID▲ dims
  g rstn       — the tiers return to full; every letter but R, S, T, N dims
  h vowels     — the spotlight moves to the vowels
  i undim      — every letter back to full

NUMBERS: every one from assets/tier_list_cache.json, written by assets/tier_list_data.py
from math/next_letter.py over letter_tiers.ipynb's puzzles. a-c: each step's chances
(`PatternRates.chances`, the numbers `best_letter` ranks by), the first call from the
consonants and every later one from all 26, to a full board (the user's call,
2026-11-06). A chart shows the top BARS letters with a chance above 0, fewer when fewer
have one (the user). e-i: the consonant-first tier order (`greedy_tier_order`), cut where
the user said (2026-11-06): TOP E / HIGH▲ ATNI / HIGH▼ RO / MID▲ SHLCGD / MID▼ MUBPF /
LOW▲ YWK / LOW■ V / LOW▼ JXZQ.

ON-SCREEN TEXT: the puzzle's tiles, the category, the bars' letters, the two watch pages
and the tier list. No %s on the bars and no title on the tier list (column 2 asks for
neither).

REUSE MAP
  board                   — assets/board.py `Board.show_puzzle`, half size on the left
                            (03f's HALF and LEFT_BOARD, 03first_guess.py:156)
  category                — assets/scoreboard.py `CategoryPill`, scaled with the board,
                            under it
  rows                    — 03g's: the letter on a tile (assets/tiles.py `tiles`, 03's
                            LETTER_TILE) at LETTER_X, its bar from BAR_X0, BAR_FULL a
                            100% bar, ROW_TOP / ROW_PITCH (03first_guess.py:160-165); the
                            bar a bar_graph `get_stacked_bar` of one part, LIGHT_BLUE (03d's)
  rows in (a)             — WheelOfFortuneScene.play_items (tut per row), as 03g:646
  bars grow (a)           — 03g's: each bar collapsed to its left edge and Restored, with
                            sounds.py BAR_UP (03first_guess.py:632)
  emphasis (b, c)         — dim the rest (the house move): every other row to DIM_OPACITY
  reveal (b, c)           — Board.reveal with 02's glock as each tile lights and thud as it
                            shows (02rules.py:285)
  called row out (c)      — a quick fade with the poof (03first_guess.py:674, `_poof`)
  re-rank (c)             — rows `set_y` to their slots, leavers DOWN * OFF, joiners up from
                            DOWN * OFF, as 03i's (03first_guess.py:678), with sounds.py MOVE
  sends off the top (d, e)— 03f/j's: shift UP * OFF, the new thing up from DOWN * OFF, under
                            WHOOSH (03first_guess.py:589)
  split screen (d)        — bpkfigures.youtube_card `youtube_split` (added for this scene:
                            two `youtube_watch` pages side by side), `show_clip_frame` and
                            `play_clip` on each half, as wordle 09c (09tier_list.py:239)
  watch pages' data       — assets/youtube_data (analytics DB, committed youtube_cache.json)
                            and assets/youtube_media (thumbnails, avatar), copied from
                            wordle's
  footage                 — footage/hangman.mp4 and footage/wordle.mp4, the YouTube
                            uploads (gitignored; hangman.mp4 copied from wordle/footage,
                            wordle.mp4 pulled with yt-dlp)
  tier list (e)           — bpkfigures.tier_list `filled_list` with the cache's names (LOW
                            in three, as wordle's list with doubles), panels PANEL_ON_NAVY
                            (wordle 09e's, promoted to tier_list for this scene)
  tier emphasis (f)       — tier_list `emphasize` / `reset`
  letter emphasis (g-i)   — tier_list `emphasize_letters` / `reset_letters` (wordle 09f-h)

FLAGGED: the reveal's step and delay (REVEAL_STEP / REVEAL_DELAY below) are quicker than
the board's default, which takes ~3.5 s for a three-tile letter and would make c run
about a minute; the clips' run_time (CLIP_TIME) has to cover the VO itself, since a
playing clip cannot be stretched in the edit as a still can.

Render:  render 05a --fast
"""
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from bpkfigures.bar_graph import get_stacked_bar
from bpkfigures.youtube_card import youtube_split, show_clip_frame, play_clip
from bpkfigures import tier_list as tl
from assets.board import Board
from assets.scoreboard import CategoryPill
from assets.tiles import tiles, fits
from assets.youtube_data import get as yt_get

from assets.tier_list_data import load

DATA = load()
GREEDY = DATA["greedy"]
STEPS = GREEDY["steps"]
TIERS = DATA["tiers"]

FOOTAGE = Path(__file__).resolve().parents[2] / "footage"
HANGMAN_FILE, HANGMAN_START = str(FOOTAGE / "hangman.mp4"), "23:46"    # the script's
WORDLE_FILE, WORDLE_START = str(FOOTAGE / "wordle.mp4"), "35:37"

OFF = 9.5                              # a shift that takes a thing off the top/bottom

# ── a-c: the board and the bars (03f/g's layout) ──────────────────────────────
HALF = 0.5                             # a half-size board
LEFT_BOARD = np.array([-4.0, 0.3, 0])  # 03f's, a little up to leave room for the pill
PILL_BUFF = 0.3                        # the pill under the board, at full size
BARS = 10                              # the top letters shown (the user's)
LETTER_X = 0.9                         # the letter column
BAR_X0, BAR_FULL = 1.4, 5.4            # a bar's left edge, and a 100% bar's length
ROW_TOP, ROW_PITCH = 3.4, 0.75
BAR_H = 0.42
LETTER_TILE = 0.55
BAR_COLOR = LIGHT_BLUE                 # 03d's bars
DIM = 0.2                              # an un-emphasised row
REVEAL_STEP, REVEAL_DELAY = 0.4, 0.6   # see FLAGGED

# ── d: the videos ─────────────────────────────────────────────────────────────
CLIP_TIME = 20.0                       # see FLAGGED

# ── e-i: the tier list ────────────────────────────────────────────────────────
LIST_SCALE = 1.0
MID_UP = 3                             # MID▲'s row
RSTN = "RSTN"
VOWEL_LETTERS = "AEIOU"


def _top(step):
    """The letters a chart shows after `step` calls: the top BARS by chance, those above
    0 only, a tie to the earlier letter (as best_letter). [(letter, chance)]."""
    ch = STEPS[step]["chances"]
    ranked = sorted(((l, p) for l, p in ch.items() if p > 0), key=lambda lp: (-lp[1], lp[0]))
    return ranked[:BARS]


def _slot_y(slot):
    return ROW_TOP - slot * ROW_PITCH


class TierList(WheelOfFortuneScene):
    """BEAT MAP
    bars       — the blank board on from the first frame; the top 10 consonants' bars
    first_call — every row but the top one dims; T is revealed
    calls      — resize, re-rank, call; again and again to a full board
    videos     — all off the top; the split screen up; the two clips play
    tier_list  — the videos off the top; the tier list up from the bottom
    mid_top    — every tier but MID▲ dims
    rstn       — every letter but RSTN dims
    vowels     — the spotlight to the vowels
    undim      — every letter back to full
    """

    def setup_scene(self):
        self.board = Board()
        self.board.show_puzzle(GREEDY["puzzle"])
        self.board.scale(HALF, scale_stroke=True)
        pill = CategoryPill(GREEDY["category"]).scale(HALF, scale_stroke=True)
        pill.next_to(self.board, DOWN, buff=PILL_BUFF * HALF)
        self.left = VGroup(self.board, pill).move_to(LEFT_BOARD)
        fits(self.left, "the board")
        self.add(self.left)
        self.rows = {}                 # letter -> its row, for the rows on screen
        self.split = None
        self.tiers = None

    # ── the rows ──────────────────────────────────────────────────────────────
    def _row(self, letter, chance, slot):
        """A letter on its tile and its bar, `chance` of BAR_FULL long, in row `slot`."""
        y = _slot_y(slot)
        lab = tiles(letter, LETTER_TILE).move_to([LETTER_X, y, 0])
        bar = get_stacked_bar([chance], [BAR_COLOR], length=BAR_FULL, height=BAR_H)
        bar.shift([BAR_X0, y, 0])
        row = fits(VGroup(lab, bar), f"{letter}'s row")
        row.letter, row.tile, row.bar = letter, lab, bar
        return row

    def _resize(self, run_time):
        """Every row's bar to its chance after this step's calls (0 for a letter that has
        none: a sliver at its left edge)."""
        ch = STEPS[self._step]["chances"]
        self.play(*[row.bar.animate.stretch_to_fit_width(max(ch.get(l, 0) * BAR_FULL, 1e-3),
                                                         about_edge=LEFT)
                    for l, row in self.rows.items()], run_time=run_time)

    def _emphasize_top(self, run_time):
        """Every row but the top one dims."""
        top = _top(self._step)[0][0]
        self.play(*[row.animate.set_opacity(DIM) for l, row in self.rows.items() if l != top],
                  run_time=run_time)

    def _call(self, run_time=None):
        """The step's letter revealed on the board: 02's glock as each tile lights, thud
        as it shows."""
        reveal = self.board.reveal(STEPS[self._step]["pick"], run_time,
                                   step=REVEAL_STEP, delay=REVEAL_DELAY)
        for t in reveal.light_times:
            self.sfx("glock", at=t, gain=-10)
        for t in reveal.show_times:
            self.sfx(LETTER_THUD[0], at=t, gain=LETTER_THUD[1])
        self.play(reveal, run_time=reveal.run_time)

    def _called_out(self, run_time):
        """The called row poofs away as the others return to full; on to the next step."""
        gone = self.rows.pop(STEPS[self._step]["pick"])
        self._step += 1
        self._poof(run_time)
        self.play(FadeOut(gone), *[row.animate.set_opacity(1) for row in self.rows.values()],
                  run_time=run_time)

    def _rerank(self, run_time):
        """The rows to this step's ranking: leavers down off the bottom, joiners up from
        it at their new length."""
        top = _top(self._step)
        keep = {l for l, _ in top}
        moves, leaving = [], []
        for l, row in list(self.rows.items()):
            if l not in keep:
                moves.append(row.animate.shift(DOWN * OFF))
                leaving.append(self.rows.pop(l))
        for slot, (l, p) in enumerate(top):
            if l in self.rows:
                moves.append(self.rows[l].animate.set_y(_slot_y(slot)))
            else:
                row = self._row(l, p, slot).shift(DOWN * OFF)
                self.rows[l] = row
                moves.append(row.animate.shift(UP * OFF))
        self._move_sfx(run_time)
        self.play(*moves, run_time=run_time)
        self.remove(*leaving)

    # a : the board on from the first frame; the top consonants' rows in, bars grow
    def _setup_bars(self):
        self._step = 0
        for slot, (l, p) in enumerate(_top(0)):
            self.rows[l] = self._row(l, p, slot)
        for row in self.rows.values():
            row.bar.save_state()
            row.bar.stretch(1e-3, dim=0, about_edge=LEFT)

    @subscene
    def bars(self):
        self._setup_bars()
        rows = list(self.rows.values())
        self.add(*[row.bar for row in rows])
        self.play_items([row.tile for row in rows], run_time=0.75, lag_ratio=0.22)
        self._bars_up(0)
        self.play(*[Restore(row.bar) for row in rows], run_time=0.85)

    # b : every row but the top one dims; its letter is revealed
    @subscene
    def first_call(self):
        self._emphasize_top(0.5)
        self._call()

    # c : resize, re-rank and call, again and again to a full board (one beat; every
    #     step the same, so a lockstep loop)
    @subscene
    def calls(self):
        out_time, resize_time, move_time, dim_time = 0.4, 0.8, 1.0, 0.4
        while self._step + 1 < len(STEPS):
            self._called_out(out_time)
            self._resize(resize_time)
            self._rerank(move_time)
            self._emphasize_top(dim_time)
            self._call()

    # d : everything off the top; the split screen up; the two clips play
    def _setup_videos(self):
        self.split = youtube_split(yt_get("hangman"), yt_get("wordle"), dark=True)
        show_clip_frame(self.split.left, HANGMAN_FILE, HANGMAN_START)
        show_clip_frame(self.split.right, WORDLE_FILE, WORDLE_START)
        self.split.shift(DOWN * OFF)

    @subscene
    def videos(self):
        self._setup_videos()
        leaving = VGroup(self.left, *self.rows.values())
        self.sfx(WHOOSH_SFX, at=max(0, 1.5 / 2 - WHOOSH_PEAK), gain=WHOOSH_GAIN)
        self.play(leaving.animate.shift(UP * OFF), self.split.animate.shift(UP * OFF),
                  run_time=1.5)
        self.remove(leaving)
        self.left = self.board = None
        self.rows = {}
        self.play(play_clip(self.split.left, HANGMAN_FILE, HANGMAN_START),
                  play_clip(self.split.right, WORDLE_FILE, WORDLE_START), run_time=CLIP_TIME)

    # e : the videos off the top; the tier list up from the bottom
    def _setup_tier_list(self):
        self.tiers = tl.filled_list(TIERS["letters"], names=TIERS["names"], scale=LIST_SCALE,
                                    panel_width=tl.panel_width_for(TIERS["letters"]),
                                    panel_fill=tl.PANEL_ON_NAVY)
        fits(self.tiers, "the tier list")
        self.tiers.shift(DOWN * OFF)

    @subscene
    def tier_list(self):
        self._setup_tier_list()
        self.sfx(WHOOSH_SFX, at=max(0, 1.5 / 2 - WHOOSH_PEAK), gain=WHOOSH_GAIN)
        self.play(self.split.animate.shift(UP * OFF), self.tiers.animate.shift(UP * OFF),
                  run_time=1.5)
        self.remove(self.split)
        self.split = None

    # f : every tier but MID▲ dims
    @subscene
    def mid_top(self):
        self.play(*tl.emphasize(self.tiers, MID_UP), run_time=0.6)

    # g : the tiers back to full; every letter but R, S, T, N dims
    @subscene
    def rstn(self):
        self.play(*tl.reset(self.tiers),
                  *tl.emphasize_letters([(self.tiers, TIERS["letters"])], RSTN), run_time=0.6)

    # h : the spotlight moves to the vowels
    @subscene
    def vowels(self):
        self.play(*tl.emphasize_letters([(self.tiers, TIERS["letters"])], VOWEL_LETTERS),
                  run_time=0.6)

    # i : every letter back to full
    @subscene
    def undim(self):
        self.play(*tl.reset_letters([(self.tiers, TIERS["letters"])]), run_time=0.6)

    # ── sounds (03's) ─────────────────────────────────────────────────────────
    def _bars_up(self, step):
        """Bars going up: sounds.py's BAR_UP, `step` 2-semitone steps up, starting as the
        bars start, whose run_time is the sound's length (03's `_bars_up`)."""
        name, gain, _ = BAR_UP[step]
        self.sfx(name, gain=gain)

    def _move_sfx(self, run_time):
        """A move with no sound of its own: sounds.py's MOVE, loudest mid-move."""
        name, gain, peak = MOVE
        self.sfx(name, at=max(0, run_time / 2 - peak), gain=gain)

    def _poof(self, run_time):
        """A quick fade-out's sound: the poof, loudest mid-fade."""
        self.sfx(QUICK_WHOOSH_SFX, at=max(0, run_time / 2 - QUICK_WHOOSH_PEAK),
                 gain=QUICK_WHOOSH_GAIN)
