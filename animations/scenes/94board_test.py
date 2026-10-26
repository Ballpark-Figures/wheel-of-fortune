"""SCRATCH: the puzzle board, built up in stages.

  a empty  — the empty board: 12, 14, 14, 12 green tiles in a gold pill frame
  b phrase — a phrase's tiles turned white, punctuation shown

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
