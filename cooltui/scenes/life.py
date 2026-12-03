"""Conway's game of life on a wrapping grid, two cells per character (▀)."""

import random
from collections import Counter

from ..term import gradient, lerp
from ..theme import T
from .base import Scene


class Life(Scene):
    fps = 30

    def __init__(self):
        super().__init__()
        self.gens_per_sec = 10
        self.acc = 0.0
        self.paused = False
        self.live = {}           # (x, y) -> age in generations
        self.history = []

    def resize(self, w, h):
        super().resize(w, h)
        self.gw, self.gh = w, h * 2
        self.seed()

    def seed(self):
        self.live = {(x, y): 0 for x in range(self.gw) for y in range(self.gh) if random.random() < 0.28}
        self.history = []
        self.gen = 0

    def key(self, k):
        super().key(k)
        if k == "r":
            self.seed()
        elif k == "space":
            self.paused = not self.paused
        elif k in ("up", "k"):
            self.gens_per_sec = min(30, self.gens_per_sec + 2)
        elif k in ("down", "j"):
            self.gens_per_sec = max(2, self.gens_per_sec - 2)

    def step(self):
        gw, gh = self.gw, self.gh
        counts = Counter()
        for x, y in self.live:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    if dx or dy:
                        counts[((x + dx) % gw, (y + dy) % gh)] += 1
        live = self.live
        self.live = {c: live.get(c, -1) + 1 for c, n in counts.items() if n == 3 or (n == 2 and c in live)}
        self.gen += 1
        # reseed when it dies out or settles into a loop
        sig = (len(self.live), hash(frozenset(self.live)) if len(self.live) < 4000 else len(self.live))
        self.history = (self.history + [sig])[-30:]
        if not self.live or self.history.count(sig) > 3 or self.gen > 3000:
            self.seed()

    def update(self, dt):
        super().update(dt)
        if self.paused:
            return
        self.acc += dt
        while self.acc >= 1 / self.gens_per_sec:
            self.acc -= 1 / self.gens_per_sec
            self.step()

    def draw(self, buf):
        w, h = self.w, self.h
        bg = T.crust
        buf.fill(0, 0, w, h, bg)
        stops = [lerp(T.text, T.yellow, 0.5), T.peach, T.pink, T.mauve, T.blue, lerp(T.surface1, T.blue, 0.4)]
        colors = [gradient(stops, min(1.0, a / 40)) for a in range(41)]
        cells = {}
        for (x, y), age in self.live.items():
            cells.setdefault((x, y >> 1), [None, None])[y & 1] = colors[min(age, 40)]
        for (x, row), (top, bot) in cells.items():
            i = row * w + x
            if top:
                buf.ch[i], buf.fg[i] = "▀", top
                buf.bg[i] = bot or bg
            else:
                buf.ch[i], buf.fg[i], buf.bg[i] = "▄", bot, bg

        if self.show_hints and self.t < 5:
            hint = " r reseed · space pause · j/k speed · q back "
            buf.put((w - len(hint)) // 2, h - 1, hint, T.crust, bg=T.subtext)
        if self.paused:
            buf.put(1, 0, f" paused · gen {self.gen} ", T.crust, bg=T.yellow, bold=True)
