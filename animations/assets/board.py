"""The puzzle board: four rows of tiles (12, 14, 14, 12) on a filled gold pill shape.

Each tile is green with a black border; the thin gaps between the borders show light
green. The 12-tile rows sit centred over the 14-tile rows, so their tiles line up with
the middle twelve columns.
"""
from manim import *
from config import BOARD_GREEN, BOARD_SLIVER, BOARD_GOLD

ROWS = (12, 14, 14, 12)
TILE_W = 0.78
TILE_H = 0.98
TILE_GAP = 0.06             # the light green between neighbouring tiles' borders
TILE_STROKE = 3             # each tile's black border
OUTLINE_STROKE = 14         # the thick black line round the whole tile region
FRAME_HEIGHT = 5.2          # the frame's height; its ends are half-circles
FRAME_WIDTH = 13.2


class Board(VGroup):
    """Role handles: `.frame`, `.slivers`, `.outline`, and `.tiles` (a VGroup per row, left to
    right), plus `.tile(row, col)` with col counted in the 14-column grid (so the
    12-tile rows run from column 1 to 12)."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        pitch_x, pitch_y = TILE_W + TILE_GAP, TILE_H + TILE_GAP
        widest = max(ROWS)
        self.tiles = VGroup()
        self._cols = []
        for r, n in enumerate(ROWS):
            first = (widest - n) // 2
            y = (len(ROWS) - 1) / 2 * pitch_y - r * pitch_y
            row = VGroup(*[
                Rectangle(width=TILE_W, height=TILE_H, stroke_color=BLACK,
                          stroke_width=TILE_STROKE, fill_color=BOARD_GREEN,
                          fill_opacity=1)
                .move_to([(first + c - (widest - 1) / 2) * pitch_x, y, 0])
                for c in range(n)])
            self.tiles.add(row)
            self._cols.append(first)

        # light green behind the tiles: each row's span, and between two rows, the
        # span they share, so the green shows only BETWEEN borders
        self.slivers = VGroup()
        for r, row in enumerate(self.tiles):
            self.slivers.add(Rectangle(width=row.width, height=TILE_H, stroke_width=0,
                                       fill_color=BOARD_SLIVER, fill_opacity=1)
                             .move_to(row))
            if r + 1 < len(self.tiles):
                below = self.tiles[r + 1]
                narrow = row if row.width < below.width else below
                self.slivers.add(Rectangle(width=narrow.width, height=TILE_GAP,
                                           stroke_width=0, fill_color=BOARD_SLIVER,
                                           fill_opacity=1)
                                 .move_to([narrow.get_x(),
                                           (row.get_bottom()[1] + below.get_top()[1]) / 2,
                                           0]))

        self.frame = RoundedRectangle(width=FRAME_WIDTH, height=FRAME_HEIGHT,
                                      corner_radius=FRAME_HEIGHT / 2, stroke_width=0,
                                      fill_color=BOARD_GOLD, fill_opacity=1)
        self.outline = self._outline()
        self.add(self.frame, self.slivers, self.tiles, self.outline)

    def _outline(self):
        """The thick black line round the outer edge of the tiles: a stepped shape,
        wider through the 14-tile rows, set outward so that its inner edge just meets
        the tiles' own borders. Assumes ROWS is narrow, wide, wide, narrow."""
        top, wide1, wide2, bottom = self.tiles
        a, b = top.get_right()[0], wide1.get_right()[0]
        y_top, y_bot = top.get_top()[1], bottom.get_bottom()[1]
        y1, y2 = wide1.get_top()[1], wide2.get_bottom()[1]
        corners = [(-a, y_top), (a, y_top), (a, y1), (b, y1), (b, y2), (a, y2),
                   (a, y_bot), (-a, y_bot), (-a, y2), (-b, y2), (-b, y1), (-a, y1)]
        # each corner moves out along both its edges' outward normals (the path runs
        # clockwise, so outward is to its left); a stroke of width k is k/100 across
        d = (OUTLINE_STROKE + TILE_STROKE) / 200
        pts = [np.array([x, y, 0.0]) for x, y in corners]
        out = []
        for i, v in enumerate(pts):
            n = 0
            for e in (v - pts[i - 1], pts[(i + 1) % len(pts)] - v):
                e = e / np.linalg.norm(e)
                n = n + np.array([-e[1], e[0], 0.0])
            out.append(v + d * n)
        line = Polygon(*out, stroke_color=BLACK, stroke_width=OUTLINE_STROKE,
                       fill_opacity=0)
        line.joint_type = LineJointType.MITER
        return line

    def tile(self, row, col):
        return self.tiles[row][col - self._cols[row]]
