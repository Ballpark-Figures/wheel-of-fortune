"""Scene 14: the bonus round's categories. The three category pills, FAMOUS DUO chosen; the
bonus prizes of the last five years; the table of the most common categories' win rates,
rows spotlit in turn; then only the categories with 300 puzzles or more, spotlit in turn.

  a pills          — THING, FAMOUS DUO, WHAT ARE YOU DOING? in pills, large, centred: on
                     screen from the first frame (the scene follows talking head THI), so a
                     has no animation of its own
  b chosen         — THING and WHAT ARE YOU DOING? dim; then THING off the top and WHAT ARE
                     YOU DOING? off the bottom
  c prizes         — FAMOUS DUO off the top as Bonus Round Prizes and its histogram come up
                     from the bottom
  d table          — the chart off the bottom as the table (Category, # Puzzles, Win Rate)
                     comes down from the top
  e emph_living    — LIVING THINGS and LIVING THING emphasised, the rest dimmed
  f deemph_living  — back to full
  g emph_top       — the top 4
  h emph_bottom    — the bottom 4
  i emph_expert    — ON THE MAP and WHAT ARE YOU WEARING?
  j deemph_expert  — back to full
  k common         — the rows under 300 puzzles fade out; the five left grow, move to fill the
                     frame, and their Win Rates recolour over the five
  l emph_phrase    — PHRASE
  m emph_thing     — THING
  n emph_wayd      — WHAT ARE YOU DOING?
  o deemph         — back to full

Follows talking head THI, so it starts with the pills up. Scene 15 is not animated yet (a
voiceover-only section means its animation is unwritten), so 14 ends with the five-row table
up, for 15 to rebuild and send off (as 10 opens on 09).

NUMBERS: all from assets/bonus_categories_cache.json (assets/bonus_categories_data.py):
  prizes (c)    — math/bonus_analysis.py `last_years` over `load_filtered`, 5 years of air
                  dates (2021-10-21 to 2026-10-20): 759 of 915 bonus rounds with a prize
                  figure, won or not, in $5,000 bands to $100,000 and the 3 $1,000,000 prizes
                  apart (the user's). The mean, $50,499, is the VO's "about $50,000" (not on
                  screen).
  table (d-o)   — bonus.ipynb's "Success rate by category" (`bonus_analysis.success_by_category`,
                  promoted from the notebook for this scene), all dates, 50+ puzzles,
                  '(no category)' left out (the user's), in the notebook's order; checked
                  against its saved output. # Puzzles = rounds with an outcome; Win Rate =
                  success %.
  300 (k)       — the script's: PHRASE, PLACE, THING, PERSON, WHAT ARE YOU DOING? stay.

REUSE MAP
  pills (a)          — scoreboard `CategoryPill` (05tier_list.py:346), scaled PILL_SCALE with
                       its stroke; in setup_scene (after a talking head: already on screen)
  dims (b, e-o)      — scoreboard `_fades` to WHEEL_DIM, as 10's `_emph_part`
                       (10mystery.py:586-605); no sound (10's)
  pills off (b)      — a shift by OFF with quick_whoosh_sfx (11h, 11win_prob.py:385-392)
  swap (c, d)        — 10i's: what is there off one edge as the new thing comes on from the
                       other, whoosh_sfx (10mystery.py:547-560); d the other way round
  histogram (c)      — bpkfigures.histogram `get_histogram`, LIGHT_BLUE, ink WHITE, its own
                       labels dropped for $ labels at the band edges, MONEY_LABEL_SIZE white
                       (09prize_wedge.py:366-384); the $1M bar after an empty band, its label
                       under it
  title (c)          — crisp_text 44 bold white at y 3.5 (09's / 10's TITLE_SIZE, TITLE_Y)
  table (d-o)        — 10's `_column` (10mystery.py:611-636): crisp_text white centred on its
                       column, the header bold, `row_stripes` behind at z -1; sizes 11's
                       scaled down to fit 15 rows, then 10's TABLE_SIZE / HEAD_SIZE / pitch in k
  % colours (d, k)   — assets/pct_color `win_color`, the shown rows' lowest rate red and
                       highest green (11win_prob.py:133-137)
  fade out (k)       — FadeOut with the poof (03's `_poof`, 03first_guess.py:733)
  grow and move (k)  — 10s's move (10mystery.py:680-689): the cells `.animate` to their new
                       places, the stripes Transform to the new ones, move_sfx

SETTLED (the user, 2026-11-10): the $1M its own bar after a gap; '(no category)' left out;
WHAT ARE YOU DOING? with its ?; b dims, then slides off; the scene ends with the table up.

FLAGGED (guesses the script and the user did not settle):
  - PILL_SCALE 1.6 and PILL_GAP; the histogram's size; the table's sizes and columns
  - ticks $0 / $25K / $50K / $75K / $100K at band edges, $1M under its bar; no y axis

Render:  render 14a --very-fast
"""
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from bpkfigures.histogram import get_histogram
from bpkfigures.table import row_stripes
from assets.scoreboard import CategoryPill, PILL_H, PILL_STROKE, WHEEL_DIM, _fades
from assets.tiles import fits
from assets.pct_color import win_color
from assets.bonus_categories_data import load

DATA = load()
PRIZES = DATA["prizes"]
CATS = DATA["categories"]

OFF = 9.5                                # 05's: a shift that takes a thing off the frame
DIM = WHEEL_DIM                          # 10's: an un-emphasised row
TITLE_Y, TITLE_SIZE = 3.5, 44            # 03j's title
MONEY_LABEL_SIZE = 28                    # 07's

# a-b: the pills
PILLS = ["THING", "FAMOUS DUO", "WHAT ARE YOU DOING?"]   # the script's, top to bottom
CHOSEN = "FAMOUS DUO"
PILL_SCALE = 1.6                         # "large text"
PILL_GAP = 0.55

# c: the histogram
H_TITLE = "Bonus Round Prizes"           # the script's
HIST_CENTER = np.array([0.0, -0.9, 0])   # the bars' and axis's centre
HIST_W, HIST_H = 13.0, 5.0
TICKS = (50000, 75000, 100000)           # at band edges, after the pooled <$40K
TICK_GAP = 0.35

# d-o: the table
HEADERS = ("Category", "# Puzzles", "Win Rate")   # the script's
COMMON = 300                             # k: the script's
STRIPE_PAD = 0.5                         # 10's
FULL = {"cell": 28, "head": 26, "head_y": 3.95, "row_y0": 3.35, "pitch": 0.5,
        "col_x": (-2.8, 1.5, 4.4)}       # d: 15 rows
FIVE = {"cell": 40, "head": 32, "head_y": 2.8, "row_y0": 1.75, "pitch": 1.0,
        "col_x": (-3.4, 1.6, 4.9)}       # k: 10's sizes, spread to fill the frame
TOP4 = [c["category"] for c in CATS[:4]]
BOTTOM4 = [c["category"] for c in CATS[-4:]]
LIVING = ["LIVING THINGS", "LIVING THING"]                    # e: the script's
EXPERT = ["ON THE MAP", "WHAT ARE YOU WEARING?"]              # i: the script's
assert "LIVING THINGS" in TOP4 and "LIVING THING" in BOTTOM4

_pct = lambda v: f"{v:.1f}%"


def _colors(rows):
    """Each row's Win Rate colour, the rows' lowest red and highest green (11's)."""
    lo, hi = min(r["pct"] for r in rows), max(r["pct"] for r in rows)
    return {r["category"]: win_color((r["pct"] - lo) / (hi - lo)) for r in rows}


class BonusCategories(WheelOfFortuneScene):
    """BEAT MAP
    pills          — a: the three pills (on screen from the first frame)
    chosen         — b: two dim, then off the top and bottom
    prizes         — c: FAMOUS DUO off the top; Bonus Round Prizes up from the bottom
    table          — d: the chart off the bottom; the table down from the top
    emph_living    — e: LIVING THINGS, LIVING THING
    deemph_living  — f: back to full
    emph_top       — g: the top 4
    emph_bottom    — h: the bottom 4
    emph_expert    — i: ON THE MAP, WHAT ARE YOU WEARING?
    deemph_expert  — j: back to full
    common         — k: under 300 out; the five grow and recolour
    emph_phrase    — l: PHRASE
    emph_thing     — m: THING
    emph_wayd      — n: WHAT ARE YOU DOING?
    deemph         — o: back to full
    """

    def setup_scene(self):
        # on screen from the first frame: the scene follows a talking head
        self.pill_of = {c: CategoryPill(c) for c in PILLS}
        # every pill the widest one's width (the user): its outline rebuilt as
        # CategoryPill's own, wider, round its text
        w = max(p.pill.width for p in self.pill_of.values())
        for p in self.pill_of.values():
            wide = RoundedRectangle(width=w, height=PILL_H, corner_radius=PILL_H / 2,
                                    stroke_color=PILL_STROKE[0], stroke_width=PILL_STROKE[1],
                                    fill_color=BG_COLOR, fill_opacity=1).move_to(p.pill)
            p.submobjects[p.submobjects.index(p.pill)] = wide
            p.pill = wide
        for p in self.pill_of.values():
            p.scale(PILL_SCALE, scale_stroke=True)
        VGroup(*self.pill_of.values()).arrange(DOWN, buff=PILL_GAP).move_to(ORIGIN)
        fits(VGroup(*self.pill_of.values()), "a's pills")
        self.add(*self.pill_of.values())

    # a : the pills, on screen from the first frame; nothing moves
    @subscene
    def pills(self):
        pass

    # b : THING and WHAT ARE YOU DOING? dim; then off the top and the bottom
    @subscene
    def chosen(self):
        others = [self.pill_of[c] for c in PILLS if c != CHOSEN]
        self.play(_fades([(m, DIM) for m in others], VGroup(*others)), run_time=0.5)
        top, bottom = others
        self.quick_whoosh_sfx(0.8)
        self.play(top.animate.shift(UP * OFF), bottom.animate.shift(DOWN * OFF), run_time=0.8)
        self.remove(top, bottom)

    # c : FAMOUS DUO off the top; Bonus Round Prizes up from the bottom (10i's)
    def _setup_prizes(self):
        # slot 0 the pooled band under $40K (the user's), then the $5K bands from $40K to
        # $100K, an empty slot, and the $1M
        b, low = PRIZES["bin"], PRIZES["low"]
        slot = lambda d: 1 + (d - low) // b      # a $5K band's slot
        n_top = slot(PRIZES["top"])              # the $100K band
        bands = {slot(int(k)): n for k, n in PRIZES["bands"].items()}
        assert min(bands) >= 1 and max(bands) <= n_top
        bands[0] = PRIZES["below"]
        million = n_top + 2                      # after one empty band
        bands[million] = PRIZES["million"]
        self.hist = get_histogram(None, counts=bands, min_val=0, max_val=million,
                                  center=HIST_CENTER, width=HIST_W, height=HIST_H,
                                  bar_color=LIGHT_BLUE, ink_color=WHITE,
                                  x_tick_step=10 ** 9, bar_ratio=0.85)
        self.hist.remove(self.hist.x_labels)     # its own "0": the $ labels below
        left = self.hist.x_axis.get_left()[0]
        band_w = HIST_W / (million + 1)
        y = self.hist.x_axis.get_y() - TICK_GAP
        label = lambda t: crisp_text(t, font_size=MONEY_LABEL_SIZE, color=WHITE)
        # the pooled band and the $1M named under their bars, the rest at their band edges
        ticks = VGroup(label(f"<${low // 1000}K").move_to([left + 0.5 * band_w, y, 0]),
                       *[label(f"${d // 1000}K").move_to([left + slot(d) * band_w, y, 0])
                         for d in TICKS],
                       label("$1M").move_to([left + (million + 0.5) * band_w, y, 0]))
        assert all(a.get_right()[0] < c.get_left()[0] - 0.1 for a, c in zip(ticks, ticks[1:])), \
            "two $ labels meet"
        self.hist.add(ticks)
        self.h_title = crisp_text(H_TITLE, font_size=TITLE_SIZE, color=WHITE,
                                  weight=BOLD).move_to([0, TITLE_Y, 0])
        self.chart = VGroup(self.h_title, self.hist)
        fits(self.chart, "c's histogram")
        assert self.hist.bars.get_top()[1] < self.h_title.get_bottom()[1] - 0.2, \
            "a bar meets the title"
        self.chart.shift(DOWN * OFF)

    @subscene
    def prizes(self):
        self._setup_prizes()
        duo = self.pill_of[CHOSEN]
        self.whoosh_sfx(1.5)
        self.play(duo.animate.shift(UP * OFF), self.chart.animate.shift(UP * OFF), run_time=1.5)
        self.remove(duo)
        self.pill_of = None

    # d : the chart off the bottom; the table down from the top
    def _layout(self, rows, L):
        """Every cell of `rows` and the header at layout L: {category: [name, count, pct]},
        the headers, and the stripes."""
        colors = _colors(rows)
        y = lambda k: L["row_y0"] - k * L["pitch"]
        cells = {}
        for k, r in enumerate(rows):
            texts = (r["category"], f"{r['puzzles']:,}", _pct(r["pct"]))
            fills = (WHITE, WHITE, colors[r["category"]])
            cells[r["category"]] = [crisp_text(t, font_size=L["cell"], color=c).move_to([x, y(k), 0])
                                    for t, c, x in zip(texts, fills, L["col_x"])]
        heads = [crisp_text(h, font_size=L["head"], color=WHITE, weight=BOLD).move_to(
            [x, L["head_y"], 0]) for h, x in zip(HEADERS, L["col_x"])]
        everything = [*heads, *[m for cs in cells.values() for m in cs]]
        left = min(m.get_left()[0] for m in everything) - STRIPE_PAD
        right = max(m.get_right()[0] for m in everything) + STRIPE_PAD
        stripes = row_stripes([y(k) for k in range(len(rows))], left, right,
                              L["pitch"]).set_z_index(-1)
        fits(VGroup(*everything, stripes), "the table")
        return cells, heads, stripes

    def _setup_table(self):
        self.cells, self.heads, self.stripes = self._layout(CATS, FULL)
        self.tbl = VGroup(*self.heads, *[m for cs in self.cells.values() for m in cs],
                            self.stripes)
        self.tbl.shift(UP * OFF)

    @subscene
    def table(self):
        self._setup_table()
        self.whoosh_sfx(1.5)
        self.play(self.chart.animate.shift(DOWN * OFF), self.tbl.animate.shift(DOWN * OFF),
                  run_time=1.5)
        self.remove(self.chart)
        self.chart = self.hist = self.h_title = None

    # e-o : rows emphasised, the rest dimmed (10's `_emph_part`); None: every row back
    def _emph(self, keep, run_time):
        targets = [(m, 1.0 if keep is None or c in keep else DIM)
                   for c, cs in self.cells.items() for m in cs]
        self.play(_fades(targets, self.tbl), run_time=run_time)

    @subscene
    def emph_living(self):
        self._emph(LIVING, run_time=0.5)

    @subscene
    def deemph_living(self):
        self._emph(None, run_time=0.5)

    @subscene
    def emph_top(self):
        self._emph(TOP4, run_time=0.5)

    @subscene
    def emph_bottom(self):
        self._emph(BOTTOM4, run_time=0.5)

    @subscene
    def emph_expert(self):
        self._emph(EXPERT, run_time=0.5)

    @subscene
    def deemph_expert(self):
        self._emph(None, run_time=0.5)

    # k : the rows under 300 fade out; the five left grow, move and recolour (10s's move)
    def _setup_common(self):
        self.kept = [r for r in CATS if r["puzzles"] >= COMMON]
        assert [r["category"] for r in self.kept] == [
            "PHRASE", "PLACE", "THING", "PERSON", "WHAT ARE YOU DOING?"]
        self.gone = [m for c, cs in self.cells.items()
                     if c not in {r["category"] for r in self.kept} for m in cs]
        self.cells_to, self.heads_to, self.stripes_to = self._layout(self.kept, FIVE)

    @subscene
    def common(self):
        self._setup_common()
        self.quick_whoosh_sfx(0.5)               # the poof (03's `_poof`)
        self.play(FadeOut(VGroup(*self.gone)), run_time=0.5)
        self.remove(*self.gone)
        moves = [Transform(a, b) for a, b in zip(self.heads, self.heads_to)]
        for c in self.cells_to:
            moves += [Transform(a, b) for a, b in zip(self.cells[c], self.cells_to[c])]
        self.move_sfx(1.2)
        self.play(*moves, Transform(self.stripes, self.stripes_to), run_time=1.2)
        self.cells = {c: self.cells[c] for c in self.cells_to}
        self.tbl = VGroup(*self.heads, *[m for cs in self.cells.values() for m in cs],
                            self.stripes)
        self.gone = self.cells_to = self.heads_to = self.stripes_to = None

    @subscene
    def emph_phrase(self):
        self._emph(["PHRASE"], run_time=0.5)

    @subscene
    def emph_thing(self):
        self._emph(["THING"], run_time=0.5)

    @subscene
    def emph_wayd(self):
        self._emph(["WHAT ARE YOU DOING?"], run_time=0.5)

    @subscene
    def deemph(self):
        self._emph(None, run_time=0.5)
