"""Loose puzzle tiles and what is built from them: a word's tiles on their own, a letter
with its %, and a pie whose legend shows its words as tiles.

Promoted from scenes/03first_guess.py (`_tiles`, `_cell`, `_legend_label`, `_pie`,
`_fits`) when scene 04 needed the same things, values unchanged. The legend's label maker
lives here, not in a scene file, so it pickles: a pie keeps it (for resize_sectors), and a
class from a scene file would stop every snapshot.
"""
from manim import *
from bpkfigures.style import crisp_text
from bpkfigures.pie_chart import get_pie_chart
from config import BOARD_SLIVER

from assets.board import Board, TILE_W, TILE_H, TILE_GAP, TILE_STROKE, MARK_FONT_SIZE, \
    LETTER_FONT_SIZE

FIT_MARGIN = 0.12              # how close to the frame's edge anything may come
SLIVER_MARGIN = TILE_GAP - TILE_STROKE / 200   # the light green shown round the tiles
                                               # is as wide as between them
PCT_BUFF = 0.15                # a % this far right of its tile
LEGEND_TILE = 0.4              # a legend word's tile scale
LEGEND_SIZE = 26
LEGEND_GAP = 0.62


def pct(v):
    return f"{v:.0f}%"


def fits(mob, what):
    """Raise if `mob` reaches past the frame's edge, less FIT_MARGIN."""
    x, y = config.frame_x_radius - FIT_MARGIN, config.frame_y_radius - FIT_MARGIN
    l, r = mob.get_left()[0], mob.get_right()[0]
    b, t = mob.get_bottom()[1], mob.get_top()[1]
    if l < -x or r > x or b < -y or t > y:
        raise ValueError(f"{what} does not fit the frame: x {l:.2f}..{r:.2f}, "
                         f"y {b:.2f}..{t:.2f}")
    return mob


def tiles(text, scale):
    """A word's tiles on their own, as on a puzzle: white with a black border, `_` a
    blank, a letter or mark shown on its tile, with the board's light green between and
    around them. `.cells` are the tiles (each a VGroup of tile and glyph)."""
    cells = VGroup()
    for i, ch in enumerate(text):
        t = Rectangle(width=TILE_W, height=TILE_H, stroke_color=BLACK,
                      stroke_width=TILE_STROKE, fill_color=WHITE, fill_opacity=1)
        t.move_to(RIGHT * i * (TILE_W + TILE_GAP))
        cell = VGroup(t)
        if ch != "_":
            cell.add(Board._glyph(ch, t, LETTER_FONT_SIZE if ch.isalnum() else MARK_FONT_SIZE))
        cells.add(cell)
    back = Rectangle(width=cells.width + 2 * SLIVER_MARGIN,     # as far out as above
                     height=TILE_H + 2 * SLIVER_MARGIN, fill_color=BOARD_SLIVER,
                     fill_opacity=1, stroke_width=0).move_to(cells)
    g = VGroup(back, cells)
    g.cells, g.back = cells, back
    return g.scale(scale, scale_stroke=True)


def cell(letter, p, scale, size):
    """A letter's (or word's) tiles and its %, the % to the tiles' right."""
    tile = tiles(letter, scale)
    t = crisp_text(p, font_size=size, color=WHITE).next_to(tile, RIGHT, buff=PCT_BUFF)
    g = VGroup(tile, t)
    g.tile, g.pct = tile, t
    return g


class LegendLabel:
    """pie_chart's label_factory: a word as puzzle tiles and its % ("Other" as text)."""

    def __init__(self, scale, size):
        self.scale, self.size = scale, size

    def __call__(self, name, p):
        if name == "Other":
            word = crisp_text("Other", font_size=self.size, color=WHITE)
        else:
            word = tiles(name, self.scale)
        return VGroup(word, crisp_text(p, font_size=self.size, color=WHITE)
                      .next_to(word, RIGHT, buff=PCT_BUFF))


def legend_pie(names, values, colors, region_x, y, radius, *, side="right", scale=LEGEND_TILE,
               size=LEGEND_SIZE, gap=LEGEND_GAP, what="pie"):
    """A pie with its legend on `side`, the two together centred on `region_x`, checked to
    fit the frame. (A PieChart redraws round its own centre, so it is built where it goes:
    once to measure, then at the place.)"""
    kw = dict(colors=colors, labels=names, radius=radius, label_mode="legend",
              legend_side=side, legend_gap=gap, label_factory=LegendLabel(scale, size))
    probe = get_pie_chart(values, center=[0, y, 0], **kw)
    dx = region_x - probe.get_center()[0]
    return fits(get_pie_chart(values, center=[dx, y, 0], **kw), what)
