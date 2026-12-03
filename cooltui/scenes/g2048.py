import random

from .. import scores
from ..term import lerp
from ..theme import T
from .base import Game

MOVES = {
    "left": "left", "h": "left", "a": "left",
    "right": "right", "l": "right", "d": "right",
    "up": "up", "k": "up", "w": "up",
    "down": "down", "j": "down", "s": "down",
}


def slide_row(row):
    """Slide one row to the left. Returns (new row, points, merged indexes)."""
    tiles = [v for v in row if v]
    out, points, merged = [], 0, []
    i = 0
    while i < len(tiles):
        if i + 1 < len(tiles) and tiles[i] == tiles[i + 1]:
            out.append(tiles[i] * 2)
            points += tiles[i] * 2
            merged.append(len(out) - 1)
            i += 2
        else:
            out.append(tiles[i])
            i += 1
    return out + [0] * (len(row) - len(out)), points, merged


class G2048(Game):
    fps = 30
    min_size = (30, 18)
    N = 4

    def __init__(self):
        super().__init__()
        self.best = scores.load("2048")
        self.new_game()

    def new_game(self):
        self.grid = [[0] * self.N for _ in range(self.N)]
        self.score = 0
        self.over = False
        self.won = False          # reached 2048 (you can keep going)
        self.show_win = False
        self.new_best = False
        self.undo = None
        self.pop = {}             # (r, c) -> animation time left
        self.add_tile()
        self.add_tile()

    def add_tile(self):
        empty = [(r, c) for r in range(self.N) for c in range(self.N) if not self.grid[r][c]]
        if empty:
            r, c = random.choice(empty)
            self.grid[r][c] = 4 if random.random() < 0.1 else 2
            self.pop[(r, c)] = 0.15

    def can_move(self):
        g = self.grid
        for r in range(self.N):
            for c in range(self.N):
                if not g[r][c]:
                    return True
                if c + 1 < self.N and g[r][c] == g[r][c + 1]:
                    return True
                if r + 1 < self.N and g[r][c] == g[r + 1][c]:
                    return True
        return False

    def move(self, d):
        N, g = self.N, self.grid
        # read each line in the direction we slide toward
        lines = {
            "left": [[(r, c) for c in range(N)] for r in range(N)],
            "right": [[(r, c) for c in reversed(range(N))] for r in range(N)],
            "up": [[(r, c) for r in range(N)] for c in range(N)],
            "down": [[(r, c) for r in reversed(range(N))] for c in range(N)],
        }[d]
        before = [row[:] for row in g]
        gained = 0
        for cells in lines:
            row, pts, merged = slide_row([g[r][c] for r, c in cells])
            gained += pts
            for (r, c), v in zip(cells, row):
                g[r][c] = v
            for m in merged:
                self.pop[cells[m]] = 0.2
        if g == before:
            return
        self.undo = (before, self.score)
        self.score += gained
        self.add_tile()
        if not self.won and any(v >= 2048 for row in g for v in row):
            self.won = self.show_win = True
        if not self.can_move():
            self.over = True
        self.record()

    def record(self):
        if self.score > self.best:
            self.best = self.score
            self.new_best = True
            scores.save("2048", self.best)

    @property
    def finished(self):
        return self.over

    def game_key(self, k):
        if self.show_win:
            if k in ("enter", "space", "c"):
                self.show_win = False
            elif k == "r":
                self.new_game()
            return
        if k == "r":
            self.new_game()
        elif k == "u" and self.undo and not self.over:
            self.grid, self.score = self.undo
            self.undo = None
        elif k in MOVES and not self.over:
            self.move(MOVES[k])

    def tick(self, dt):
        self.pop = {k: v - dt for k, v in self.pop.items() if v - dt > 0}

    def tile_color(self, v):
        steps = [T.surface1, T.subtext, T.yellow, T.peach, T.red, T.pink, T.mauve,
                 T.blue, T.sky, T.teal, T.green, T.text]
        n = v.bit_length() - 2           # 2 -> 0, 4 -> 1, ...
        return steps[max(0, min(n, len(steps) - 1))]

    def render(self, buf):
        if self.too_small:
            self.draw_too_small(buf)
            return
        w, h, N = self.w, self.h, self.N
        buf.fill(0, 0, w, h, T.crust)
        tw = max(6, min(12, (w - 6) // N - 1))
        th = max(3, min(5, (h - 6) // N - 0))
        gw, gh = N * (tw + 1) + 1, N * th + (N + 1) // 2 * 0 + N + 1
        gx, gy = (w - gw) // 2, max(2, (h - gh) // 2)

        buf.put(gx, gy - 2, "2048", T.yellow, bold=True)
        stats = f"score {self.score}  best {self.best}"
        buf.put(gx + gw - len(stats), gy - 2, stats, T.yellow, bold=True)
        buf.fill(gx, gy, gw, gh, T.base)

        for r in range(N):
            for c in range(N):
                v = self.grid[r][c]
                x, y = gx + 1 + c * (tw + 1), gy + 1 + r * (th + 1)
                pop = self.pop.get((r, c), 0)
                if not v:
                    buf.fill(x, y, tw, th, T.mantle)
                    continue
                col = lerp(self.tile_color(v), T.text, pop * 3)
                buf.fill(x, y, tw, th, col)
                label = str(v)
                fg = T.crust if v < 8 or v >= 2048 else lerp(T.crust, T.base, 0.3)
                buf.put(x + (tw - len(label)) // 2, y + th // 2, label, fg, bold=True)

        footer = "hjkl/wasd/arrows slide · u undo · r restart · esc menu"
        buf.put((w - len(footer)) // 2, h - 1, footer[:w], T.overlay)

        if self.show_win:
            self.banner(buf, ["2048!!", "", "you actually did it", "", "enter keep going · r restart"], T.green)
        elif self.over:
            lines = ["no moves left", "", f"score {self.score}"]
            if self.new_best:
                lines.append("★ new best ★")
            lines += ["", "r retry · esc menu"]
            self.banner(buf, lines, T.red)
