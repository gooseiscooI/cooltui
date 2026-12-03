import math
import random
import time

from ..term import gradient, hexc, lerp, scale
from .base import Scene

MAX_HEAT = 36
FIRE = [hexc(c) for c in ("#2a0d05", "#5c1306", "#9c2207", "#d4460c",
                          "#f07a17", "#fbad32", "#ffd86b", "#fff3c4", "#ffffff")]
PALETTE = [None] + [gradient(FIRE, i / MAX_HEAT) for i in range(1, MAX_HEAT + 1)]

BRICK = hexc("#7a2e1f")
MORTAR = hexc("#2a1a14")
WOOD = hexc("#4a2c17")
SOOT = [hexc("#000000"), hexc("#1c0b05")]


class Fireplace(Scene):
    fps = 24

    def __init__(self):
        super().__init__()
        self.intensity = 1.0
        self.wind = 0
        self.sparks = []
        self.flicker = 1.0

    def resize(self, w, h):
        super().resize(w, h)
        self.ow = max(10, min(int(w * 0.65), 90))           # opening width
        self.ox = (w - self.ow) // 2
        self.oy = max(3, h // 4)                    # opening top row
        self.ob = h - 2                             # hearth row (bottom of opening)
        self.fw = self.ow
        self.fh = max(2, (self.ob - self.oy) * 2)   # fire pixels (2 per cell)
        self.fire = [0] * (self.fw * self.fh)
        self.soot = [gradient(SOOT, py / max(1, self.fh)) for py in range(self.fh)]
        rng = random.Random(7)
        self.brick_shade = [rng.uniform(0.75, 1.15) for _ in range(4096)]

    def key(self, k):
        super().key(k)
        if k in ("up", "k"):
            self.intensity = min(1.0, self.intensity + 0.1)
        elif k in ("down", "j"):
            self.intensity = max(0.0, self.intensity - 0.1)
        elif k in ("left", "h"):
            self.wind = max(-1, self.wind - 1)
        elif k in ("right", "l"):
            self.wind = min(1, self.wind + 1)

    def update(self, dt):
        super().update(dt)
        fw, fh, fire = self.fw, self.fh, self.fire
        bits = random.getrandbits
        wind = self.wind

        # heat source along the bottom, tapered at the edges so it looks like a pile of logs
        base = (fh - 1) * fw
        for x in range(fw):
            edge = min(x, fw - 1 - x) / (fw * 0.25)
            heat = MAX_HEAT * self.intensity * min(1.0, edge)
            fire[base + x] = max(0, min(MAX_HEAT, int(heat - bits(2))))

        # doom-fire spread
        for x in range(fw):
            for y in range(1, fh):
                src = y * fw + x
                v = fire[src]
                if v == 0:
                    fire[src - fw] = 0
                    continue
                r = bits(2)
                dst = x - r + 1 + (wind if bits(1) else 0)
                if dst < 0:
                    dst = 0
                elif dst >= fw:
                    dst = fw - 1
                fire[(y - 1) * fw + dst] = v - (r & 1)

        # sparks
        if random.random() < 0.4 * self.intensity:
            self.sparks.append([self.ox + random.uniform(self.fw * 0.2, self.fw * 0.8),
                                self.ob - 2, random.uniform(-0.2, 0.2), random.uniform(0.3, 0.8), 1.0])
        for s in self.sparks:
            s[0] += s[2] + self.wind * 0.15 + random.uniform(-0.15, 0.15)
            s[1] -= s[3]
            s[4] -= 0.03
        self.sparks = [s for s in self.sparks if s[4] > 0 and s[1] > self.oy]

        self.flicker = 0.85 + 0.15 * math.sin(self.t * 7) * math.sin(self.t * 3.3) + random.uniform(0, 0.08)

    def draw(self, buf):
        w, h = self.w, self.h
        ox, oy, ow, ob = self.ox, self.oy, self.ow, self.ob
        cx, cy = ox + ow / 2, ob
        glow = self.flicker * (0.4 + 0.6 * self.intensity)

        # brick wall, lit by the fire
        for y in range(h):
            off = 3 if y % 2 else 0
            for x in range(w):
                d = math.hypot((x - cx) / (ow * 0.9), (y - cy) / (h * 0.9))
                light = 0.35 + glow * max(0.0, 1.1 - d)
                if (x + off) % 7 == 0:
                    buf.put(x, y, " ", bg=scale(MORTAR, light))
                else:
                    shade = self.brick_shade[((x + off) // 7 * 31 + y * 17) % 4096]
                    buf.put(x, y, "▁", scale(MORTAR, light), bg=scale(BRICK, light * shade))

        # mantle
        mantle = "▄" * (ow + 6)
        buf.put(ox - 3, oy - 1, mantle, scale(WOOD, 0.8 + glow * 0.5))
        buf.put(ox - 3, oy - 2, "▄" * (ow + 6), scale(WOOD, 0.6 + glow * 0.3))
        clock = time.strftime(" %H:%M ")
        buf.put(int(cx - len(clock) / 2), oy - 3, clock,
                lerp(hexc("#f5e1c0"), hexc("#ffb36b"), self.flicker - 0.8), bold=True)

        # fire inside the opening (two pixels per cell using ▀)
        fw, fire, soot = self.fw, self.fire, self.soot
        for row in range(ob - oy):
            py = row * 2
            top_i, bot_i = py * fw, (py + 1) * fw
            for x in range(fw):
                a, b = fire[top_i + x], fire[bot_i + x]
                buf.put(ox + x, oy + row, "▀",
                        PALETTE[a] if a else soot[py],
                        bg=PALETTE[b] if b else soot[py + 1])

        # logs
        lw = int(ow * 0.6)
        lx = ox + (ow - lw) // 2
        buf.put(lx, ob - 2, "▄" * lw, scale(hexc("#5a3216"), 0.7 + glow * 0.4), transparent=True)
        buf.put(lx - 2, ob - 1, "█" * (lw + 4), scale(hexc("#3d200e"), 0.7 + glow * 0.3))
        for i in range(0, lw, 3):
            if math.sin(self.t * 5 + i * 1.7) > 0.4:
                buf.put(lx + i, ob - 1, "▪", hexc("#ff7b1c"), bg=scale(hexc("#3d200e"), 0.9))

        # hearth
        buf.put(ox - 3, ob, "▀" * (ow + 6), hexc("#6b6b70"), bg=hexc("#3a3a3e"))

        for sx, sy, _, _, life in self.sparks:
            buf.put(sx, sy, "·" if life < 0.5 else "•", lerp(hexc("#ff4d00"), hexc("#ffe28a"), life), bold=True)

        if self.t < 6 and self.show_hints:
            hint = " ↑↓/jk heat · ←→/hl wind · q back "
            buf.put((w - len(hint)) // 2, h - 1, hint, hexc("#2a1a14"), bg=hexc("#f5e1c0"))
