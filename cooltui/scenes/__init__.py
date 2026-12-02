from typing import NamedTuple

from .aquarium import Aquarium
from .bricks import Bricks
from .fireplace import Fireplace
from .matrix import Matrix
from .snake import Snake
from .typefall import Typefall


class Entry(NamedTuple):
    key: str
    icon: str        # nerd-font glyph
    name: str
    desc: str
    accent: str
    cls: type


# menu tabs, in order: (tab name, icon, accent, entries)
TABS = [
    ("chill", "\U000f04b9", "#89dceb", [
        Entry("aquarium", "\U000f023a", "aquarium", "fish, jellies, the occasional shark", "#89dceb", Aquarium),
        Entry("fireplace", "\U000f0238", "fireplace", "cozy doom-fire with a clock", "#fab387", Fireplace),
        Entry("matrix", "\U000f0628", "matrix rain", "follow the white rabbit", "#a6e3a1", Matrix),
    ]),
    ("games", "\U000f0297", "#cba6f7", [
        Entry("snake", "\U000f150e", "snake", "the classic, with hjkl obviously", "#cba6f7", Snake),
        Entry("bricks", "\U000f07fe", "bricks", "bounce a ball, smash a wall", "#f9e2af", Bricks),
        Entry("typefall", "\U000f030c", "typefall", "words fall, you type them away", "#f5c2e7", Typefall),
    ]),
]

SCENES = [e for _, _, _, entries in TABS for e in entries]
