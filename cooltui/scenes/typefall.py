import math
import random

from .. import scores
from ..term import gradient, hexc, lerp, scale
from ..theme import T
from .base import Game

WORDS = """
cat dog sun moon tea mug owl fox elk bee ant cozy nap rain snow leaf moss fern
pine bark seed bloom petal cloud mist fog dew frost ember spark glow lamp quilt
socks mitten scarf cocoa toast honey jam bread bagel waffle pancake cookie cake
pie soup stew broth noodle dumpling ramen sushi taco bean pea plum pear apple
lemon lime mango peach cherry berry grape melon kiwi fig olive
river creek pond lake ocean wave tide shell sand dune cliff cave hill valley
meadow forest grove orchard garden cabin cottage attic porch window candle
lantern hearth kettle teapot blanket pillow sweater slipper book novel poem
story letter journal pencil crayon paint brush canvas easel sketch doodle
guitar piano violin drum flute banjo ukulele melody rhythm chord tune song
pixel cursor terminal bash script vim emacs tmux kernel binary buffer cache
socket packet router python rust lambda tuple vector matrix syntax compile
debug commit branch merge rebase patch query server widget gadget
rocket comet planet galaxy nebula orbit meteor star cosmos lunar solar
whisper giggle wander ponder drift float glide hover twirl wiggle sparkle
gentle mellow sleepy fuzzy fluffy snug toasty breezy dreamy quiet calm
""".split()

def BG(): return [T.crust, T.mantle, T.base]
def TEXT(): return T.text
def TYPED(): return T.overlay
def DANGER(): return T.red
def ACCENT(): return T.pink
def GROUND(): return T.surface0
def HEART(): return T.red
LIVES = 5


class Word:
    def __init__(self, text, x, speed):
        self.text, self.x, self.y, self.speed = text, x, 0.0, speed
        self.typed = 0


class Typefall(Game):
    fps = 60
    min_size = (34, 14)

    def __init__(self):
        super().__init__()
        self.best = scores.load("typefall")
        self.new_game()

    def resize(self, w, h):
        super().resize(w, h)
        self.top = 2
        self.ground = h - 3
        self.stars = [(random.randrange(w), random.randrange(max(1, h - 3)), random.uniform(0, 6))
                      for _ in range(w * h // 60)]
        for wd in self.words:      # keep falling words on screen after a resize
            wd.x = max(0, min(wd.x, w - len(wd.text) - 1))

    def new_game(self):
        self.words = []
        self.target = None
        self.score = 0
        self.lives = LIVES
        self.combo = 0
        self.cleared = 0
        self.spawn_t = 0.6
        self.over = False
        self.paused = False
        self.new_best = False
        self.beams = []        # (word, letter index, life)
        self.particles = []    # [x, y, vx, vy, life, char, color]
        self.typo_t = 0.0
        self.hurt_t = 0.0

    @property
    def level(self):
        return 1 + self.cleared // 10

    @property
    def cannon(self):
        return (self.w // 2, self.ground)

    def record(self):
        if self.score > self.best:
            self.best = self.score
            self.new_best = True
            scores.save("typefall", self.best)

    # ── input ──

    @property
    def finished(self):
        return self.over

    def game_key(self, k):
        if self.over:
            if k in ("r", "enter", "space"):
                self.new_game()
        elif k == "space":
            self.paused = not self.paused
        elif self.paused or self.too_small:
            return
        elif k == "backspace":
            if self.target:
                self.target.typed = 0
                self.target = None
        elif len(k) == 1 and k.isalpha():
            self.type_letter(k.lower())

    def type_letter(self, c):
        if self.target is None:
            options = [wd for wd in self.words if wd.text[0] == c]
            if not options:
                return self.typo()
            self.target = max(options, key=lambda wd: wd.y)      # lowest word first
        wd = self.target
        if wd.text[wd.typed] != c:
            return self.typo()
        self.beams.append((wd, wd.typed, 0.15))
        wd.typed += 1
        if wd.typed == len(wd.text):
            self.zap(wd)

    def typo(self):
        self.combo = 0
        self.typo_t = 0.3

    def zap(self, wd):
        self.combo += 1
        self.cleared += 1
        self.score += len(wd.text) * (1 + self.combo // 5) * 10
        for i, ch in enumerate(wd.text):
            a = random.uniform(0, math.tau)
            v = random.uniform(3, 12)
            self.particles.append([wd.x + i, self.top + wd.y, math.cos(a) * v, math.sin(a) * v * 0.5 - 3, 1.0, ch,
                                   gradient([ACCENT(), T.sky, T.green], random.random())])
        self.words.remove(wd)
        self.target = None

    # ── simulation ──

    def spawn(self):
        max_len = 3 + self.level
        busy = {wd.text[0] for wd in self.words}
        pool = [s for s in WORDS if len(s) <= max_len] or WORDS
        fresh = [s for s in pool if s[0] not in busy]     # unique first letters keep targeting unambiguous
        text = random.choice(fresh or pool)
        x = random.randint(1, max(1, self.w - len(text) - 2))
        speed = (0.9 + 0.15 * self.level) * random.uniform(0.85, 1.15)
        self.words.append(Word(text, x, speed))

    def tick(self, dt):
        for p in self.particles:
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            p[3] += 9 * dt
            p[4] -= dt * 1.2
        self.particles = [p for p in self.particles if p[4] > 0]
        self.beams = [(wd, i, life - dt) for wd, i, life in self.beams if life - dt > 0]
        self.typo_t = max(0.0, self.typo_t - dt)
        self.hurt_t = max(0.0, self.hurt_t - dt)
        if self.over or self.paused or self.too_small:
            return

        self.spawn_t -= dt
        if self.spawn_t <= 0:
            self.spawn()
            self.spawn_t = max(0.75, 2.6 - self.level * 0.18) * random.uniform(0.8, 1.2)

        for wd in list(self.words):
            wd.y += wd.speed * dt
            if self.top + wd.y >= self.ground:
                self.words.remove(wd)
                if wd is self.target:
                    self.target = None
                self.lives -= 1
                self.combo = 0
                self.hurt_t = 0.5
                for i, ch in enumerate(wd.text):
                    self.particles.append([wd.x + i, self.ground - 1, random.uniform(-4, 4),
                                           random.uniform(-6, -2), 0.8, ch, DANGER()])
                if self.lives <= 0:
                    self.over = True
                    self.record()
                    return

    # ── drawing ──

    def render(self, buf):
        w, h, t = self.w, self.h, self.t
        if self.too_small:
            self.draw_too_small(buf)
            return
        top, ground = self.top, self.ground

        for y in range(h):
            c = gradient(BG(), y / max(1, h - 1))
            if self.hurt_t > 0:
                c = lerp(c, lerp(T.crust, T.red, 0.35), self.hurt_t)
            buf.fill(0, y, w, 1, c)
        for x, y, ph in self.stars:
            if math.sin(t * 1.5 + ph) > 0.6:
                buf.put(x, y, "·", T.overlay)

        # header
        buf.put(1, 0, "\U000f030c typefall", ACCENT(), bold=True)
        hearts = "♥ " * self.lives + "♡ " * (LIVES - self.lives)
        buf.put((w - len(hearts)) // 2, 0, hearts.rstrip(), HEART(), bold=True)
        combo = f"x{1 + self.combo // 5} " if self.combo >= 5 else ""
        stats = f"{combo}lvl {self.level}  score {self.score}  best {self.best}"
        buf.put(w - len(stats) - 1, 0, stats, T.yellow, bold=True)

        # ground + cannon
        buf.put(0, ground, "▀" * w, GROUND())
        cx, cy = self.cannon
        cannon_col = DANGER() if self.typo_t > 0 else ACCENT()
        buf.put(cx - 1, cy, "▟█▙", cannon_col, bg=GROUND())
        if self.typo_t > 0:
            buf.put(cx + 3, cy - 1, "✗", DANGER(), bold=True)

        # beams: a dotted line from the cannon to the letter just typed
        for wd, i, life in self.beams:
            if wd not in self.words and wd.typed < len(wd.text):
                continue
            tx, ty = wd.x + i, top + wd.y
            steps = int(max(abs(tx - cx), abs(ty - cy) * 2)) or 1
            for s in range(1, steps):
                f = s / steps
                buf.put(cx + (tx - cx) * f, cy - 1 + (ty - cy + 1) * f, "·",
                        lerp(GROUND(), ACCENT(), life / 0.15), transparent=True)

        # words
        for wd in self.words:
            y = top + wd.y
            danger = min(1.0, max(0.0, wd.y / max(1, ground - top) - 0.4) / 0.6)
            col = lerp(TEXT(), DANGER(), danger)
            if wd is self.target:
                buf.put(wd.x - 1, y, "‹", ACCENT(), bold=True)
                buf.put(wd.x + len(wd.text), y, "›", ACCENT(), bold=True)
            buf.put(wd.x, y, wd.text[: wd.typed], TYPED())
            rest = wd.text[wd.typed:]
            if wd is self.target and rest:
                buf.put(wd.x + wd.typed, y, rest[0], hexc("#ffffff"), bold=True)
                buf.put(wd.x + wd.typed + 1, y, rest[1:], scale(col, 1.1), bold=True)
            else:
                buf.put(wd.x + wd.typed, y, rest, col, bold=wd.typed > 0)

        for x, y, _, _, life, ch, color in self.particles:
            buf.put(x, y, ch, lerp(T.mantle, color, life), transparent=True)

        footer = "type the falling words · backspace drop target · space pause · esc menu"
        if len(footer) > w:
            footer = "type! · space pause · esc menu"
        buf.put((w - len(footer)) // 2, h - 1, footer, T.overlay)

        if self.paused:
            self.banner(buf, ["paused", "", "space to resume"], T.blue)
        elif self.over:
            lines = ["game over", "", f"score {self.score}", f"{self.cleared} words, level {self.level}"]
            if self.new_best:
                lines.append("★ new best ★")
            lines += ["", "r retry · esc menu"]
            self.banner(buf, lines, DANGER())
