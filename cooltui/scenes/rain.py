import math
import random

from ..term import gradient, hexc, hsv, lerp, scale
from .base import Scene

SKY = [hexc("#0a0e1a"), hexc("#141b2e"), hexc("#1f2438")]
FRAME = hexc("#1a120c")
FRAME_HI = hexc("#3b2a1c")
STREAK = hexc("#7d8fb3")
DROP = hexc("#cfe3ff")


class Rain(Scene):
    fps = 30

    def __init__(self):
        super().__init__()
        self.streaks = []
        self.drops = []
        self.trails = {}      # (x, y) -> wetness 0..1
        self.flash = 0.0
        self.wind = random.uniform(-0.3, 0.3)

    def resize(self, w, h):
        super().resize(w, h)
        # blurry city lights (bokeh) baked into the background once
        lights = [(random.uniform(0, w), random.uniform(h * 0.35, h), random.uniform(2, 7),
                   hsv(random.choice([0.08, 0.1, 0.12, 0.55, 0.6, 0.95]), random.uniform(0.4, 0.8), 1.0),
                   random.uniform(0.15, 0.4))
                  for _ in range(max(6, min(40, w * h // 150)))]
        self.bg = []
        for y in range(h):
            base = gradient(SKY, y / max(1, h - 1))
            row = []
            for x in range(w):
                c = base
                for lx, ly, r, col, k in lights:
                    d = math.hypot((x - lx) * 0.5, y - ly)
                    if d < r:
                        c = lerp(c, col, k * (1 - d / r) ** 2)
                row.append(c)
            self.bg.append(row)
        self.mullion_x = w // 2
        self.transom_y = h // 2
        self.drops = [d for d in self.drops if d[0] < w and d[1] < h]
        self.trails = {}

    def frame_at(self, x, y):
        return (x <= 1 or x >= self.w - 2 or y == 0 or y == self.h - 1
                or abs(x - self.mullion_x) <= 1 or y == self.transom_y)

    def update(self, dt):
        super().update(dt)
        w, h = self.w, self.h
        # rain falling outside
        for _ in range(max(1, w // 12)):
            self.streaks.append([random.uniform(-5, w + 5), -1, random.uniform(1.2, 2.2)])
        for s in self.streaks:
            s[1] += s[2]
            s[0] += self.wind * s[2]
        self.streaks = [s for s in self.streaks if s[1] < h]

        # drops on the glass: most sit still, then suddenly slide down
        if random.random() < 0.5:
            self.drops.append([random.uniform(2, w - 3), random.uniform(1, h - 2), 0.0, random.random() < 0.3])
        for d in self.drops:
            if d[2] == 0 and random.random() < 0.004:
                d[2] = random.uniform(0.15, 0.4)
            if d[2]:
                self.trails[(int(d[0]), int(d[1]))] = 1.0
                d[1] += d[2]
                d[2] = min(1.0, d[2] * 1.03)
                d[0] += random.choice((0, 0, 0, 0.5, -0.5))
        self.drops = [d for d in self.drops if d[1] < h - 1][-max(40, w * h // 25):]
        for k in list(self.trails):
            self.trails[k] -= dt * 0.25
            if self.trails[k] <= 0:
                del self.trails[k]

        self.flash = max(0.0, self.flash - dt * 2.5)
        if random.random() < 0.0015:
            self.flash = 1.0

    def draw(self, buf):
        w, h = self.w, self.h
        flash = self.flash * (0.6 + 0.4 * math.sin(self.t * 40))
        for y in range(h):
            row = self.bg[y]
            for x in range(w):
                c = row[x]
                if flash > 0:
                    c = lerp(c, hexc("#c9d6ff"), flash * 0.5)
                buf.bg[y * w + x] = c

        for x, y, sp in self.streaks:
            buf.put(x, y, "╲" if self.wind > 0.15 else "╱" if self.wind < -0.15 else "│",
                    lerp(STREAK, DROP, sp - 1.2), transparent=True)

        for (x, y), wet in self.trails.items():
            if 0 <= x < w and 0 <= y < h:
                buf.set_bg(x, y, lerp(buf.bg[y * w + x], hexc("#ffffff"), wet * 0.12))
        for x, y, v, big in self.drops:
            buf.put(x, y, "●" if big else "•" if v else "·", lerp(DROP, hexc("#ffffff"), v), transparent=True)

        # window frame
        for y in range(h):
            for x in range(w):
                if self.frame_at(x, y):
                    edge = (x in (1, self.w - 2, self.mullion_x - 1)) or y == self.transom_y
                    buf.put(x, y, " ", bg=scale(FRAME_HI if edge else FRAME, 1 + flash * 0.6))
