import math
import random

from ..term import hexc, hsv, lerp
from .base import Scene

BG = hexc("#03030a")


class Star:
    def __init__(self, near=False):
        a = random.uniform(0, math.tau)
        r = random.uniform(0.05, 1.0)
        self.x, self.y = math.cos(a) * r, math.sin(a) * r
        self.z = random.uniform(0.1, 1.0) if near else 1.0
        self.pz = self.z
        self.tint = hsv(random.choice([0.6, 0.62, 0.55, 0.08, 0.0]), random.uniform(0, 0.35), 1.0)


class Warp(Scene):
    fps = 30

    def __init__(self):
        super().__init__()
        self.speed = 0.5
        self.stars = [Star(near=True) for _ in range(260)]
        self.drift = 0.0

    def key(self, k):
        super().key(k)
        if k in ("up", "k"):
            self.speed = min(3.0, self.speed + 0.25)
        elif k in ("down", "j"):
            self.speed = max(0.05, self.speed - 0.25)

    def update(self, dt):
        super().update(dt)
        for s in self.stars:
            s.pz = s.z
            s.z -= dt * self.speed * 0.4
            if s.z <= 0.02:
                s.__init__()
                s.pz = s.z

    def project(self, s, z):
        w, h = self.w, self.h
        cx = w / 2 + math.sin(self.t * 0.13) * w * 0.08
        cy = h / 2 + math.cos(self.t * 0.11) * h * 0.08
        return cx + s.x / z * w * 0.5, cy + s.y / z * h * 0.5

    def draw(self, buf):
        w, h = self.w, self.h
        buf.fill(0, 0, w, h, BG)
        streak = self.speed > 0.9
        for s in sorted(self.stars, key=lambda s: -s.z):
            x, y = self.project(s, s.z)
            if not (0 <= x < w and 0 <= y < h):
                continue
            near = 1 - s.z
            col = lerp(hexc("#1a1d33"), s.tint, near ** 0.7)
            if streak:
                px, py = self.project(s, min(1.0, s.pz + 0.02 * self.speed))
                steps = int(max(abs(x - px), abs(y - py) * 2))
                for i in range(1, min(steps, 30)):
                    f = i / steps
                    buf.put(px + (x - px) * f, py + (y - py) * f, "·", lerp(BG, col, f * 0.8), transparent=True)
            ch = "·" if near < 0.4 else "∙" if near < 0.65 else "•" if near < 0.85 else "●"
            buf.put(x, y, ch, col, bold=near > 0.85)

        if self.t < 5 and self.show_hints:
            hint = " j/k warp speed · q back "
            buf.put((w - len(hint)) // 2, h - 1, hint, hexc("#7a85c2"))
