"""The puzzle board: four rows of tiles (12, 14, 14, 12) on a filled gold pill shape.

Each tile is green with a black border; the thin gaps between the borders show light
green. The 12-tile rows sit centred over the 14-tile rows, so their tiles line up with
the middle twelve columns.
"""
from itertools import combinations

from manim import *
from bpkfigures.style import LIGHT_BLUE, crisp_text
from config import BOARD_GREEN, BOARD_SLIVER, BOARD_GOLD

ROWS = (12, 14, 14, 12)
TILE_W = 0.78
TILE_H = 0.98
TILE_GAP = 0.1              # the light green between neighbouring tiles' borders
TILE_STROKE = 6             # each tile's black border
OUTLINE_STROKE = 20         # the thick black band round the whole tile region
INNER_STROKE = 6            # a blue line down the middle of it: black, blue, black
INNER_COLOR = LIGHT_BLUE
FRAME_HEIGHT = 5.8          # the frame's height; its ends are half-circles
FRAME_WIDTH = 14.2
FRAME_STROKE = 10           # the frame's gold border
FRAME_FILL = LIGHT_BLUE     # inside it: the blue of the blue box, pointer and lit tile
                            # (the user's call, 2026-11-04)


# A puzzle's rows, by its number of lines: short puzzles keep to the long middle rows.
PUZZLE_ROWS = {1: (1,), 2: (1, 2), 3: (0, 1, 2), 4: (0, 1, 2, 3)}
MARK_FONT_SIZE = 40         # punctuation shown on its white tile
LETTER_FONT_SIZE = 58       # a revealed letter, a little smaller than the tile, as on the
                            # show (O is 0.55 wide at this size, in a 0.78 tile)
NARROWED = {"W": 0.64,      # letters too wide for a tile at this size, compressed
            "M": 0.58}      # horizontally to this width (W is 0.80, M 0.645; the user's
                            # calls, M 2026-11-05: "a little", 90%)


def layout(phrase):
    """Where `phrase` goes on the board: a list of (row, col, char), col in the
    14-column grid, one entry per non-space character.

    The phrase is split between words over as many lines as fit (at most 4), then as
    evenly as possible: the split whose longest line is shortest, ties going to the
    one whose line lengths are closest together. The lines form a left-aligned block,
    placed so the longest line is centred (one spot right of centre if its length is
    odd); a line in a 12-tile row must stay within that row's tiles.
    A "\n" in `phrase` fixes the lines instead ("WHEEL OF\nFORTUNE"), placed the same way.
    """
    widest = max(ROWS)
    if "\n" in phrase:
        lines = [" ".join(l.split()) for l in phrase.upper().split("\n")]
        rows = PUZZLE_ROWS[len(lines)]
        start = -(-(widest - max(len(l) for l in lines)) // 2)
        if not all(_fits(r, start, len(l)) for r, l in zip(rows, lines)):
            raise ValueError(f"{phrase!r} does not fit on the board")
        return [(r, start + i, ch) for r, line in zip(rows, lines)
                for i, ch in enumerate(line) if ch != " "]
    words = phrase.upper().split()
    for n in range(min(4, len(words)), 0, -1):
        rows = PUZZLE_ROWS[n]
        best = None
        for cuts in combinations(range(1, len(words)), n - 1):
            bounds = (0, *cuts, len(words))
            lines = [" ".join(words[a:b]) for a, b in zip(bounds, bounds[1:])]
            longest = max(len(l) for l in lines)
            start = -(-(widest - longest) // 2)        # ceil: odd lengths sit right
            if not all(_fits(r, start, len(l)) for r, l in zip(rows, lines)):
                continue
            mean = sum(len(l) for l in lines) / n
            score = (longest, sum((len(l) - mean) ** 2 for l in lines))
            if best is None or score < best[0]:
                best = (score, lines, start)
        if best:
            _, lines, start = best
            return [(r, start + i, ch) for r, line in zip(rows, lines)
                    for i, ch in enumerate(line) if ch != " "]
    raise ValueError(f"{phrase!r} does not fit on the board")


def _fits(row, start, length):
    first = (max(ROWS) - ROWS[row]) // 2
    return start >= first and start + length <= first + ROWS[row]


class Board(VGroup):
    """Role handles: `.frame`, `.slivers`, `.outline` (black), `.inner` (the blue down its middle), and `.tiles` (a VGroup per row, left to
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
        # (each row's span reaches the OUTSIDE of its tiles' borders, so it meets the
        # black band with no gap between two tiles)
        over = TILE_STROKE / 100
        for r, row in enumerate(self.tiles):
            self.slivers.add(Rectangle(width=row.width + over, height=TILE_H + over,
                                       stroke_width=0, fill_color=BOARD_SLIVER,
                                       fill_opacity=1)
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
                                      corner_radius=FRAME_HEIGHT / 2,
                                      stroke_color=BOARD_GOLD, stroke_width=FRAME_STROKE,
                                      fill_color=FRAME_FILL, fill_opacity=1)
        # the black band against the tiles' borders, with the blue line set so the black
        # inside it (the tiles' outer borders included) matches the black outside it
        # (a stroke of width k is k/100 across)
        edge = TILE_STROKE / 200                       # the tiles' borders' outside
        seam = 0.02                 # the band reaches this far over the tiles' borders,
                                    # so no hairline shows where the two edges meet
        self.outline = self._outline(edge + OUTLINE_STROKE / 200 - seam / 2, BLACK,
                                     OUTLINE_STROKE + seam * 100)
        black = (OUTLINE_STROKE - INNER_STROKE + TILE_STROKE / 2) / 2   # each side's
        self.inner = self._outline(edge + (black - TILE_STROKE / 2) / 100
                                   + INNER_STROKE / 200, INNER_COLOR, INNER_STROKE)
        self.add(self.frame, self.slivers, self.tiles, self.outline, self.inner)

    def _outline(self, d, color, width):
        """A line round the outer edge of the tiles, its centre `d` outside their
        outline: a stepped shape, wider through the 14-tile rows. Assumes ROWS is
        narrow, wide, wide, narrow."""
        top, wide1, wide2, bottom = self.tiles
        a, b = top.get_right()[0], wide1.get_right()[0]
        y_top, y_bot = top.get_top()[1], bottom.get_bottom()[1]
        y1, y2 = wide1.get_top()[1], wide2.get_bottom()[1]
        corners = [(-a, y_top), (a, y_top), (a, y1), (b, y1), (b, y2), (a, y2),
                   (a, y_bot), (-a, y_bot), (-a, y2), (-b, y2), (-b, y1), (-a, y1)]
        # each corner moves out along both its edges' outward normals (the path runs
        # clockwise, so outward is to its left)
        pts = [np.array([x, y, 0.0]) for x, y in corners]
        out = []
        for i, v in enumerate(pts):
            n = 0
            for e in (v - pts[i - 1], pts[(i + 1) % len(pts)] - v):
                e = e / np.linalg.norm(e)
                n = n + np.array([-e[1], e[0], 0.0])
            out.append(v + d * n)
        line = Polygon(*out, stroke_color=color, stroke_width=width, fill_opacity=0)
        line.joint_type = LineJointType.MITER
        return line

    def tile(self, row, col):
        return self.tiles[row][col - self._cols[row]]

    def show_puzzle(self, phrase):
        """Turn `phrase`'s tiles white (letters hidden), with any punctuation shown on
        its tile. Returns the VGroup of punctuation marks, also kept as `.marks`; the
        hidden letters wait in `.letters`, for reveal()."""
        self.puzzle = layout(phrase)
        self.marks = VGroup()
        self.letters = {}
        for row, col, ch in self.puzzle:
            t = self.tile(row, col)
            t.set_fill(WHITE, opacity=1)
            if ch.isalnum():
                self.letters[row, col] = self._glyph(ch, t, LETTER_FONT_SIZE).set_opacity(0)
            else:
                self.marks.add(self._glyph(ch, t, MARK_FONT_SIZE))
        self.add(self.marks, *self.letters.values())
        self._reveals = 0
        self._shown = set()
        return self.marks

    def show_letters(self, letters):
        """Show every tile of each of `letters` at once, with no animation: a board that
        starts partly filled in (06k). They count as shown, so reveal_rest() skips them;
        reveal()'s left/right alternation is not advanced."""
        letters = set(letters.upper())
        for r, c, ch in self.puzzle:
            if ch in letters:
                self.letters[r, c].set_opacity(1)
                self._shown.add((r, c))
        return self

    def words(self):
        """The puzzle's words, each a list of (row, col): runs of tiles in a row.
        Promoted from scene 03's `_words` when scene 05 needed it (03 keeps its copy)."""
        out = []
        for row, col, ch in self.puzzle:
            if out and out[-1][-1][0] == row and out[-1][-1][1] == col - 1:
                out[-1].append((row, col))
            else:
                out.append([(row, col)])
        return out

    def tint(self, cells, color, run_time):
        """The animation of the tiles at `cells` turning `color`, played on the board
        itself, so its tiles stay its own. Promoted from scene 03's `_tint` (03 keeps
        its copy)."""
        tiles = [self.tile(r, c) for r, c in cells]
        start = [t.get_fill_color() for t in tiles]

        def step(_, a):
            for t, c0 in zip(tiles, start):
                t.set_fill(interpolate_color(c0, color, a))
        return UpdateFromAlphaFunc(self, step, run_time=run_time)

    @staticmethod
    def _glyph(ch, tile, font_size):
        """`ch` on `tile`, set on the baseline a capital centred on the tile would use,
        so letters sit centred and an apostrophe high, a period low, as in type."""
        cap = crisp_text("H", font_size=font_size, weight=BOLD).height
        base = (tile.get_x(), tile.get_y() - cap / 2)
        glyph = crisp_text(ch, font_size=font_size, color=BLACK, weight=BOLD,
                           baseline_at=base)
        if ch in NARROWED and glyph.width > NARROWED[ch]:
            glyph.stretch_to_fit_width(NARROWED[ch])
        return glyph

    def reveal(self, letter, run_time=None, *, step=None, delay=None, tail=0.0):
        """The animation for `letter` being called: its tiles light up blue one at a
        time, then each turns back to white showing the letter. Successive calls
        alternate direction, the first left to right (by column, top row first).

        On the default timetable, tile k lights at k * REVEAL_STEP seconds and shows
        its letter REVEAL_DELAY after that; `run_time` scales the whole timetable.
        `step` and `delay` set the two in seconds instead (the run time follows), e.g.
        step == delay with the calls played back to back lights every tile of every
        call at the same interval. `tail`: seconds of stillness added after the last
        letter shows, so the reveal can share a play with something that outlasts it
        (scoreboard.money_flights).
        """
        letter = letter.upper()
        spots = sorted(((c, r) for r, c, ch in self.puzzle if ch == letter))
        if self._reveals % 2:
            spots.reverse()
        self._reveals += 1
        self._shown.update((r, c) for c, r in spots)
        cells = [(self.tile(r, c), self.letters[r, c]) for c, r in spots]
        return _Reveal(cells, run_time, step=step, delay=delay, owner=self, tail=tail)

    def reveal_letters(self, letters, run_time=None, *, step=None, delay=None):
        """The animation for several letters shown together (15c's "all letter
        appearances from left to right"): every tile of `letters`, in board order (top row
        first, left to right), lighting and showing on reveal()'s timetable. It does not
        advance reveal()'s left/right alternation."""
        letters = set(letters.upper())
        spots = sorted((r, c) for r, c, ch in self.puzzle if ch in letters)
        self._shown.update(spots)
        cells = [(self.tile(r, c), self.letters[r, c]) for r, c in spots]
        return _Reveal(cells, run_time, step=step, delay=delay, owner=self)

    def reveal_rest(self, run_time=None, *, lit=True, step=None, delay=None):
        """The animation for the puzzle being solved: every letter not yet shown, left to
        right (by column, top row first), each lighting and showing as in reveal(), or
        with lit=False simply showing, one after another (no blue)."""
        spots = sorted((c, r) for r, c in self.letters if (r, c) not in self._shown)
        self._shown.update((r, c) for c, r in spots)
        cells = [(self.tile(r, c), self.letters[r, c]) for c, r in spots]
        self._rest = [(r, c) for c, r in spots]
        if not lit:
            delay = 0.0 if step is not None else None
        return _Reveal(cells, run_time, step=step, delay=delay, lit=lit, owner=self)


    def undo_rest(self):
        """Hide again, at once, the letters the last reveal_rest() showed: the board as
        it stood before the solve."""
        for rc in getattr(self, "_rest", []):
            self.letters[rc].set_opacity(0)
            self._shown.discard(rc)
        self._rest = []
        return self


# A letter's reveal: each tile lights REVEAL_STEP after the last, and shows its letter
# REVEAL_DELAY after it lights.
REVEAL_STEP = 1.0
REVEAL_DELAY = 1.5
LIT_COLOR = LIGHT_BLUE


class _Reveal(Animation):
    """Tiles lighting and showing their letters on a timetable (Board.reveal).

    Its mobject is the whole Board (`owner`), and it sets the tiles itself. The Board,
    not a group of its tiles: playing a group of a Board's parts makes the scene pull them
    out of the Board, and playing a stand-in instead leaves the tiles out of what the
    renderer redraws each frame (manim redraws only an animation's mobjects and what
    follows them), so every letter would appear at once at the end of the play."""

    def __init__(self, cells, run_time=None, *, step=None, delay=None, lit=True,
                 owner, tail=0.0):
        self.cells, self.lit = cells, lit
        n = len(cells)
        self.step = REVEAL_STEP if step is None else step
        self.delay = (REVEAL_DELAY if lit else 0.0) if delay is None else delay
        self.total = max((n - 1) * self.step + self.delay, self.step) if n else self.step
        self.total += tail
        if run_time is None:
            run_time = self.total
        super().__init__(owner, run_time=run_time, rate_func=linear)
        # when each tile lights, in seconds from the start (for a sound per tile)
        self.light_times = [k * self.step * run_time / self.total for k in range(n)]
        # ...and when each shows its letter
        self.show_times = [(k * self.step + self.delay) * run_time / self.total
                           for k in range(n)]

    def interpolate_mobject(self, alpha):
        t = alpha * self.total
        for k, (tile, glyph) in enumerate(self.cells):
            lit = k * self.step
            shown = t >= lit + self.delay - 1e-9
            blue = self.lit and lit <= t and not shown
            tile.set_fill(LIT_COLOR if blue else WHITE, opacity=1)
            glyph.set_opacity(1 if shown else 0)
