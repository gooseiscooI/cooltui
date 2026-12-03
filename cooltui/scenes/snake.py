import math
import random
from collections import deque

from .. import scores
from ..term import gradient, hexc, lerp
from ..theme import T
from .base import Game

DIRS = {
    "up": (0, -1), "k": (0, -1), "w": (0, -1),
    "down": (0, 1), "j": (0, 1), "s": (0, 1),
    "left": (-1, 0), "h": (-1, 0), "a": (-1, 0),
    "right": (1, 0), "l": (1, 0), "d": (1, 0),
}
def BODY(): return [lerp(T.green, T.text, 0.5), T.green, T.teal, T.blue]
def BOARD_A(): return T.crust
def BOARD_B(): return lerp(T.crust, T.mantle, 0.6)
def BORDER(): return T.mauve
def FOOD(): return [T.red, lerp(T.red, T.text, 0.5)]


class Snake(Game):
    fps = 60
    min_size = (24, 10)

    def __init__(self):
        super().__init__()
        self.best = scores.load("snake")

    def resize(self, w, h):
        super().resize(w, h)
        self.bw = max(8, (w - 4) // 2)       # board cells are 2 columns wide
        self.bh = max(6, h - 4)
        self.ox = (w - self.bw * 2) // 2
        self.oy = 2
        # keep the current game if it still fits on the resized board
        def fits(p):
            return 0 <= p[0] < self.bw and 0 <= p[1] < self.bh
        if not hasattr(self, "body") or not all(fits(p) for p in self.body):
            self.reset()
        else:
            self.particles = []
            if self.food is None or not fits(self.food):
                self.spawn_food()
                self.won = self.won and self.food is None

    def reset(self):
        cx, cy = self.bw // 2, self.bh // 2
        self.body = deque((cx - i, cy) for i in range(4))   # head is body[0]
        self.dir = (1, 0)
        self.queue = []
        self.score = 0
        self.speed = 8.0
        self.acc = 0.0
        self.dead = False
        self.won = False
        self.new_best = False
        self.paused = False
        self.particles = []
        self.spawn_food()

    def spawn_food(self):
        free = {(x, y) for x in range(self.bw) for y in range(self.bh)} - set(self.body)
        self.food = random.choice(list(free)) if free else None

    @property
    def finished(self):
        return self.dead or self.won

    def game_key(self, k):
        if self.dead or self.won:
            if k in ("r", "enter", "space"):
                self.reset()
        elif k in ("p", "space"):
            self.paused = not self.paused
        elif k in DIRS and len(self.queue) < 3:
            d = DIRS[k]
            last = self.queue[-1] if self.queue else self.dir
            if d != last and d != (-last[0], -last[1]):
                self.queue.append(d)

    def step(self):
        if self.queue:
            self.dir = self.queue.pop(0)
        hx, hy = self.body[0]
        nx, ny = hx + self.dir[0], hy + self.dir[1]
        eating = (nx, ny) == self.food
        body = list(self.body) if eating else list(self.body)[:-1]
        if not (0 <= nx < self.bw and 0 <= ny < self.bh) or (nx, ny) in body:
            self.dead = True
            self.record()
            return
        self.body.appendleft((nx, ny))
        if eating:
            self.score += 1
            self.speed = min(22.0, self.speed + 0.4)
            sx, sy = self.ox + nx * 2 + 1, self.oy + ny
            for _ in range(14):
                a = random.uniform(0, math.tau)
                v = random.uniform(0.3, 1.0)
                self.particles.append([sx, sy, math.cos(a) * v * 2, math.sin(a) * v, 1.0])
            self.spawn_food()
            if self.food is None:   # filled the whole board
                self.won = True
                self.record()
        else:
            self.body.pop()

    def record(self):
        if self.score > self.best:
            self.best = self.score
            self.new_best = True
            scores.save("snake", self.best)

    def tick(self, dt):
        for p in self.particles:
            p[0] += p[2]
            p[1] += p[3]
            p[4] -= 0.05
        self.particles = [p for p in self.particles if p[4] > 0]
        if self.dead or self.won or self.paused or self.too_small:
            return
        self.acc += dt
        while self.acc >= 1 / self.speed and not self.dead:
            self.acc -= 1 / self.speed
            self.step()

    def render(self, buf):
        if self.too_small:
            self.draw_too_small(buf)
            return
        w, h, ox, oy = self.w, self.h, self.ox, self.oy
        buf.fill(0, 0, w, h, T.crust)

        # header
        buf.put(ox, 0, "󱔎 snake", T.green, bold=True)
        stats = f"score {self.score}   best {self.best}"
        buf.put(ox + self.bw * 2 - len(stats), 0, stats, T.yellow, bold=True)

        # board
        buf.box(ox - 1, oy - 1, self.bw * 2 + 2, self.bh + 2, BORDER())
        for y in range(self.bh):
            for x in range(self.bw):
                c = BOARD_A() if (x + y) % 2 else BOARD_B()
                buf.fill(ox + x * 2, oy + y, 2, 1, c)

        if self.food:
            fx, fy = self.food
            pulse = (math.sin(self.t * 6) + 1) / 2
            buf.put(ox + fx * 2, oy + fy, "▐▌", lerp(FOOD()[0], FOOD()[1], pulse), bold=True)

        n = len(self.body)
        for i, (x, y) in enumerate(self.body):
            col = gradient(BODY(), i / max(1, n - 1))
            buf.put(ox + x * 2, oy + y, "██", col)
        if self.body:
            hx, hy = self.body[0]
            eyes = {(1, 0): " ▪", (-1, 0): "▪ ", (0, -1): "▀▀", (0, 1): "▄▄"}[self.dir]
            buf.put(ox + hx * 2, oy + hy, eyes, T.crust, bg=BODY()[0])

        for px, py, _, _, life in self.particles:
            buf.put(px, py, "✦" if life > 0.6 else "·", lerp(hexc("#ff7a59"), hexc("#ffe28a"), life))

        footer = "hjkl/wasd/arrows move · space pause · esc menu"
        buf.put((w - len(footer)) // 2, h - 1, footer, T.overlay)

        if self.paused:
            self.banner(buf, ["paused", "", "space to resume"], T.blue)
        if self.dead or self.won:
            lines = ["you win!!" if self.won else "game over", "", f"score {self.score}"]
            if self.new_best:
                lines.append("★ new best ★")
            lines += ["", "r retry · esc menu"]
            self.banner(buf, lines, T.green if self.won else T.red)
