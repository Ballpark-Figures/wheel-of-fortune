"""SCRATCH: the puzzle board, built up in stages.

  a empty — the empty board: 12, 14, 14, 12 green tiles in a gold pill frame

REUSE MAP
  board — assets/board.py `Board`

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
