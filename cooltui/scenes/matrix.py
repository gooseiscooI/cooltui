import random

from ..term import hexc, lerp
from .base import Scene

# single-width chars only (katakana are double-width and would break the columns)
GLYPHS = "0123456789ABCDEFZ:.=*+-<>¦|$#@%&?!"
BG = hexc("#020a04")
HEAD = hexc("#e8ffe8")
BRIGHT = hexc("#4dff7a")
DIM = hexc("#0a3d1a")


class Drop:
    def __init__(self, h, start_above=True):
        self.y = -random.uniform(0, h) if start_above else random.uniform(0, h)
        self.speed = random.uniform(0.3, 1.1)
        self.length = random.randint(6, max(7, h // 2))


class Matrix(Scene):
    fps = 30

    def resize(self, w, h):
        super().resize(w, h)
        self.grid = [random.choice(GLYPHS) for _ in range(w * h)]
        self.drops = [Drop(h, start_above=False) if random.random() < 0.5 else None for _ in range(w)]

    def update(self, dt):
        super().update(dt)
        w, h = self.w, self.h
        for _ in range(max(1, w * h // 60)):
            self.grid[random.randrange(w * h)] = random.choice(GLYPHS)
        for x, d in enumerate(self.drops):
            if d is None:
                if random.random() < 0.02:
                    self.drops[x] = Drop(h)
                continue
            d.y += d.speed
            if d.y - d.length > h:
                self.drops[x] = None

    def draw(self, buf):
        w, h = self.w, self.h
        buf.fill(0, 0, w, h, BG)
        for x, d in enumerate(self.drops):
            if d is None:
                continue
            head = int(d.y)
            for i in range(d.length):
                y = head - i
                if 0 <= y < h:
                    c = self.grid[y * w + x]
                    if i == 0:
                        buf.put(x, y, c, HEAD, bold=True)
                    else:
                        buf.put(x, y, c, lerp(BRIGHT, DIM, i / d.length))
