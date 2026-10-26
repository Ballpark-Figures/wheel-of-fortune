"""SCRATCH: the puzzle board, built up in stages.

  a empty  — the empty board: 12, 14, 14, 12 green tiles in a gold pill frame
  b phrase — a phrase's tiles turned white, punctuation shown
  c reveal — L is called, then A: each lights up blue tile by tile, then shows

REUSE MAP
  board — assets/board.py `Board`; a phrase's tiles from `Board.show_puzzle` (layout())

Render:  render 94a
"""
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent.parent.parent))

from config import *
from assets.board import Board


class BoardTest(WheelOfFortuneScene):

    def setup_scene(self):
        # the puzzle the reveal (c) starts from; the stills ignore it
        self.board = Board()
        self.board.show_puzzle("IT'S A SMALL WORLD AFTER ALL")
        self.add(self.board)

    # a : the empty board
    @still
    def empty(self):
        self.add(Board())

    # b : a phrase on the board, letters hidden
    @still
    def phrase(self):
        board = Board()
        board.show_puzzle("IT'S A SMALL WORLD AFTER ALL")
        self.add(board)


    # c : two letters called, in alternating directions
    @subscene
    def reveal(self):
        for letter in ("L", "A"):
            reveal = self.board.reveal(letter)
            for t in reveal.light_times:          # a note as each tile lights
                self.sfx("glock", at=t)
            for t in reveal.show_times:           # a soft thud as each shows its letter
                self.sfx("thud", at=t, gain=-18)
            self.play(reveal)
