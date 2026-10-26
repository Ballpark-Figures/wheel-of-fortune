from bpkfigures.scene import *

# The wheel's outer ring and the pegs on it.
WHEEL_SILVER = "#D8D8D8"       # silver wedges (PRIZE, the $5,000 Top Dollar): lighter
RING_SILVER = "#C0C0C0"        # the ring round the wheel
PEG_GRAY = "#3A3A3A"
HUB_TEAL = "#127070"        # the wheel's centre
WHEEL_PINK = "#FF7EB6"      # the light palette has no pink; this matches its brightness
TD_MAGENTA = "#B5429E"      # the $3,500 Top Dollar, sampled from a photo of the S44 wheel


# The puzzle board.
BOARD_GREEN = "#2E8B4A"        # an empty tile
BOARD_SLIVER = "#8FD9A0"       # the light green between the tiles' black borders
BOARD_GOLD = "#F2C230"         # the pill-shaped frame round the board


class WheelOfFortuneScene(BpkScene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        super().construct()
