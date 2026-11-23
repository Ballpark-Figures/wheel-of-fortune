"""Scene 05: the greedy strategy, played on a puzzle, and the tier list it gives. On the
left a blank TRYING MY LUCK (WHAT ARE YOU DOING?, the user's for the script's PHRASE;
in 2 lines; the user's puzzle in place of the
script's BEATING THE ODDS); on the right the top letters by the puzzle's
chance of having them. The top one is called, the bars resize and re-rank, and so on to a
full board. Then the Hangman and Wordle videos side by side, and the Wheel of Fortune
tier list (consonant first), its tiers and letters spotlit in turn.

Follows scene 04 directly, so it opens on 04's last frame (..._N_, its pie and the missed
S and T, rebuilt
with 04's own builders: `_end_of_04`). THD follows, so it ends with the tier list up and
nothing dimmed.

BEAT MAP
  a from_04    — 04's last frame off the top as the blank board and its category pill come
                 up from the bottom on the left (the user's beat, 2026-11-06, in place of
                 the script's "start with" the board; not in the Doc yet)
  b bars       — on the right, the top 10 consonants' rows come in; then, word by word,
                 the word's tiles turn its colour as its part of every bar grows (03g's
                 stacked bars, the user's call)
  c first_call — every row but the top one dims; its letter (N) is revealed on the board
  d calls      — in ONE animation (the user): the called row fades away as the rest return
                 to full, their bars take the new chances (each word's part) and they
                 re-rank (vowels
                 now included), a row leaving
                 the top 10 going down off the bottom and one joining it coming up; then
                 the next call, the same way, until every letter is up. Each call's first
                 ding (a miss: its wrong sound) starts the next re-rank, in the same play
                 (the user, 2026-11-12). Every sound effect in d is CALLS_SFX_TRIM dB down. A letter not in
                 the puzzle (O, A, E, F, S), 04m's missed N's look, comes up from the
                 bottom (the user)
                 into a row under the category (the script's "not present" animation)
  e videos     — everything off the top as a split screen of two watch pages comes up
                 from the bottom, each on its clip's first frame; then the Hangman video
                 from 23:46 and the Wordle video from 35:37 play side by side
  f tier_list  — the videos off the top; the Wheel of Fortune tier list and its title
                 ("Wheel of Fortune Tier List", the user's) up from the bottom
  g mid_top    — every tier but MID▲ dims
  h tnr        — every tier but TOP and the HIGHs dims (the user), and every letter but
                 T, N, R (the script says RSTN; the user counts only TNR as the top
                 starter letters, 2026-11-06)
  i vowels     — the letter spotlight moves to A, E, I, O (the user: the four in the high
                 tiers); TOP and the HIGHs stay lit
  j undim      — every tier and letter back to full

NUMBERS: every one from assets/tier_list_cache.json, written by assets/tier_list_data.py
from math/next_letter.py over letter_tiers.ipynb's puzzles. b-d: each step's chances
(`PatternRates.chances`, the numbers `best_letter` ranks by), the first call from the
consonants and every later one from all 26, to a full board (the user's call,
2026-11-06). A chart shows the top BARS letters with a chance above 0, fewer when fewer
have one (the user). f-j: the consonant-first tier order (`greedy_tier_order`), cut where
the user said (2026-11-06): TOP E / HIGH▲ ATNI / HIGH▼ RO / MID▲ SHLCGD / MID▼ MUBPF /
LOW▲ YWKV / LOW▼ JXZQ (V moved up into LOW▲ by the user, the same day).

ON-SCREEN TEXT: the puzzle's tiles, the category, the bars' letters, the two watch pages
and the tier list with its title (the user's). No %s on the bars (column 2 asks for
none).

REUSE MAP
  04's last frame (a)     — 04letter_patterns.py's own `_with_dots` and `_pie` at its
                            constants, the pie taken through 04p/q's two `resize_sectors`
                            off camera (`_Offstage`), so the first frame is 04's last
  board                   — assets/board.py `Board.show_puzzle`, half size on the left
                            (03f's HALF and LEFT_BOARD, 03first_guess.py:156)
  category                — assets/scoreboard.py `CategoryPill`, scaled with the board,
                            under it
  rows                    — 03g's: the letter on a tile (assets/tiles.py `tiles`, 03's
                            LETTER_TILE) at LETTER_X, its bar from BAR_X0, BAR_FULL a
                            100% bar, ROW_TOP / ROW_PITCH (03first_guess.py:160-165); the
                            bar a bar_graph `get_stacked_bar`, one part per word in
                            config.WORD_COLORS (03g's, 03first_guess.py:603)
  rows in (b)             — WheelOfFortuneScene.play_items (tut per row), as 03g:646
  bars grow (b)           — 03g's `_word_bars`: word k's tiles tint (Board.tint, promoted
                            from 03's `_tint`, words from Board.words, from 03's `_words`)
                            as every bar's part k is Restored from its left edge, with
                            BAR_UP a step higher per word (03first_guess.py:632-649)
  emphasis (c, d)         — dim the rest (the house move): every other row to DIM_OPACITY
  reveal (c, d)           — Board.reveal with 02's glock as each tile lights and thud as it
                            shows (02rules.py:285)
  a miss (d)              — 04m's: 04letter_patterns.py's own `_miss` (scoreboard.miss_box's
                            look) up from below the frame's bottom edge (the user) with WRONG
                            (04letter_patterns.py:317); in a row under the category pill,
                            since the bars hold the right (02's misses sit in the right
                            column); they leave with the board
  called row out (d)      — a quick fade inside the step's one animation, with no sound of
                            its own: the move's whoosh covers it (the user)
  re-rank (d)             — rows `set_y` to their slots, leavers DOWN * OFF, joiners up from
                            DOWN * OFF, as 03i's (03first_guess.py:678), with sounds.py MOVE
  sends off the top (a, e, f)— 03f/j's: shift UP * OFF, the new thing up from DOWN * OFF, under
                            WHOOSH (03first_guess.py:589)
  split screen (e)        — bpkfigures.youtube_card `youtube_split` (added for this scene:
                            two `youtube_watch` pages side by side), `show_clip_frame` and
                            `play_clip` on each half, as wordle 09c (09tier_list.py:239)
  watch pages' data       — assets/youtube_data (analytics DB, committed youtube_cache.json)
                            and assets/youtube_media (thumbnails, avatar), copied from
                            wordle's
  footage                 — footage/hangman.mp4 and footage/wordle.mp4, the YouTube
                            uploads (gitignored; hangman.mp4 copied from wordle/footage,
                            wordle.mp4 pulled with yt-dlp)
  title (f)               — 03j's: crisp_text TITLE_SIZE bold white at TITLE_Y, up from
                            the bottom with what it heads (03first_guess.py:692)
  tier list (f)           — bpkfigures.tier_list `filled_list` with the cache's names, NO
                            content panels (`panels=False`, added for this scene: the
                            letters sit on the navy, the user's call); each letter on a
                            white puzzle tile (`token=_tier_tile`: assets/tiles.py `tiles`,
                            TIER_TILE, a bit bigger than the bars' at the user's ask),
                            crimson / blue as 03h
                            (03first_guess.py:655), Y a CONSONANT (`tl.ink_color(...,
                            tl.WITHOUT_Y)`; the shared default counts Y a vowel)
  tier emphasis (g)       — tier_list `emphasize` / `reset`
  letter emphasis (h-j)   — tier_list `emphasize_letters` / `reset_letters` (wordle 09f-h)

A call (c, d) is QUICK SCORING: every tile of the letter at once, one glock and one thud;
a hit and a miss take the same time (the user, 2026-11-12). The clips' run_time (CLIP_TIME)
has to cover the VO itself, since a playing clip cannot be stretched in the edit as a
still can.

Render:  render 05a --fast
"""
from pathlib import Path
import importlib.util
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

# scene 04's module, for its last frame (a module name cannot start with a digit, so it
# is loaded by path)
_spec = importlib.util.spec_from_file_location(
    "letter_patterns_04", Path(__file__).resolve().parent / "04letter_patterns.py")
P04 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P04)

DATA = load()
GREEDY = DATA["greedy"]
STEPS = GREEDY["steps"]
TIERS = DATA["tiers"]

FOOTAGE = Path(__file__).resolve().parents[2] / "footage"
HANGMAN_FILE, HANGMAN_START = str(FOOTAGE / "hangman.mp4"), "23:49"
WORDLE_FILE, WORDLE_START = str(FOOTAGE / "wordle.mp4"), "35:40"
# the script's 23:46 and 35:37, each 3 s later (the user, 2026-11-12)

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
DIM = 0.2                              # an un-emphasised row
QUICK_STEP = 0.35                      # a call's lit-to-shown: quick scoring (07's, 09's)
MISS_SCALE = HALF                      # a missed letter's tile: the board's own size (the
                                       # user)
MISS_GAP = 0.12                        # between missed letters
MISS_BELOW = 0.35                      # their row's top, this far under the pill

# ── d: the videos ─────────────────────────────────────────────────────────────
CLIP_TIME = 12.0                       # see FLAGGED; 20 until 2026-11-12, the user: 3 s off
                                       # the start and 5 off the end
CALLS_SFX_TRIM = -5.0                  # dB on every sound effect in d (the user, 2026-11-12)

# ── e-i: the tier list ────────────────────────────────────────────────────────
TITLE_Y, TITLE_SIZE = 3.5, 44          # 03j's title
TITLE = "Wheel of Fortune Tier List"   # the user's
LIST_SCALE = 0.92                      # the list under the title
TIER_TILE = 0.68                       # its letters' tiles: 0.76 tall in a 0.82 row, 0.63
                                       # wide on a 0.82 pitch (before LIST_SCALE)
MID_UP = 3                             # MID▲'s row
TOP_HIGH = {0, 1, 2}                   # TOP, HIGH▲, HIGH▼: lit in h and i (the user)
TNR = "TNR"                            # the user's top starter letters
VOWEL_LETTERS = "AEIO"                 # the four in the high tiers (the user)


def _top(step):
    """The letters a chart shows after `step` calls: the top BARS by chance, those above
    0 only, a tie to the earlier letter (as best_letter). [(letter, chance)]."""
    ch = STEPS[step]["chances"]
    ranked = sorted(((l, p) for l, p in ch.items() if p > 0), key=lambda lp: (-lp[1], lp[0]))
    return ranked[:BARS]


def _tier_tile(letter):
    """A tier-list letter on a white puzzle tile (the bars' own tile, at TIER_TILE), the
    letter crimson for a vowel and blue for a consonant as 03h colours them, Y a
    consonant (the user's choice of look, 2026-11-06)."""
    t = tiles(letter, TIER_TILE)
    t.cells[0][1].set_color(tl.ink_color(letter, tl.WITHOUT_Y))
    return t


def _slot_y(slot):
    return ROW_TOP - slot * ROW_PITCH


class _Offstage:
    """Stands in for the scene so an animation helper can be run to its end with nothing
    played or heard: `play` takes each animation straight to its last frame."""

    def add(self, *mobjects):
        pass

    def remove(self, *mobjects):
        pass

    def play(self, *anims, **kwargs):
        for a in anims:
            a.begin()
            a.interpolate(1.0)
            a.finish()


def _end_of_04():
    """Scene 04's last frame: ..._N_ and its pie, built by 04's own code (o), the pie then
    taken through p's and q's resizes (off camera, silent), and p's and q's missed S and
    T."""
    ing = P04._with_dots("_N_", P04.ING_TILE, True).move_to(P04.SIDE_AT)
    pie = P04._pie("ing", 0, P04.SIDE_PIE_X, 0, P04.SIDE_PIE_R, what="04's -_N_ pie")
    for stage in (1, 2):
        pie.resize_sectors(_Offstage(), P04.PIES["ing"]["stages"][stage]["values"], 1.0,
                           sound=False)
    return VGroup(ing, pie, *P04._ing_misses())


class TierList(WheelOfFortuneScene):
    """BEAT MAP
    from_04    — 04's last frame off the top; the blank board up from the bottom
    bars       — the top 10 consonants' bars
    first_call — every row but the top one dims; T is revealed
    calls      — resize, re-rank, call; again and again to a full board
    videos     — all off the top; the split screen up; the two clips play
    tier_list  — the videos off the top; the tier list up from the bottom
    mid_top    — every tier but MID▲ dims
    tnr        — every letter but TNR dims
    vowels     — the spotlight to the vowels
    undim      — every letter back to full
    """

    def setup_scene(self):
        self.prev = _end_of_04()       # 04's last frame, on from the first frame
        self.add(self.prev)
        self.left = self.board = None
        self.rows = {}                 # letter -> its row, for the rows on screen
        self.split = None
        self.tiers = self.title = None

    # ── the rows ──────────────────────────────────────────────────────────────
    def _row(self, letter, slot):
        """A letter on its tile and its stacked bar, one part per word (this step's), in
        row `slot`."""
        y = _slot_y(slot)
        parts = STEPS[self._step]["parts"][letter]
        lab = tiles(letter, LETTER_TILE).move_to([LETTER_X, y, 0])
        bar = get_stacked_bar(parts, WORD_COLORS[:len(parts)], length=BAR_FULL, height=BAR_H)
        bar.shift([BAR_X0, y, 0])
        row = fits(VGroup(lab, bar), f"{letter}'s row")
        row.letter, row.tile, row.bar = letter, lab, bar
        return row

    _sfx_trim = 0.0                         # dB added to every cue (d sets it)

    def sfx(self, name, at=0.0, gain=None):
        """BpkScene.sfx, with `_sfx_trim` dB added (0 but in d)."""
        super().sfx(name, at=at, gain=(gain or 0.0) + self._sfx_trim)

    def _emphasize_top(self, run_time):
        """Every row but the top one dims; with no other row left, the same time held,
        so the last call keeps the rhythm (the user, 2026-11-12)."""
        top = _top(self._step)[0][0]
        others = [row.animate.set_opacity(DIM) for l, row in self.rows.items() if l != top]
        if others:
            self.play(*others, run_time=run_time)
        else:                               # the last letter stands alone
            self.wait(run_time)

    def _call_anim(self, call_time):
        """The step's letter as ONE animation `call_time` long, hit or miss alike (the
        user, 2026-11-12: the same length for both), with its sounds; returns (the
        animation, the missed box or None). A hit is QUICK SCORING (07m-t's, 09f's,
        12's `_quick_score`): every tile lit at once with ONE glock, every letter shown
        QUICK_STEP later with ONE thud. A miss comes up from below the frame into the
        next slot under the category (04m's, with WRONG)."""
        letter = STEPS[self._step]["pick"]
        if STEPS[self._step]["hit"]:
            # shown QUICK_STEP after lighting, then held to `call_time` (a scaled run_time
            # would stretch the lit-to-shown gap too)
            reveal = self.board.reveal(letter, None, step=0, delay=QUICK_STEP,
                                       tail=call_time - QUICK_STEP)
            self.sfx(GLOCK[0], at=reveal.light_times[0], gain=GLOCK[1])
            self.sfx(LETTER_THUD[0], at=reveal.show_times[0], gain=LETTER_THUD[1])
            return reveal, None
        box = P04._miss(letter, MISS_SCALE).move_to(self.miss_slots[len(self.misses)])
        fits(box, f"the missed {letter}")
        home = box.get_center()
        box.shift(DOWN * (config.frame_y_radius + box.get_top()[1]))   # up from below
        self.sfx(WRONG[0], gain=WRONG[1])
        return box.animate(run_time=call_time).move_to(home), box

    def _keep_miss(self, box):
        if box is not None:
            self.misses.add(box)
            self.left.add(box)              # it leaves with the board

    def _call(self, call_time):
        """The step's letter on its own (_call_anim)."""
        anim, box = self._call_anim(call_time)
        self.play(anim, run_time=call_time)
        self._keep_miss(box)

    def _row_to(self, row, y):
        """Animations taking `row` to height `y` at full opacity, its bar to this step's
        parts (each word's part resized and moved to sit after the parts before it; a part
        of 0 a sliver). Every piece gets ONE target holding all of it, since a piece
        animated in a play ignores whatever its row is animated to in the same play."""
        parts = STEPS[self._step]["parts"][row.letter]
        anims = [row.tile.animate.set_y(y).set_opacity(1)]
        x = BAR_X0
        for seg, share in zip(row.bar.segments, parts):
            w = max(share * BAR_FULL, 1e-3)
            anims.append(seg.animate.stretch_to_fit_width(w).move_to([x + w / 2, y, 0])
                         .set_opacity(1))
            x += share * BAR_FULL
        return anims

    def _next_step_anims(self, fade_frac):
        """The next step's move, as animations to play (with the rows leaving the top 10,
        to remove after). One animation (the user): the called row fades away over the first `fade_frac`
        of it, as every other row returns to full, takes the next step's bar lengths and
        moves to its new rank; a row leaving the top 10 goes down off the bottom, one
        joining it comes up from there at its new length."""
        gone = self.rows.pop(STEPS[self._step]["pick"])
        self._step += 1
        top = _top(self._step)
        slot_of = {l: k for k, (l, _) in enumerate(top)}
        anims, leaving = [FadeOut(gone, rate_func=squish_rate_func(smooth, 0, fade_frac))], []
        for l, row in list(self.rows.items()):
            if l in slot_of:
                anims += self._row_to(row, _slot_y(slot_of[l]))
            else:
                anims += self._row_to(row, row.get_y() - OFF)
                leaving.append(self.rows.pop(l))
        for l, k in slot_of.items():
            if l not in self.rows:
                row = self._row(l, k).shift(DOWN * OFF)
                self.rows[l] = row
                anims.append(row.animate.shift(UP * OFF))
        return anims, leaving

    def _next_step(self, run_time, *, fade_frac):
        """The next step's move on its own (_next_step_anims)."""
        anims, leaving = self._next_step_anims(fade_frac)
        self._move_sfx(run_time)
        self.play(*anims, run_time=run_time)
        self.remove(*leaving)

    def _call_and_next(self, call_time, step_time, *, fade_frac):
        """The step's call (_call_anim) with the NEXT step's move starting as it does (at
        its ding, or a miss's wrong sound), in one play (the user, 2026-11-12): as soon as
        a letter lights, the next pick is already on its way to the top."""
        call, box = self._call_anim(call_time)
        anims, leaving = self._next_step_anims(fade_frac)
        total = max(call_time, step_time)
        move = AnimationGroup(*anims, run_time=step_time)
        self.sfx(MOVE[0], at=max(0, step_time / 2 - MOVE[2]), gain=MOVE[1])
        self.play(Succession(call, Wait(total - call_time)) if total > call_time else call,
                  Succession(move, Wait(total - step_time)) if total > step_time else move,
                  run_time=total)
        self.remove(*leaving)
        self._keep_miss(box)

    # a : 04's last frame off the top; the board and its pill up from the bottom
    def _setup_from_04(self):
        self.board = Board()
        self.board.show_puzzle(GREEDY["lines"])
        self.board.scale(HALF, scale_stroke=True)
        pill = CategoryPill(GREEDY["category"]).scale(HALF, scale_stroke=True)
        pill.next_to(self.board, DOWN, buff=PILL_BUFF * HALF)
        self.left = VGroup(self.board, pill).move_to(LEFT_BOARD)
        fits(self.left, "the board")
        # one slot per missed letter, in call order, centred under the board
        n = sum(not s["hit"] for s in STEPS)
        w = P04._miss("M", MISS_SCALE).width
        y = pill.get_bottom()[1] - MISS_BELOW - P04._miss("M", MISS_SCALE).height / 2
        x0 = self.board.get_x() - (n - 1) * (w + MISS_GAP) / 2
        self.miss_slots = [np.array([x0 + k * (w + MISS_GAP), y, 0]) for k in range(n)]
        self.misses = VGroup()
        self.left.shift(DOWN * OFF)          # the slots are where the board lands

    @subscene
    def from_04(self):
        self._setup_from_04()
        self.sfx(WHOOSH_SFX, at=max(0, 1.5 / 2 - WHOOSH_PEAK), gain=WHOOSH_GAIN)
        self.play(self.prev.animate.shift(UP * OFF), self.left.animate.shift(UP * OFF),
                  run_time=1.5)
        self.remove(self.prev)
        self.prev = None

    # b : the top consonants' rows in; then word by word its colour and its part of each bar
    def _setup_bars(self):
        self._step = 0
        for slot, (l, _) in enumerate(_top(0)):
            self.rows[l] = self._row(l, slot)
        for row in self.rows.values():
            for seg in row.bar.segments:
                seg.save_state()
                seg.stretch(1e-3, dim=0, about_edge=LEFT)
                seg.set_fill(opacity=0)     # the sliver hidden until its part grows
        self.word_cells = self.board.words()

    def _word_bars(self, k, tint_run_time, bar_run_time):
        """Word k's tiles turn its colour as its part of each bar grows, with the retro
        ascend, 2 semitones higher for each word (03g's `_word_bars`)."""
        self._bars_up(k)
        for row in self.rows.values():
            row.bar.segments[k].set_fill(opacity=1)
        self.play(self.board.tint(self.word_cells[k], WORD_COLORS[k], run_time=tint_run_time),
                  *[Restore(row.bar.segments[k], run_time=bar_run_time)
                    for row in self.rows.values()])

    @subscene
    def bars(self):
        self._setup_bars()
        rows = list(self.rows.values())
        self.add(*[row.bar for row in rows])
        self.play_items([row.tile for row in rows], run_time=0.75, lag_ratio=0.22)
        self._word_bars(0, tint_run_time=0.6, bar_run_time=0.85)
        self._word_bars(1, tint_run_time=0.6, bar_run_time=0.76)
        self._word_bars(2, tint_run_time=0.6, bar_run_time=0.67)
        self.word_cells = None

    # c : every row but the top one dims; its letter is revealed
    @subscene
    def first_call(self):
        self._emphasize_top(0.5)
        self._call(0.8)

    # d : resize, re-rank and call, again and again to a full board (one beat; every
    #     step the same, so a lockstep loop); each call's first ding starts the next
    #     step's re-rank
    @subscene
    def calls(self):
        step_time, dim_time, call_time = 0.6, 0.4, 0.8
        self._sfx_trim = CALLS_SFX_TRIM                 # every sound in d quieter
        self._next_step(step_time, fade_frac=0.35)       # after c's call
        while True:
            self._emphasize_top(dim_time)
            if self._step + 1 == len(STEPS):
                self._call(call_time)                   # the last call: no next step
                break
            self._call_and_next(call_time, step_time, fade_frac=0.35)
        self._sfx_trim = 0.0

    # e : everything off the top; the split screen up; the two clips play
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

    # f : the videos off the top; the tier list and its title up from the bottom
    def _setup_tier_list(self):
        self.tiers = tl.filled_list(TIERS["letters"], names=TIERS["names"], scale=LIST_SCALE,
                                    panel_width=tl.panel_width_for(TIERS["letters"]),
                                    panels=False,           # no grey boxes (the user)
                                    token=_tier_tile)       # letters on puzzle tiles
        self.title = crisp_text(TITLE, font_size=TITLE_SIZE, color=WHITE,
                                weight=BOLD).move_to([0, TITLE_Y, 0])
        # centred in the space under the title: as far below it as above the frame's
        # bottom (the user found it too close to the title)
        self.tiers.move_to([0, (self.title.get_bottom()[1] - config.frame_y_radius) / 2, 0])
        fits(VGroup(self.title, self.tiers), "the tier list and its title")
        VGroup(self.title, self.tiers).shift(DOWN * OFF)

    @subscene
    def tier_list(self):
        self._setup_tier_list()
        self.sfx(WHOOSH_SFX, at=max(0, 1.5 / 2 - WHOOSH_PEAK), gain=WHOOSH_GAIN)
        self.play(self.split.animate.shift(UP * OFF), self.tiers.animate.shift(UP * OFF),
                  self.title.animate.shift(UP * OFF), run_time=1.5)
        self.remove(self.split)
        self.split = None

    # g : every tier but MID▲ dims
    @subscene
    def mid_top(self):
        self.play(*tl.emphasize(self.tiers, MID_UP), run_time=0.6)

    # h : every tier but TOP and the HIGHs dims, and every letter but T, N, R (the rows'
    #     animations first, so the letters' own settle each letter)
    @subscene
    def tnr(self):
        self.play(*tl.emphasize(self.tiers, TOP_HIGH),
                  *tl.emphasize_letters([(self.tiers, TIERS["letters"])], TNR), run_time=0.6)

    # i : the letter spotlight moves to A, E, I, O; TOP and the HIGHs stay lit
    @subscene
    def vowels(self):
        self.play(*tl.emphasize_letters([(self.tiers, TIERS["letters"])], VOWEL_LETTERS),
                  run_time=0.6)

    # j : every tier and letter back to full
    @subscene
    def undim(self):
        self.play(*tl.reset(self.tiers),
                  *tl.reset_letters([(self.tiers, TIERS["letters"])]), run_time=0.6)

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
