import math
import random

from ..term import hexc, lerp, scale
from ..theme import T
from .base import Scene

ROOM = [hexc("#0b0812"), hexc("#140d1c")]
METAL = [hexc("#3a3f4b"), hexc("#8a93a6"), hexc("#3a3f4b")]


class LavaLamp(Scene):
    """Metaballs inside a glass bottle, two pixels per cell."""

    fps = 24

    def __init__(self):
        super().__init__()
        self.blobs = [(random.uniform(0.25, 0.75), random.uniform(0.05, 0.12),
                       random.uniform(0.15, 0.4), random.uniform(0, math.tau))
                      for _ in range(7)]
        self.palette = 0

    def resize(self, w, h):
        super().resize(w, h)
        self.lw = max(12, min(w - 4, 46, int(h * 1.3)))     # lamp width in cells
        self.lx = (w - self.lw) // 2
        self.top = 3                                        # first glass row
        self.bot = h - 4                                    # last glass row
        self.ph = (self.bot - self.top + 1) * 2             # glass height in pixels

    def half_width(self, p):
        """Glass half-width (in cells) at pixel row p, 0 = top. Tapered bottle."""
        f = p / max(1, self.ph - 1)
        return self.lw / 2 * (0.5 + 0.5 * math.sin(f * math.pi * 0.85 + 0.15))

    def key(self, k):
        super().key(k)
        if k in ("c", "space"):
            self.palette += 1

    def colors(self):
        options = [(T.pink, T.peach), (T.red, T.yellow), (T.mauve, T.sky), (T.green, T.teal)]
        return options[self.palette % len(options)]

    def draw(self, buf):
        w, h, t = self.w, self.h, self.t
        for y in range(h):
            buf.fill(0, y, w, 1, lerp(*ROOM, y / max(1, h - 1)))

        hot, warm = self.colors()
        liquid = lerp(scale(hot, 0.18), ROOM[1], 0.3)
        cx = self.lx + self.lw / 2
        # glow on the wall behind the lamp
        for y in range(h):
            for x in range(w):
                d = math.hypot((x - cx) / (self.lw * 1.6), (y - h / 2) / (h * 0.9))
                if d < 1:
                    buf.set_bg(x, y, lerp(buf.bg[y * w + x], scale(hot, 0.35), (1 - d) ** 2 * 0.5))

        # blob positions in lamp coords: x in cells from lamp center, y in pixels
        balls = []
        for bx, r, speed, ph in self.blobs:
            y = (0.5 - 0.42 * math.cos(t * speed * 0.5 + ph)) * self.ph
            x = (bx - 0.5) * self.lw * 0.7 + math.sin(t * speed + ph * 2) * 2
            rad = r * self.ph * (0.8 + 0.2 * math.sin(t * 0.7 + ph))
            balls.append((x, y, rad * rad))
        # the warm pool at the bottom is a big flat blob
        pool = (self.ph + self.ph * 0.02, (self.ph * 0.16) ** 2)

        for row in range(self.bot - self.top + 1):
            for half in (0, 1):
                p = row * 2 + half
                hw = self.half_width(p)
                for x in range(int(cx - hw), int(math.ceil(cx + hw))):
                    dx = x + 0.5 - cx
                    f = 0.0
                    for bx, by, r2 in balls:
                        ddx, ddy = (dx - bx) * 2, p - by
                        f += r2 / (ddx * ddx + ddy * ddy + 1)
                    ddy = p - pool[0]
                    f += pool[1] / (ddy * ddy + 1)
                    if f > 1:
                        c = lerp(warm, hot, min(1.0, (f - 1) * 0.6 + p / self.ph * 0.5))
                    elif f > 0.75:
                        c = lerp(liquid, hot, (f - 0.75) * 2.5)
                    else:
                        c = liquid
                    if abs(dx) > hw - 1.2:                 # glass edge highlight
                        c = lerp(c, hexc("#ffffff"), 0.12)
                    y = self.top + row
                    i = y * w + x
                    if 0 <= x < w:
                        if half == 0:
                            buf.ch[i], buf.fg[i] = "▀", c
                        else:
                            buf.bg[i] = c

        # cap and base
        cap_w = int(self.half_width(0) * 2) + 2
        for i in range(2):
            ww = cap_w - 2 + i * 2
            for j in range(ww):
                buf.put(int(cx - ww / 2) + j, self.top - 2 + i, "▄" if i == 0 else "█",
                        lerp(METAL[0], METAL[1], 1 - abs(j / max(1, ww - 1) - 0.4) * 2))
        base_w = int(self.half_width(self.ph - 1) * 2) + 2
        for i in range(3):
            ww = base_w + i * 2
            for j in range(ww):
                buf.put(int(cx - ww / 2) + j, self.bot + 1 + i, "█",
                        scale(lerp(METAL[0], METAL[1], 1 - abs(j / max(1, ww - 1) - 0.4) * 2), 1 - i * 0.15))

        if self.t < 5 and self.show_hints:
            hint = " c/space change color · q back "
            buf.put((w - len(hint)) // 2, h - 1, hint, T.crust, bg=T.subtext)
