import random

from .. import scores
from ..term import lerp
from ..theme import T
from .base import Game

DIRS = {"up": (0, -1), "k": (0, -1), "w": (0, -1), "down": (0, 1), "j": (0, 1), "s": (0, 1),
        "left": (-1, 0), "h": (-1, 0), "a": (-1, 0), "right": (1, 0), "l": (1, 0), "d": (1, 0)}
DENSITY = 0.16


class Mines(Game):
    """Best score is the fastest clear time in seconds (lower is better, 0 = none yet)."""

    fps = 30
    min_size = (30, 12)

    def __init__(self):
        super().__init__()
        self.best = scores.load("mines")

    def resize(self, w, h):
        super().resize(w, h)
        cols = max(8, min(30, (w - 4) // 2))
        rows = max(6, min(16, h - 5))
        if getattr(self, "size", None) != (cols, rows):
            self.size = (cols, rows)
            self.new_game()

    def new_game(self):
        self.cols, self.rows = self.size
        self.mines = set()
        self.open = set()
        self.flags = set()
        self.cx, self.cy = self.cols // 2, self.rows // 2
        self.started = False
        self.dead = False
        self.won = False
        self.clock = 0.0
        self.boom = None
        self.new_best = False

    def neighbors(self, x, y):
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                nx, ny = x + dx, y + dy
                if (dx or dy) and 0 <= nx < self.cols and 0 <= ny < self.rows:
                    yield nx, ny

    def count(self, x, y):
        return sum(n in self.mines for n in self.neighbors(x, y))

    def place_mines(self, safe):
        """Called on the first dig, so the first click is never a mine (and always opens an area)."""
        keep_clear = {safe, *self.neighbors(*safe)}
        cells = [(x, y) for x in range(self.cols) for y in range(self.rows) if (x, y) not in keep_clear]
        self.mines = set(random.sample(cells, int(self.cols * self.rows * DENSITY)))
        self.started = True

    def dig(self, x, y):
        if (x, y) in self.flags or (x, y) in self.open:
            return
        if not self.started:
            self.place_mines((x, y))
        if (x, y) in self.mines:
            self.dead = True
            self.boom = (x, y)
            return
        stack = [(x, y)]
        while stack:                       # flood fill through empty cells
            c = stack.pop()
            if c in self.open or c in self.flags:
                continue
            self.open.add(c)
            if self.count(*c) == 0:
                stack.extend(n for n in self.neighbors(*c) if n not in self.open)
        if len(self.open) == self.cols * self.rows - len(self.mines):
            self.won = True
            self.flags = set(self.mines)
            t = int(self.clock) or 1
            if not self.best or t < self.best:
                self.best = t
                self.new_best = True
                scores.save("mines", t)

    def chord(self, x, y):
        """Digging an opened number whose flags are all placed opens the rest around it."""
        ns = list(self.neighbors(x, y))
        if sum(n in self.flags for n in ns) == self.count(x, y):
            for n in ns:
                self.dig(*n)
                if self.dead:
                    return

    @property
    def finished(self):
        return self.dead or self.won

    def game_key(self, k):
        if self.finished:
            if k in ("r", "enter", "space"):
                self.new_game()
            return
        if k in DIRS:
            dx, dy = DIRS[k]
            self.cx = (self.cx + dx) % self.cols
            self.cy = (self.cy + dy) % self.rows
        elif k in ("space", "enter", "x"):
            c = (self.cx, self.cy)
            self.chord(*c) if c in self.open else self.dig(*c)
        elif k in ("f", "m"):
            c = (self.cx, self.cy)
            if c not in self.open:
                self.flags ^= {c}
        elif k == "r":
            self.new_game()

    def tick(self, dt):
        if self.started and not self.finished:
            self.clock += dt

    def render(self, buf):
        if self.too_small:
            self.draw_too_small(buf)
            return
        w, h = self.w, self.h
        buf.fill(0, 0, w, h, T.crust)
        bw = self.cols * 2
        ox, oy = (w - bw) // 2, max(2, (h - self.rows) // 2)

        buf.put(ox, oy - 2, "\U000f0dda mines", T.red, bold=True)
        left = len(self.mines or range(int(self.cols * self.rows * DENSITY))) - len(self.flags)
        best = f"best {self.best}s" if self.best else "best --"
        stats = f"⚑ {left}   ⏱ {int(self.clock)}s   {best}"
        buf.put(ox + bw - len(stats), oy - 2, stats, T.yellow, bold=True)
        buf.box(ox - 1, oy - 1, bw + 2, self.rows + 2, T.surface1)

        num_colors = [None, T.blue, T.green, T.red, T.mauve, T.peach, T.teal, T.text, T.overlay]
        show_mines = self.dead or self.won
        for y in range(self.rows):
            for x in range(self.cols):
                c = (x, y)
                sx, sy = ox + x * 2, oy + y
                cursor = c == (self.cx, self.cy) and not self.finished
                if c in self.open:
                    bg = T.base
                    n = self.count(x, y)
                    text, fg = (f"{n} ", num_colors[n]) if n else ("  ", None)
                else:
                    bg = T.surface0 if (x + y) % 2 else lerp(T.surface0, T.surface1, 0.35)
                    text, fg = "  ", None
                    if c in self.flags:
                        text, fg = "⚑ ", T.peach
                    if show_mines and c in self.mines and c not in self.flags:
                        text, fg = "✱ ", T.text if c == self.boom else T.red
                        if c == self.boom:
                            bg = T.red
                if cursor:
                    bg = lerp(bg, T.yellow, 0.55)
                buf.put(sx, sy, text, fg, bg=bg, bold=True)

        footer = "hjkl move · space dig · f flag · r new · esc menu"
        buf.put((w - len(footer)) // 2, h - 1, footer[:w], T.overlay)

        if self.dead:
            self.banner(buf, ["boom", "", f"survived {int(self.clock)}s", "", "r retry · esc menu"], T.red)
        elif self.won:
            lines = ["cleared!", "", f"time {int(self.clock)}s"]
            if self.new_best:
                lines.append("★ new best ★")
            lines += ["", "r again · esc menu"]
            self.banner(buf, lines, T.green)
