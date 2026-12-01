from .aquarium import Aquarium
from .fireplace import Fireplace
from .matrix import Matrix
from .snake import Snake

# key, nerd-font icon, name, description, accent color, class
SCENES = [
    ("aquarium", "\U000f023a", "aquarium", "fish, jellies, the occasional shark", "#89dceb", Aquarium),
    ("fireplace", "\U000f0238", "fireplace", "cozy doom-fire with a clock", "#fab387", Fireplace),
    ("matrix", "\U000f0628", "matrix rain", "follow the white rabbit", "#a6e3a1", Matrix),
    ("snake", "\U000f150e", "snake", "the classic, with hjkl obviously", "#cba6f7", Snake),
]
