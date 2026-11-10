"""The bonus round's letter box (scene 15): a rounded navy box with a white border holding a
dash per letter to pick, consonants then a space then the vowel, each dash and letter in the
light palette, LIGHT_BLUE a consonant and LIGHT_RED a vowel (the user's, 2026-11-10: the
tier list's ink is too dark on navy).

A class has to live in a module, not a scene file, for the snapshot cache to pickle it.
"""
from manim import *
from bpkfigures.style import BG_COLOR, LIGHT_BLUE, LIGHT_RED, crisp_text

CONS_COLOR, VOWEL_COLOR = LIGHT_BLUE, LIGHT_RED
BOX_LETTER_SIZE = 56                     # scoreboard's BUBBLE_FONT_SIZE
SLOT_PITCH = 0.62                        # letter to letter
GROUP_GAP = 0.55                         # the space before the vowel
DASH_W, DASH_STROKE = 0.36, 8           # a dash, at the letters' mid-height (the user:
                                         # dashes, not underscores)
BOX_PAD_X, BOX_H = 0.45, 1.05
BOX_CORNER = 0.18
BOX_STROKE = (WHITE, 5)


class LetterBox(VGroup):
    """`n_cons` consonant slots, a space, `n_vowel` vowel slots, in a rounded box. Each slot
    holds a dash (`.dashes[k]`) until a letter replaces it (`.letters[k]`, None while empty).
    `.frame` is the box."""

    def __init__(self, n_cons, n_vowel, **kwargs):
        super().__init__(**kwargs)
        self.colors = [CONS_COLOR] * n_cons + [VOWEL_COLOR] * n_vowel
        xs = [k * SLOT_PITCH for k in range(n_cons)]
        xs += [xs[-1] + SLOT_PITCH + GROUP_GAP + k * SLOT_PITCH for k in range(n_vowel)]
        self.xs = [x - (xs[0] + xs[-1]) / 2 for x in xs]
        cap = crisp_text("H", font_size=BOX_LETTER_SIZE, weight=BOLD).height
        self.base_y = -cap / 2           # the letters' baseline, from the box's centre
        y = 0.0                          # the middle of a capital, centred on the box
        self.dashes = VGroup(*[Line([x - DASH_W / 2, y, 0], [x + DASH_W / 2, y, 0],
                                    stroke_color=c, stroke_width=DASH_STROKE)
                               for x, c in zip(self.xs, self.colors)])
        width = self.xs[-1] - self.xs[0] + DASH_W + 2 * BOX_PAD_X
        self.frame = RoundedRectangle(width=width, height=BOX_H, corner_radius=BOX_CORNER,
                                      stroke_color=BOX_STROKE[0], stroke_width=BOX_STROKE[1],
                                      fill_color=BG_COLOR, fill_opacity=1)
        self.letters = [None] * len(self.xs)
        self.add(self.frame, self.dashes)

    def letter(self, k, ch):
        """A letter for slot `k`, in its place on the box as it stands now (not added)."""
        x0, y0 = self.frame.get_center()[:2]
        return crisp_text(ch, font_size=BOX_LETTER_SIZE, color=self.colors[k], weight=BOLD,
                          baseline_at=(x0 + self.xs[k], y0 + self.base_y))
