import math

from .. import scores
from ..term import lerp
from ..theme import T
from .base import Scene

# (score key, icon, name, accent role, how to show it)
GAMES = [
    ("snake", "\U000f150e", "snake", "green", "{} food"),
    ("bricks", "\U000f07fe", "bricks", "yellow", "{} pts"),
    ("typefall", "\U000f030c", "typefall", "pink", "{} pts"),
    ("2048", "\U000f0b3a", "2048", "peach", "{} pts"),
    ("mines", "\U000f0dda", "mines", "red", "{}s fastest"),
    ("rooftop", "\U000f011b", "rooftop", "mauve", "{} m"),
]


class HighScores(Scene):
    def __init__(self):
        super().__init__()
        self.best = {key: scores.load(key) for key, *_ in GAMES}

    def draw(self, buf):
        w, h, t = self.w, self.h, self.t
        for y in range(h):
            buf.fill(0, y, w, 1, lerp(T.crust, T.base, y / max(1, h - 1)))
        bw, bh = min(w - 4, 46), len(GAMES) * 2 + 3
        bx, by = (w - bw) // 2, max(1, (h - bh) // 2)
        buf.box(bx, by, bw, bh, T.surface1, bg=T.mantle, title="\U000f0b3d high scores")
        for i, (key, icon, name, accent, fmt) in enumerate(GAMES):
            y = by + 2 + i * 2
            col = T[accent]
            best = self.best[key]
            buf.put(bx + 3, y, icon, col)
            buf.put(bx + 6, y, name, T.text, bold=True)
            if best:
                label = fmt.format(best)
                shine = (math.sin(t * 2 - i * 0.6) + 1) / 2
                buf.put(bx + bw - 3 - len(label), y, label, lerp(col, T.text, shine * 0.4), bold=True)
            else:
                buf.put(bx + bw - 3 - 7, y, "not yet", T.overlay)
        hint = "q back"
        buf.put((w - len(hint)) // 2, min(h - 1, by + bh + 1), hint, T.overlay)
