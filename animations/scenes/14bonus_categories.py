"""Scene 14: the bonus round's categories. The three category pills, FAMOUS DUO chosen; the
bonus prizes of the last five years; the table of the most common categories' win rates,
rows spotlit in turn; then the categories with 300 puzzles or more, by season-adjusted odds,
beside the win rate and each category's use over the years.

  a pills          — THING, FAMOUS DUO, WHAT ARE YOU DOING? in pills of one width, large,
                     centred: on screen from the first frame (the scene follows talking head
                     THI), so a has no animation of its own
  b chosen         — THING and WHAT ARE YOU DOING? dim; then THING off the top and WHAT ARE
                     YOU DOING? off the bottom
  c bonus_wheel    — FAMOUS DUO up to the top as the bonus wheel comes up from the bottom
                     spinning, under a big flapper (no pointer); it lands on GAME's E, the
                     rest of the wheel dimming as it stops
  d pills_back     — back the way they came: the wheel off the bottom, FAMOUS DUO to the
                     middle, THING and WHAT ARE YOU DOING? back from the top and the bottom
                     at full brightness (the user)
  e prizes         — the pills off the left as Bonus Round Prizes and its histogram come in
                     from the right
  f table          — the chart off the bottom as the table (Category, # Puzzles, Win Rate)
                     comes down from the top
  g emph_living    — LIVING THINGS and LIVING THING emphasised, the rest dimmed
  h deemph_living  — back to full
  i emph_top       — the top 4
  j emph_bottom    — the bottom 4
  k deemph_bottom  — back to full (the user: before the next emphasis)
  l emph_expert    — ON THE MAP and WHAT ARE YOU WEARING?
  m deemph_expert  — back to full
  n common         — the rows under 300 puzzles fade out; in one move the five spread into the
                     left half, re-sorted by Adjusted Odds as that column fades in, Win Rate
                     recoloured over the five and fading part way; WHAT ARE / YOU DOING? on
                     two lines, so the four columns spread
  o charts         — Win Rate (top right, its line) and an empty Category Use (bottom right)
                     in from the right
  p emph_phrase    — PHRASE emphasised; its line drawn on Category Use with its name
  q emph_thing     — THING, the same
  r emph_wayd      — WHAT ARE YOU DOING?, the same
  s deemph         — every row back; PLACE's and PERSON's lines drawn

Follows talking head THI, so it starts with the pills up. Scene 15 is not animated yet (a
voiceover-only section means its animation is unwritten), so 14 ends with the table and both
charts up, for 15 to rebuild and send off (as 10 opens on 09).

NUMBERS: all from assets/bonus_categories_cache.json (assets/bonus_categories_data.py),
each from math/bonus_analysis.py and checked against bonus.ipynb's saved output:
  prizes (e)    — `last_years` over `load_filtered`, 5 years of air dates (2021-10-21 to
                  2026-10-20): 759 of 915 bonus rounds with a prize figure, won or not; one
                  band under $40,000 (113), $5,000 bands to $100,000, and the 3 $1,000,000
                  prizes apart (the user's). The mean, $50,499, is the VO's "about $50,000"
                  (not on screen).
  table (f-s)   — `success_by_category` (the notebook's "Success rate by category"), all
                  dates, 50+ puzzles, '(no category)' left out (the user's), in the notebook's
                  order. # Puzzles = rounds with an outcome; Win Rate = success %.
  Adjusted Odds (n-s) — `adjusted_odds`, the notebook's season-adjusted odds ratio against the
                  average bonus round (the user's choice for the script's "Relative Win Rate",
                  renamed by the user): PHRASE 1.09, PLACE 0.96, WAYD? 0.92, THING 0.85,
                  PERSON 0.83, the order l sorts to.
  300 (n)       — the script's: PHRASE, PLACE, THING, PERSON, WHAT ARE YOU DOING? stay.
  charts (o-s)  — 5-year windows by their last year, 1996-2026 (the user's): Win Rate,
                  `moving_win_rate` (the notebook's moving average of % solved); Category Use,
                  `window_shares` (its category use, % of the window's bonus puzzles).

REUSE MAP
  pills (a)          — scoreboard `CategoryPill` (05tier_list.py:346), its outline rebuilt at
                       the widest pill's width (the user), scaled PILL_SCALE with its stroke;
                       in setup_scene (after a talking head: already on screen)
  dims (b, g-s)      — scoreboard `_fades` to WHEEL_DIM, as 10's `_emph_part`
                       (10mystery.py:586-605); no sound (10's)
  pills off (b)      — a shift by OFF with quick_whoosh_sfx (11h, 11win_prob.py:385-392)
  swap (d, f)        — 10i's: what is there off one edge as the new thing comes on from the
                       other, whoosh_sfx (10mystery.py:547-560); d the other way round
  histogram (e)      — bpkfigures.histogram `get_histogram`, LIGHT_BLUE, ink WHITE, its own
                       labels dropped for $ labels, MONEY_LABEL_SIZE white
                       (09prize_wedge.py:366-384); every label centred under its band's bar
                       (the user)
  title (e)          — crisp_text 44 bold white at y 3.5 (09's / 10's TITLE_SIZE, TITLE_Y)
  table (f-s)        — 10's `_column` (10mystery.py:611-636): crisp_text white centred on its
                       column, the header bold, `row_stripes` behind at z -1; sizes 11's
                       scaled down to fit 15 rows
  colours (f, n)     — assets/pct_color `win_color`, the shown rows' lowest red and highest
                       green (11win_prob.py:133-137); Adjusted Odds on it too (the user)
  fade out (n)       — FadeOut with the poof (03's `_poof`, 03first_guess.py:733)
  move, new column (n) — 10s's move (10mystery.py:680-689): cells Transform to their new
                       places, the stripes Transform, the new column fading in over the move's
                       last 70%, Win Rate to WHEEL_DIM within it (11i's fade), move_sfx
  charts (o)         — bpkfigures.line_graph `get_line_graph`, WHITE ink (wordle 16's on navy,
                       16multiwordle.py:1039-1048), ticks rewritten at 13's chart text size with
                       % on y; titles 13's corner chart title (28 bold); in from the right with
                       quick_whoosh_sfx (one element coming on)
  lines (p-s)        — wordle 16's `_draw` (16multiwordle.py:1158-1171): Create, the end label
                       fading in, labels on screen moved apart by `spread_label_ys`
  bonus wheel (c)    — assets/wheel.py `BonusWheel` (02zd's); its flapper a `Pointers` of the
                       yellow seat alone, no triangle, `flapper_scale` (added for 14c), so it
                       reacts to the bonus wheel's 48 pegs; the spin `Wheel.spin` with `full`
                       and `rise` as `play_spin` (config.py:118-164), the "peg" taps at its gain (sounds.py PEG)
  wheel in (c)       — rising spin under whoosh_sfx (02zd, 02rules.py:562-569); FAMOUS DUO's
                       move rides the same rise
  landing (c)        — scoreboard `spin_dims`' wheel dim (scoreboard.py:369-397): the other
                       spaces, ring and pegs to WHEEL_DIM with `landing_rate`, via `_fades`
  wheel off, pills back (d) — the wheel off the bottom as b's pills come back down and up
                       with FAMOUS DUO to its a place, whoosh_sfx; THING and WHAT ARE YOU
                       DOING? undimmed with `_fades` as they move (the user: full brightness)
  sideways swap (e)  — 10t's `_next_table` (10mystery.py:753-755): off the left, in from
                       the right by SIDE_OFF, whoosh_sfx

SETTLED (the user, 2026-11-10): pills one width; the $1M its own bar after a gap, prizes
under $40K one bar; '(no category)' left out; WHAT ARE YOU DOING? with its ?; b dims, then
slides off; Adjusted Odds = the season-adjusted odds ratio, 1.09× on the gradient; the five
spread, not grown; 5-year windows, titled Win Rate and Category Use; names at line ends, %
y-axes.

FLAGGED (guesses the script and the user did not settle):
  - c: FLAPPER_SCALE 2.5, the spin's 4 s, the rise's share, the wheel's size (it fills the
    frame under FAMOUS DUO)
  - PILL_SCALE 1.6 and PILL_GAP; the histogram's size; the tables' sizes and columns (n's
    stripes padded 0.25, not 10's 0.5, to fit the left half)
  - the line colours (USE_COLORS): none red or green (the table's gradient) nor LIGHT_BLUE
    (Win Rate's line)
  - the charts' x ticks are the windows' last years (2000, 2010, 2020)
  - WHAT ARE / YOU DOING? on two lines in the table from n and at its line's end (the user)
  - p-r: each row's emphasis and its line in one play; a dimmed row's Win Rate at DIM x DIM

Render:  render 14a --very-fast
"""
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from bpkfigures.histogram import get_histogram
from bpkfigures.line_graph import get_line_graph, line_point, spread_label_ys

from bpkfigures.table import row_stripes
from assets.scoreboard import (CategoryPill, PILL_H, PILL_STROKE, WHEEL_DIM, _fades,
                               landing_rate)
from assets.tiles import fits
from assets.pct_color import win_color
from assets.bonus_categories_data import load
from assets.wheel import BonusWheel, BONUS_ITEMS, Pointers, REGULAR_SPIN

DATA = load()
PRIZES = DATA["prizes"]
CATS = DATA["categories"]

OFF = 9.5                                # 05's: a shift that takes a thing off the frame
SIDE_OFF = 16.0                          # e: off the side (10's SIDE_OFF)
DIM = WHEEL_DIM                          # 10's: an un-emphasised row
TITLE_Y, TITLE_SIZE = 3.5, 44            # 03j's title
MONEY_LABEL_SIZE = 28                    # 07's

# a-b: the pills
PILLS = ["THING", "FAMOUS DUO", "WHAT ARE YOU DOING?"]   # the script's, top to bottom
CHOSEN = "FAMOUS DUO"
PILL_SCALE = 1.6                         # "large text"
PILL_GAP = 0.55

# c: the bonus wheel
DUO_TOP = 4.2                            # FAMOUS DUO's top, at the frame's top
WHEEL_GAP = 0.25                         # FAMOUS DUO's bottom to the flapper's top
WHEEL_BOTTOM = -4.25                     # the ring's bottom
FLAPPER_SCALE = 2.5                      # the script's "big flapper"
LANDING = 13                             # GAME's E (the user's)
assert BONUS_ITEMS[LANDING] == "E"

# e: the histogram
H_TITLE = "Bonus Round Prizes"           # the script's
HIST_CENTER = np.array([0.0, -0.9, 0])   # the bars' and axis's centre
HIST_W, HIST_H = 13.0, 5.0
TICKS = (50000, 75000, 100000)           # at band edges, after the pooled <$40K
TICK_GAP = 0.35

# f-r: the table
HEADERS = ("Category", "# Puzzles", "Win Rate")   # the script's
COMMON = 300                             # n: the script's
STRIPE_PAD = 0.5                         # 10's
FULL = {"cell": 28, "head": 26, "head_y": 3.95, "row_y0": 3.35, "pitch": 0.5,
        "col_x": (-2.8, 1.5, 4.4)}       # f: 15 rows
# n: the five, spread to fill the height in the left half (the user: spread, not grown), with
# the Adjusted Odds column, sorted by it
ODDS_HEAD = ("Adjusted", "Odds")         # the user's name, on two lines to fit
FIVE = {"cell": 24, "head": 22, "head_bottom": 2.75, "row_y0": 2.05, "pitch": 1.0,
        "col_x": (-6.25, -4.06, -2.24, -0.48)}
TABLE_RIGHT = 1.1                        # the table's right edge stays left of this
FIVE_PAD = 0.25                          # n's stripes past the text (10's 0.5, tightened to fit)
NAME_PITCH = 0.36                        # a two-line name's baselines apart (11's LINE_PITCH)
# o-s: the charts on the right (13b / 12c's corner chart text sizes)
CHART_TITLE_SIZE = 28                    # 13's ROUNDS_TITLE_SIZE
CHART_TEXT_SIZE = 22                     # 13's ROUNDS_TEXT_SIZE, 12c's ticks
CHART_TITLES = ("Win Rate", "Category Use")   # the user's names
CHART_X, CHART_W, CHART_H = 4.0, 4.5, 2.5    # each plot box's centre x and size
CHART_Y = (2.15, -1.85)                  # the two plot boxes' centres
CHART_Y_MAX = 60                         # both in %, ticks 20 40 60
CHART_X_TICKS = (2000, 2010, 2020)       # windows by their last year
TITLE_GAP = 0.25
END_LABEL_SIZE = 15
NAME_LINES = {"WHAT ARE YOU DOING?": ("WHAT ARE", "YOU DOING?")}   # the user: two words a line,
                                         # in the table from k and at its line's end
END_GAP = 0.12
LINE_GAP = 0.04                          # spread_label_ys' gap between end labels
WIN_LINE = LIGHT_BLUE                    # charts are LIGHT_BLUE
# a line per category, none red or green (the table's gradient) nor LIGHT_BLUE
USE_COLORS = {"PHRASE": LIGHT_ORANGE, "THING": LIGHT_YELLOW,
              "WHAT ARE YOU DOING?": LIGHT_PURPLE, "PLACE": ManimColor(LIGHT_TEAL),
              "PERSON": ManimColor(WHEEL_PINK)}
YEARS = DATA["years"]
TOP4 = [c["category"] for c in CATS[:4]]
BOTTOM4 = [c["category"] for c in CATS[-4:]]
LIVING = ["LIVING THINGS", "LIVING THING"]                    # g: the script's
EXPERT = ["ON THE MAP", "WHAT ARE YOU WEARING?"]              # l: the script's
assert "LIVING THINGS" in TOP4 and "LIVING THING" in BOTTOM4

_pct = lambda v: f"{v:.1f}%"


_odds = lambda v: f"{v:.2f}×"            # the user's
WIN_COL = 2                              # a row's cells: name, puzzles, Win Rate, (odds)


def _colors(rows, key="pct"):
    """Each row's colour for `key`, the rows' lowest red and highest green (11's)."""
    lo, hi = min(r[key] for r in rows), max(r[key] for r in rows)
    return {r["category"]: win_color((r[key] - lo) / (hi - lo)) for r in rows}


class BonusCategories(WheelOfFortuneScene):
    """BEAT MAP
    pills          — a: the three pills (on screen from the first frame)
    chosen         — b: two dim, then off the top and bottom
    bonus_wheel    — c: FAMOUS DUO to the top; the bonus wheel spins up, lands on an E
    pills_back     — d: the wheel off the bottom; the three pills back, full brightness
    prizes         — e: the pills off the left; Bonus Round Prizes in from the right
    table          — f: the chart off the bottom; the table down from the top
    emph_living    — g: LIVING THINGS, LIVING THING
    deemph_living  — h: back to full
    emph_top       — i: the top 4
    emph_bottom    — j: the bottom 4
    deemph_bottom  — k: back to full
    emph_expert    — l: ON THE MAP, WHAT ARE YOU WEARING?
    deemph_expert  — m: back to full
    common         — n: under 300 out; the five left, by Adjusted Odds
    charts         — o: Win Rate and Category Use in on the right
    emph_phrase    — p: PHRASE, its line
    emph_thing     — q: THING, its line
    emph_wayd      — r: WHAT ARE YOU DOING?, its line
    deemph         — s: back to full; the other lines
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

    # c : FAMOUS DUO up to the top as the bonus wheel comes up from the bottom, spinning,
    # under a big flapper (no pointer); it lands on GAME's E
    def _setup_wheel(self):
        duo = self.pill_of[CHOSEN]
        self.duo_rise = UP * (DUO_TOP - duo.get_top()[1])
        self.bonus = BonusWheel()
        self.flapper = Pointers(self.bonus, ("yellow",), triangles=False,
                                flapper_scale=FLAPPER_SCALE)
        both = VGroup(self.bonus, self.flapper)
        top = DUO_TOP - duo.height - WHEEL_GAP
        both.scale((top - WHEEL_BOTTOM) / both.height, scale_stroke=True)
        both.move_to([0, (top + WHEEL_BOTTOM) / 2, 0])
        fits(both, "c's wheel")
        # from just below the frame
        rise = both.get_top()[1] + config.frame_y_radius + 0.1
        both.shift(DOWN * rise)
        self.wheel_rise = UP * rise

    def _landed(self, spin_time, total):
        """The landed space emphasised as the wheel stops: every other space, the ring and
        the pegs to WHEEL_DIM (spin_dims' parts and timing; the bonus wheel has no border)."""
        w = self.bonus
        parts = [(w.space(i), 1.0 if i == LANDING else DIM) for i in range(len(w.labels))]
        parts += [(w.ring, DIM), (w.pegs, DIM)]
        return _fades(parts, w, rate_func=landing_rate(spin_time, total))

    @subscene
    def bonus_wheel(self):
        self._setup_wheel()
        duo = self.pill_of[CHOSEN]
        self.add(self.bonus, self.flapper)
        # as play_spin: the last spin_time of a regular spin, rising over its first
        # rise_share, then settle more as the flapper swings upright
        spin_time, settle, rise_share = 3.0, 0.3, 0.35   # was 4.0 (the user: shorter)
        f = spin_time / (spin_time + settle)
        self.whoosh_sfx(spin_time * rise_share)
        self.flapper.track(self.bonus)
        self.play(self.bonus.spin(LANDING, run_time=spin_time, full=REGULAR_SPIN,
                                  rise=self.wheel_rise, rise_share=rise_share,
                                  riders=[self.flapper],
                                  rate_func=squish_rate_func(linear, 0, f)),
                  duo.animate(rate_func=squish_rate_func(smooth, 0, f * rise_share))
                  .shift(self.duo_rise),
                  self._landed(spin_time, spin_time + settle),
                  run_time=spin_time + settle)
        for at in self.flapper.take_hits(min_top=-config.frame_y_radius):
            self.sfx(PEG[0], at=at, gain=PEG[1])
        self.flapper.untrack()

    # d : back the way they came: the wheel off the bottom, FAMOUS DUO to the middle, THING
    #     and WHAT ARE YOU DOING? back from the top and the bottom at full brightness (the user)
    @subscene
    def pills_back(self):
        duo = self.pill_of[CHOSEN]
        top, bottom = others = [self.pill_of[c] for c in PILLS if c != CHOSEN]
        # each back by the shift that took it away (b's OFF, c's duo_rise)
        moves = [duo.animate.shift(-self.duo_rise), top.animate.shift(DOWN * OFF),
                 bottom.animate.shift(UP * OFF)]
        self.whoosh_sfx(1.5)
        self.play(VGroup(self.bonus, self.flapper).animate.shift(DOWN * OFF), *moves,
                  _fades([(m, 1.0) for m in others], VGroup(*others)), run_time=1.5)
        self.remove(self.bonus, self.flapper)
        self.bonus = self.flapper = None

    # e : the pills off the left; Bonus Round Prizes in from the right (10t's sideways swap)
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
        # every label centred under its own band's bar (the user)
        ticks = VGroup(label(f"<${low // 1000}K").move_to([left + 0.5 * band_w, y, 0]),
                       *[label(f"${d // 1000}K").move_to([left + (slot(d) + 0.5) * band_w, y, 0])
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
        self.chart.shift(RIGHT * SIDE_OFF)

    @subscene
    def prizes(self):
        self._setup_prizes()
        leaving = VGroup(*self.pill_of.values())
        self.whoosh_sfx(1.5)
        self.play(leaving.animate.shift(LEFT * SIDE_OFF),
                  self.chart.animate.shift(LEFT * SIDE_OFF), run_time=1.5)
        self.remove(*leaving)
        self.pill_of = None

    # f : the chart off the bottom; the table down from the top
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
        self.faded = []                          # n: the Win Rate cells, faded part way

    @subscene
    def table(self):
        self._setup_table()
        self.whoosh_sfx(1.5)
        self.play(self.chart.animate.shift(DOWN * OFF), self.tbl.animate.shift(DOWN * OFF),
                  run_time=1.5)
        self.remove(self.chart)
        self.chart = self.hist = self.h_title = None

    # f-r : rows emphasised, the rest dimmed (10's `_emph_part`); None: every row back. From
    #       k the Win Rate cells are faded part way: DIM in a lit row, DIM x DIM in a dimmed one
    def _emph_anim(self, keep):
        targets = []
        for c, cs in self.cells.items():
            lit = keep is None or c in keep
            for m in cs:
                base = DIM if any(m is f for f in self.faded) else 1.0
                targets.append((m, base if lit else base * DIM))
        return _fades(targets, self.tbl)

    def _emph(self, keep, run_time):
        self.play(self._emph_anim(keep), run_time=run_time)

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
    def deemph_bottom(self):
        self._emph(None, run_time=0.5)

    @subscene
    def emph_expert(self):
        self._emph(EXPERT, run_time=0.5)

    @subscene
    def deemph_expert(self):
        self._emph(None, run_time=0.5)

    # n : the rows under 300 fade out; in one move, the five spread into the left half (the
    #     two-line name making room), re-sorted by Adjusted Odds as that column fades in,
    #     Win Rate recoloured over the five and fading part way (10s's move, 11i's fade)
    def _five_layout(self, rows):
        """The five at FIVE, in `rows`' order: {category: [name, puzzles, Win Rate, odds]},
        the four headers (bottoms level, Adjusted Odds on two lines) and the stripes; the
        Win Rate cells and header at DIM."""
        L = FIVE
        y = lambda k: L["row_y0"] - k * L["pitch"]
        win_c, odds_c = _colors(rows), _colors(rows, "odds")
        cells = {}
        for k, r in enumerate(rows):
            texts = (r["category"], f"{r['puzzles']:,}", _pct(r["pct"]), _odds(r["odds"]))
            fills = (WHITE, WHITE, win_c[r["category"]], odds_c[r["category"]])
            cells[r["category"]] = [crisp_text(t, font_size=L["cell"], color=c).move_to([x, y(k), 0])
                                    for t, c, x in zip(texts, fills, L["col_x"])]
            if r["category"] in NAME_LINES:      # on two lines (the user): a crisp_text a
                lines = NAME_LINES[r["category"]]   # line on baselines NAME_PITCH apart (11's)
                x0 = L["col_x"][0]
                cap = crisp_text("H", font_size=L["cell"]).height
                base0 = y(k) - cap / 2 + (len(lines) - 1) * NAME_PITCH / 2
                cells[r["category"]][0] = VGroup(*[
                    crisp_text(s, font_size=L["cell"], color=WHITE,
                               baseline_at=(x0, base0 - i * NAME_PITCH)).set_x(x0)
                    for i, s in enumerate(lines)])
            cells[r["category"]][WIN_COL].set_opacity(DIM)
        head = lambda *lines: crisp_paragraph(*lines, font_size=L["head"], color=WHITE,
                                              weight=BOLD, alignment="center")
        heads = [head(h) for h in HEADERS] + [head(*ODDS_HEAD)]
        for h, x in zip(heads, L["col_x"]):
            h.move_to([x, 0, 0]).align_to([0, L["head_bottom"], 0], DOWN)
        heads[WIN_COL].set_opacity(DIM)
        everything = [*heads, *[m for cs in cells.values() for m in cs]]
        left = min(m.get_left()[0] for m in everything) - FIVE_PAD
        right = max(m.get_right()[0] for m in everything) + FIVE_PAD
        assert right < TABLE_RIGHT, f"k's table reaches x {right:.2f}, into the charts"
        stripes = row_stripes([y(k) for k in range(len(rows))], left, right,
                              L["pitch"]).set_z_index(-1)
        fits(VGroup(*everything, stripes), "k's table")
        return cells, heads, stripes

    def _setup_common(self):
        kept = [r for r in CATS if r["puzzles"] >= COMMON]
        assert [r["category"] for r in kept] == [
            "PHRASE", "PLACE", "THING", "PERSON", "WHAT ARE YOU DOING?"]
        self.gone = [m for c, cs in self.cells.items()
                     if c not in {r["category"] for r in kept} for m in cs]
        ranked = sorted(kept, key=lambda r: -r["odds"])     # re-sorted (the script's)
        self.cells_to, self.heads_to, self.stripes_to = self._five_layout(ranked)

    @subscene
    def common(self):
        self._setup_common()
        self.quick_whoosh_sfx(0.5)               # the poof (03's `_poof`)
        self.play(FadeOut(VGroup(*self.gone)), run_time=0.5)
        self.remove(*self.gone)
        # every cell and header moves to its own (Win Rate recolouring and fading part way);
        # the odds column's are new and fade in
        new = VGroup(self.heads_to[-1], *[cs[-1] for cs in self.cells_to.values()])
        new.set_opacity(0)
        self.add(new)
        old = [*self.heads, *[m for c in self.cells_to for m in self.cells[c]]]
        to = [*self.heads_to[:-1], *[m for c in self.cells_to for m in self.cells_to[c][:-1]]]
        self.move_sfx(1.2)
        self.play(*[Transform(a, b) for a, b in zip(old, to)],
                  Transform(self.stripes, self.stripes_to),
                  new.animate(rate_func=squish_rate_func(smooth, 0.3, 1)).set_opacity(1),
                  run_time=1.2)
        # the targets in place of what morphed into them: a one-line name morphed into two
        # lines leaves doubled glyph outlines (it read bold)
        for a, b in zip([*old, self.stripes], [*to, self.stripes_to]):
            self.remove(a)
            self.add(b)
        self.stripes = self.stripes_to
        self.cells = dict(self.cells_to)
        self.heads = list(self.heads_to)
        self.tbl = VGroup(*self.heads, *[m for cs in self.cells.values() for m in cs],
                          self.stripes)
        self.faded = [cs[WIN_COL] for cs in self.cells.values()]
        self.gone = self.cells_to = self.heads_to = self.stripes_to = None

    # o : the Win Rate chart in the top right, the empty Category Use chart in the bottom
    #     right, in from the right (one element coming on: quick whoosh)
    def _chart(self, title, series, y, label_lines):
        """A line chart on the right (bpkfigures get_line_graph, WHITE ink as wordle 16's),
        y in %, its title over it (13's corner chart title); its lines and, with
        `label_lines`, an end label for each, not added."""
        plot = get_line_graph(series, YEARS["ends"], center=[CHART_X, y, 0], width=CHART_W,
                              height=CHART_H, y_min=0.0, y_max=CHART_Y_MAX,
                              x_tick_values=CHART_X_TICKS, line_stroke=4.0, ink_color=WHITE)
        # the % y-axis (the user): each tick's label rewritten with its %, read off its height
        geom = plot.plot_geom
        steps = [round((tick.get_y() - geom["shift"][1]) / CHART_H * CHART_Y_MAX)
                 for tick, _ in plot.y_ticks]
        for (tick, lab), v in zip(plot.y_ticks, steps):
            lab.become(crisp_text(f"{v}%", font_size=CHART_TEXT_SIZE, color=WHITE)
                       .next_to(tick, LEFT, buff=0.1))
        # the year labels at the video's chart text size too
        for (tick, lab), v in zip(plot.x_ticks, CHART_X_TICKS):
            lab.become(crisp_text(str(v), font_size=CHART_TEXT_SIZE, color=WHITE)
                       .next_to(tick, DOWN, buff=0.12))
        head = crisp_text(title, font_size=CHART_TITLE_SIZE, color=WHITE, weight=BOLD)
        head.next_to([CHART_X, y + CHART_H / 2, 0], UP, buff=TITLE_GAP)
        frame = VGroup(head, plot.x_axis, plot.y_axis, plot.x_ticks, plot.y_ticks)
        lines = {s["label"]: plot.lines[i] for i, s in enumerate(series)}
        labels = {}
        if label_lines:
            for s in series:
                end = line_point(geom, YEARS["ends"][-1], s["values"][-1])
                lab = crisp_paragraph(*NAME_LINES.get(s["label"], (s["label"],)),
                                      font_size=END_LABEL_SIZE, color=s["color"],
                                      alignment="left")
                labels[s["label"]] = lab.next_to(end, RIGHT, buff=END_GAP)
                lab.natural_y = lab.get_y()
        return frame, lines, labels

    def _setup_charts(self):
        table_right = self.stripes.get_right()[0]
        win =[{"label": "Win Rate", "color": WIN_LINE, "values": YEARS["win_rate"]}]
        self.win_frame, win_lines, _ = self._chart(CHART_TITLES[0], win, CHART_Y[0], False)
        self.win_line = win_lines["Win Rate"]
        use = [{"label": c, "color": USE_COLORS[c], "values": v} for c, v in YEARS["use"].items()]
        self.use_frame, self.use_lines, self.use_labels = self._chart(CHART_TITLES[1], use,
                                                                      CHART_Y[1], True)
        ys = spread_label_ys([(l.natural_y, l.height) for l in self.use_labels.values()], LINE_GAP)
        whole = VGroup(self.win_frame, self.win_line, self.use_frame,
                       *[l.copy().set_y(y) for l, y in zip(self.use_labels.values(), ys)])
        fits(whole, "l's charts")
        assert whole.get_left()[0] > table_right + 0.2, \
            (f"a chart (left {whole.get_left()[0]:.2f}) meets the table (right {table_right:.2f})")
        self.use_shown = []
        self.charts_in = VGroup(self.win_frame, self.win_line, self.use_frame).shift(RIGHT * OFF)

    @subscene
    def charts(self):
        self._setup_charts()
        self.quick_whoosh_sfx(1.0)
        self.play(self.charts_in.animate.shift(LEFT * OFF), run_time=1.0)
        self.remove(self.charts_in)
        self.add(self.win_frame, self.win_line, self.use_frame)
        self.charts_in = None

    # o-r : a row emphasised as its line is drawn with its end label (wordle 16's `_draw`:
    #       Create, the label fading in, labels already up sliding aside); p every row back
    #       and the other lines
    def _draw(self, keys):
        """The animations drawing `keys`' lines, their labels fading in, the labels already
        up moving to make room (spread_label_ys over the labels on screen)."""
        shown = self.use_shown + list(keys)
        ys = dict(zip(shown, spread_label_ys(
            [(self.use_labels[c].natural_y, self.use_labels[c].height) for c in shown], LINE_GAP)))
        for c in keys:
            self.use_labels[c].set_y(ys[c])
        moves = [self.use_labels[c].animate.set_y(ys[c]) for c in self.use_shown
                 if abs(self.use_labels[c].get_y() - ys[c]) > 1e-4]
        self.use_shown = shown
        return [*[Create(self.use_lines[c]) for c in keys],
                *[FadeIn(self.use_labels[c]) for c in keys], *moves]

    @subscene
    def emph_phrase(self):
        self.play(self._emph_anim(["PHRASE"]), *self._draw(["PHRASE"]), run_time=1.5)

    @subscene
    def emph_thing(self):
        self.play(self._emph_anim(["THING"]), *self._draw(["THING"]), run_time=1.5)

    @subscene
    def emph_wayd(self):
        self.play(self._emph_anim(["WHAT ARE YOU DOING?"]), *self._draw(["WHAT ARE YOU DOING?"]),
                  run_time=1.5)

    @subscene
    def deemph(self):
        rest = [c for c in self.use_lines if c not in self.use_shown]
        self.play(self._emph_anim(None), *self._draw(rest), run_time=1.5)
