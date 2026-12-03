import math
import random

from .. import scores
from ..term import gradient, hexc, lerp, scale
from .base import Game

BRICK_W = 6            # columns per brick (5 drawn + 1 gap)
ASPECT = 0.5           # terminal cells are ~2x taller than wide, so vertical speed is halved
ROW_COLORS = [hexc(c) for c in ("#f38ba8", "#fab387", "#f9e2af", "#a6e3a1",
                                "#89dceb", "#b4befe", "#cba6f7")]
BG = [hexc("#0b0b14"), hexc("#161328")]
BORDER = hexc("#f9e2af")
PADDLE = [hexc("#89b4fa"), hexc("#cdd6f4"), hexc("#89b4fa")]
BALL = hexc("#ffffff")
HEART = hexc("#f38ba8")


def pattern(level, i, r, cols, rows):
    """Hit points for the brick at column i, row r (0 = no brick)."""
    kind = level % 4
    if kind == 0:
        hp = 1
    elif kind == 1:                                   # checkerboard, tough top row
        hp = (2 if r == 0 else 1) if (i + r) % 2 == 0 else 0
    elif kind == 2:                                   # pyramid
        c = (cols - 1) / 2
        hp = (2 if r == 0 else 1) if abs(i - c) <= r * cols / (2 * rows) + 0.5 else 0
    else:                                             # pillars under a tough lid
        hp = 2 if r < 2 else (1 if i % 3 != 1 else 0)
    if hp and level >= 4 and r == 0:
        hp = min(3, hp + 1)
    return hp


class Bricks(Game):
    fps = 60
    min_size = (26, 16)

    def __init__(self):
        super().__init__()
        self.best = scores.load("bricks")
        self.started = False

    def resize(self, w, h):
        super().resize(w, h)
        self.cols = max(3, min(12, (w - 4) // BRICK_W))
        self.fw = self.cols * BRICK_W
        self.fh = max(10, h - 4)
        self.fx = (w - self.fw) // 2
        self.fy = 2
        self.rows = max(2, min(7, (self.fh - 8) // 2))
        self.brick_top = 2
        self.paddle_y = self.fh - 2
        if not self.started:
            self.new_game()
            self.started = True
        else:
            self.build_level()       # board geometry changed, so restart this level (score and lives kept)

    # ── game state ──

    def new_game(self):
        self.score = 0
        self.lives = 3
        self.level = 0
        self.over = False
        self.new_best = False
        self.paused = False
        self.particles = []
        self.build_level()

    def build_level(self):
        self.bricks = {}
        for r in range(self.rows):
            for i in range(self.cols):
                hp = pattern(self.level, i, r, self.cols, self.rows)
                if hp:
                    self.bricks[(i, r)] = hp
        self.pw = max(7, min(13, self.fw // 6))
        self.px = self.target = (self.fw - self.pw) / 2
        self.base_speed = 26 + self.level * 3
        self.clear_t = 0.0
        self.trail = []
        self.bump = 0.0
        self.reset_ball()

    def reset_ball(self):
        self.held = True
        self.speed = self.base_speed
        self.dx, self.dy = 0.0, -1.0
        self.bx, self.by = self.px + self.pw / 2, self.paddle_y - 1

    def record(self):
        if self.score > self.best:
            self.best = self.score
            self.new_best = True
            scores.save("bricks", self.best)

    # ── input ──

    @property
    def finished(self):
        return self.over

    def game_key(self, k):
        if self.over:
            if k in ("r", "enter", "space"):
                self.new_game()
        elif k == "p" or (k == "space" and not self.held):
            self.paused = not self.paused
        elif self.paused:
            return
        elif k == "space" and self.held:
            self.held = False
            a = random.uniform(-0.5, 0.5)
            self.dx, self.dy = math.sin(a), -math.cos(a)
        elif k in ("left", "h", "a"):
            self.target = max(0.0, self.target - 4)
        elif k in ("right", "l", "d"):
            self.target = min(self.fw - self.pw, self.target + 4)

    # ── simulation ──

    def brick_at(self, x, y):
        r = int(math.floor(y)) - self.brick_top
        i = int(math.floor(x)) // BRICK_W
        if 0 <= r < self.rows and (i, r) in self.bricks:
            return (i, r)
        return None

    def hit(self, key):
        i, r = key
        self.bricks[key] -= 1
        color = ROW_COLORS[r % len(ROW_COLORS)]
        sx, sy = self.fx + i * BRICK_W + 2.5, self.fy + self.brick_top + r
        if self.bricks[key] > 0:
            self.burst(sx, sy, hexc("#ffffff"), 4)
            return
        del self.bricks[key]
        self.score += 10 * (self.rows - r) + 5 * self.level
        self.speed = min(self.base_speed * 1.5, self.speed + 0.25)
        self.burst(sx, sy, color, 12)
        if not self.bricks:
            self.clear_t = 1.8
            self.score += 100 * (self.level + 1)

    def burst(self, x, y, color, n):
        for _ in range(n):
            a = random.uniform(0, math.tau)
            v = random.uniform(4, 16)
            self.particles.append([x, y, math.cos(a) * v, math.sin(a) * v * ASPECT, 1.0, color])

    def move_ball(self, s):
        # x axis
        nx = self.bx + self.dx * s
        if nx < 0:
            nx, self.dx = 0.0, abs(self.dx)
        elif nx >= self.fw:
            nx, self.dx = self.fw - 0.01, -abs(self.dx)
        key = self.brick_at(nx, self.by)
        if key:
            self.hit(key)
            self.dx, nx = -self.dx, self.bx
        self.bx = nx

        # y axis
        ny = self.by + self.dy * s * ASPECT
        if ny < 0:
            ny, self.dy = 0.0, abs(self.dy)
        key = self.brick_at(self.bx, ny)
        if key:
            self.hit(key)
            self.dy, ny = -self.dy, self.by

        # paddle
        if (self.dy > 0 and math.floor(self.by) < self.paddle_y <= math.floor(ny)
                and self.px - 1 <= self.bx <= self.px + self.pw + 1):
            off = (self.bx - (self.px + self.pw / 2)) / (self.pw / 2 + 1)
            self.dx = max(-0.85, min(0.85, off * 0.9))
            self.dy = -math.sqrt(1 - self.dx * self.dx)
            ny = self.paddle_y - 0.01
            self.bump = 1.0
        self.by = ny

        if self.by >= self.fh:
            self.lives -= 1
            self.burst(self.fx + self.bx, self.fy + self.fh - 1, HEART, 20)
            if self.lives <= 0:
                self.over = True
                self.record()
            else:
                self.reset_ball()

    def tick(self, dt):
        for p in self.particles:
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            p[3] += 12 * dt          # a little gravity
            p[4] -= dt * 1.6
        self.particles = [p for p in self.particles if p[4] > 0]
        self.bump = max(0.0, self.bump - dt * 4)

        if self.over or self.paused or self.too_small:
            return
        if self.clear_t > 0:
            self.clear_t -= dt
            if self.clear_t <= 0:
                self.level += 1
                self.build_level()
            return

        self.px += (self.target - self.px) * min(1.0, dt * 18)
        if self.held:
            self.bx, self.by = self.px + self.pw / 2, self.paddle_y - 1
            return

        dist = self.speed * dt
        n = int(dist / 0.4) + 1
        for _ in range(n):
            self.move_ball(dist / n)
            if self.held or self.over or self.clear_t > 0:
                break
        self.trail = (self.trail + [(self.bx, self.by)])[-5:]

    # ── drawing ──

    def render(self, buf):
        w, h = self.w, self.h
        if self.too_small:
            self.draw_too_small(buf)
            return
        for y in range(h):
            buf.fill(0, y, w, 1, gradient(BG, y / max(1, h - 1)))
        fx, fy = self.fx, self.fy

        # header
        buf.put(fx, 0, "\U000f07fe bricks", BORDER, bold=True)
        hearts = "♥ " * self.lives + "♡ " * max(0, 3 - self.lives)
        buf.put((w - len(hearts)) // 2, 0, hearts.rstrip(), HEART, bold=True)
        stats = f"lvl {self.level + 1}  score {self.score}  best {self.best}"
        buf.put(fx + self.fw - len(stats), 0, stats, hexc("#f9e2af"), bold=True)

        buf.box(fx - 1, fy - 1, self.fw + 2, self.fh + 2, scale(BORDER, 0.6))

        # bricks
        for (i, r), hp in self.bricks.items():
            color = ROW_COLORS[r % len(ROW_COLORS)]
            x, y = fx + i * BRICK_W, fy + self.brick_top + r
            if hp == 1:
                buf.put(x, y, "█████", color)
            else:   # tougher bricks get a two-tone metallic look
                top = scale(color, 1.25) if hp == 2 else hexc("#ffffff")
                buf.put(x, y, "▄▄▄▄▄", scale(color, 0.55), bg=top)

        # paddle
        py = fy + self.paddle_y
        for j in range(self.pw):
            col = gradient(PADDLE, j / max(1, self.pw - 1))
            buf.put(fx + self.px + j, py, "▀", lerp(col, hexc("#ffffff"), self.bump))

        # ball + trail
        for k, (tx, ty) in enumerate(self.trail[:-1]):
            buf.put(fx + tx, fy + ty, "·", lerp(hexc("#45475a"), BALL, k / 5), transparent=True)
        buf.put(fx + self.bx, fy + self.by, "●", BALL, bold=True)

        for x, y, _, _, life, color in self.particles:
            buf.put(x, y, "▪" if life > 0.5 else "·", lerp(hexc("#313244"), color, life))

        footer = ("space launch · " if self.held else "") + "h/l or ←/→ move · p pause · esc menu"
        buf.put((w - len(footer)) // 2, h - 1, footer, hexc("#585b70"))

        if self.clear_t > 0:
            self.banner(buf, [f"level {self.level + 1} cleared!", "", f"+{100 * (self.level + 1)} bonus"],
                        hexc("#a6e3a1"))
        elif self.paused:
            self.banner(buf, ["paused", "", "p to resume"], hexc("#89b4fa"))
        elif self.over:
            lines = ["game over", "", f"score {self.score}", f"reached level {self.level + 1}"]
            if self.new_best:
                lines.append("★ new best ★")
            lines += ["", "r retry · esc menu"]
            self.banner(buf, lines, hexc("#f38ba8"))
