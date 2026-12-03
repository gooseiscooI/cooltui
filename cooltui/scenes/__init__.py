from typing import NamedTuple

from .aquarium import Aquarium
from .bricks import Bricks
from .fireplace import Fireplace
from .g2048 import G2048
from .highscores import HighScores
from .lavalamp import LavaLamp
from .life import Life
from .matrix import Matrix
from .mines import Mines
from .rain import Rain
from .rooftop import Rooftop
from .settings_page import SettingsPage
from .snake import Snake
from .standby import Standby
from .typefall import Typefall
from .warp import Warp


class Entry(NamedTuple):
    key: str
    icon: str        # nerd-font glyph
    name: str
    desc: str
    accent: str      # theme role, see cooltui/theme.py
    cls: type


# menu tabs, in order: (tab name, icon, accent role, entries)
TABS = [
    ("chill", "\U000f04b9", "sky", [
        Entry("standby", "\U000f0904", "standby", "cycles all the chill stuff, any key exits", "lavender", Standby),
        Entry("aquarium", "\U000f023a", "aquarium", "fish, jellies, the occasional shark", "sky", Aquarium),
        Entry("fireplace", "\U000f0238", "fireplace", "cozy doom-fire with a clock", "peach", Fireplace),
        Entry("rain", "\U000f0597", "rain", "rainy night through a window", "blue", Rain),
        Entry("lavalamp", "\U000f06e8", "lava lamp", "blobs. thats it. blobs", "pink", LavaLamp),
        Entry("warp", "\U000f04ce", "warp", "starfield at warp speed", "lavender", Warp),
        Entry("life", "\U000f0d9c", "game of life", "conway's cellular automaton", "green", Life),
        Entry("matrix", "\U000f0628", "matrix rain", "follow the white rabbit", "green", Matrix),
    ]),
    ("games", "\U000f0297", "mauve", [
        Entry("snake", "\U000f150e", "snake", "the classic, with hjkl obviously", "green", Snake),
        Entry("bricks", "\U000f07fe", "bricks", "bounce a ball, smash a wall", "yellow", Bricks),
        Entry("typefall", "\U000f030c", "typefall", "words fall, you type them away", "pink", Typefall),
        Entry("2048", "\U000f0b3a", "2048", "slide tiles, merge numbers", "peach", G2048),
        Entry("mines", "\U000f0dda", "mines", "minesweeper, first dig is always safe", "red", Mines),
        Entry("rooftop", "\U000f011b", "rooftop", "cat parkour across the city at night", "mauve", Rooftop),
    ]),
    ("extras", "\U000f0493", "peach", [
        Entry("scores", "\U000f0b3d", "high scores", "ur best runs", "yellow", HighScores),
        Entry("settings", "\U000f0493", "settings", "themes, standby timer, fades", "peach", SettingsPage),
    ]),
]

SCENES = [e for _, _, _, entries in TABS for e in entries]
