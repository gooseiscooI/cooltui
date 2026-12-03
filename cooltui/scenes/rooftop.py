"""Rooftop: a cat runs across night rooftops. Jump chimneys, don't fall in the gaps."""

import math
import random

from .. import scores
from ..term import hexc, lerp, scale
from ..theme import T
from .base import Game

CAT_RUN = [
    [" /\\_/\\  ", "( o.o )~", " /   \\  "],
    [" /\\_/\\  ", "( o.o )~", "  | |   "],
]
CAT_JUMP = [" /\\_/\\  ", "( ^.^ )~", " `   ´  "]
CAT_W, CAT_H = 7, 3
GRAVITY = 70.0       # rows / s²
JUMP_V = 26.0        # rows / s  (~4.8 rows high)
SKY = [hexc("#070814"), hexc("#141634"), hexc("#2a2350")]


class Rooftop(Game):
    fps = 60
    min_size = (50, 16)

    def __init__(self):
        super().__init__()
        self.best = scores.load("rooftop")
        self.new_game()

    def resize(self, w, h):
        super().resize(w, h)
        self.ground = h - 4                  # row the roofs' top surface sits on
        self.cat_x = max(4, w // 6)
        self.stars = [(random.randrange(w), random.randrange(max(1, h // 2)), random.uniform(0, 6))
                      for _ in range(w // 3)]
        self.skyline = [random.randint(2, max(3, h // 3)) for _ in range(w * 2)]

    def new_game(self):
        self.dist = 0.0
        self.speed = 24.0
        self.y = 0.0                         # rows above the roof (0 = standing)
        self.vy = 0.0
        self.jumps = 0
        self.dead = False
        self.started = False
        self.new_best = False
        self.particles = []
        self.roofs = [(-50.0, 120.0)]        # world x ranges with a roof
        self.chimneys = []                   # (world x, width, height)
        self.gen_x = 120.0

    @property
    def score(self):
        return int(self.dist / 10)

    def generate(self):
        while self.gen_x < self.dist + self.w + 40:
            level = self.speed / 24
            gap = random.uniform(5, 9) * min(1.6, level)
            start = self.gen_x + gap
            length = random.uniform(30, 80)
            self.roofs.append((start, start + length))
            x = start + random.uniform(10, 18)
            while x < start + length - 8:
                if random.random() < 0.55:
                    self.chimneys.append((x, random.choice((2, 3, 3, 4)), random.choice((1, 2, 2, 3))))
                x += random.uniform(16, 30)
            self.gen_x = start + length
        self.roofs = [r for r in self.roofs if r[1] > self.dist - 10]
        self.chimneys = [c for c in self.chimneys if c[0] + c[1] > self.dist - 10]

    def on_roof(self):
        wx = self.dist + self.cat_x
        return any(a <= wx + CAT_W - 2 and wx + 1 <= b for a, b in self.roofs)

    def record(self):
        if self.score > self.best:
            self.best = self.score
            self.new_best = True
            scores.save("rooftop", self.best)

    @property
    def finished(self):
        return self.dead

    def game_key(self, k):
        if self.dead:
            if k in ("r", "enter", "space"):
                self.new_game()
            return
        if k in ("space", "up", "k", "w"):
            self.started = True
            if self.jumps < 2:                  # double jump
                self.vy = JUMP_V * (1 if self.jumps == 0 else 0.85)
                self.jumps += 1
                self.dust(4)

    def dust(self, n):
        for _ in range(n):
            self.particles.append([self.cat_x + random.uniform(0, CAT_W), self.ground - self.y,
                                   random.uniform(-12, -4), random.uniform(-3, 0), 1.0])

    def tick(self, dt):
        for p in self.particles:
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            p[4] -= dt * 2.5
        self.particles = [p for p in self.particles if p[4] > 0]
        if self.dead or self.too_small or not self.started:
            return
        self.speed = min(60.0, self.speed + dt * 0.6)
        self.dist += self.speed * dt
        self.generate()

        # vertical physics
        self.vy -= GRAVITY * dt
        self.y += self.vy * dt
        if self.y <= 0 and self.on_roof() and self.y > -1:
            if self.vy < -5:
                self.dust(3)
            self.y, self.vy, self.jumps = 0.0, 0.0, 0
        if self.y < -(self.h - self.ground + 2):     # fell into a gap
            self.die()
            return

        # chimneys
        wx = self.dist + self.cat_x
        for cx, cw, ch in self.chimneys:
            if wx + 1 < cx + cw and cx < wx + CAT_W - 1 and self.y < ch - 0.3 and self.y > -1:
                self.die()
                return

    def die(self):
        self.dead = True
        self.record()
        for _ in range(16):
            a = random.uniform(0, math.tau)
            self.particles.append([self.cat_x + 3, self.ground - self.y - 1,
                                   math.cos(a) * 10, math.sin(a) * 5, 1.0])

    def render(self, buf):
        if self.too_small:
            self.draw_too_small(buf)
            return
        w, h, g = self.w, self.h, self.ground
        for y in range(h):
            buf.fill(0, y, w, 1, lerp(lerp(SKY[0], SKY[1], y / h), SKY[2], max(0, y / h - 0.5)))
        for x, y, ph in self.stars:
            if math.sin(self.t * 1.3 + ph) > -0.3:
                buf.put(x, y, "·", hexc("#7f86b8"))
        # moon
        mx = w - 12
        buf.put(mx, 2, " ▄██▄ ", hexc("#f2edd0"))
        buf.put(mx, 3, "▀████▀", hexc("#f2edd0"))

        # far skyline (parallax: scrolls at 1/5 speed)
        off = int(self.dist / 5)
        far = lerp(SKY[1], SKY[2], 0.6)
        for x in range(w):
            bh = self.skyline[(x + off) % len(self.skyline)]
            for y in range(g - bh, g + 2):
                buf.set_bg(x, y, far)
            if bh > 3 and (x + off) % 4 == 1 and (x * 7 + off) % 5 == 0:
                buf.put(x, g - bh + 2, "▪", hexc("#e8c46a"))

        # roofs
        roof_top, roof_body = hexc("#5b4a6b"), hexc("#2c2338")
        for a, b in self.roofs:
            x0, x1 = int(a - self.dist), int(b - self.dist)
            for x in range(max(0, x0), min(w, x1)):
                buf.put(x, g, "▀", roof_top, bg=roof_body)
                for y in range(g + 1, h):
                    buf.set_bg(x, y, roof_body)
                    if (x - x0) % 9 == 4 and y == g + 2:
                        buf.put(x, y, "▪", hexc("#f0c060"))

        # chimneys
        brick = hexc("#7a3b2e")
        for cx, cwid, chh in self.chimneys:
            sx = int(cx - self.dist)
            for i in range(chh):
                buf.put(sx, g - 1 - i, "▓" * cwid, scale(brick, 0.7), bg=brick)
            buf.put(sx - 1 if cwid > 1 else sx, g - chh, "▄" * (cwid + (2 if cwid > 1 else 0)), hexc("#9a5040"))

        # cat
        top = g - CAT_H - int(round(self.y))
        frame = CAT_JUMP if self.y > 0.2 or self.vy > 0 else CAT_RUN[int(self.dist / 3) % 2]
        buf.sprite(self.cat_x, top, frame, T.text if not self.dead else T.red, bold=True)

        for x, y, _, _, life in self.particles:
            buf.put(x, y, "·" if life < 0.5 else "∙", lerp(SKY[1], T.subtext, life))

        buf.put(1, 0, "\U000f011b rooftop", T.mauve, bold=True)
        stats = f"score {self.score}  best {self.best}"
        buf.put(w - len(stats) - 1, 0, stats, T.yellow, bold=True)

        if not self.started and not self.dead:
            self.banner(buf, ["rooftop", "", "space/k to jump", "press twice to double jump", "",
                              "space to start"], T.mauve)
        if self.dead:
            lines = ["splat", "", f"score {self.score}"]
            if self.new_best:
                lines.append("★ new best ★")
            lines += ["", "r retry · esc menu"]
            self.banner(buf, lines, T.red)
