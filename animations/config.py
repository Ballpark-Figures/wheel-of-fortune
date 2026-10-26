from bpkfigures.scene import *

# The wheel's outer ring and the pegs on it.
WHEEL_SILVER = "#C0C0C0"
PEG_GRAY = "#3A3A3A"
HUB_TEAL = "#127070"        # the wheel's centre
WHEEL_PINK = "#FF7EB6"      # the light palette has no pink; this matches its brightness
PRIZE_GOLD = "#FFB800"      # the prize wedge: brighter than ACCENT_GOLD


class WheelOfFortuneScene(BpkScene):
    def construct(self):
        self.camera.background_color = BG_COLOR
        super().construct()
