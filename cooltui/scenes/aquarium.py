import math
import random

from ..term import gradient, hexc, hsv, lerp, scale
from .base import Scene

FISH_ART = [
    ["><>"],
    ["><(((°>"],
    ["~~=({°>"],
    ["  ,/|", "=<(  o\\>", "  `\\|"],
    ["  __", "\\/ o\\", "/\\__/"],
    ["  _/|_", ">=( o )>", "   \\|"],
    ["   _.-.", "<=(  o >", "   `-'"],
]

JELLY_FRAMES = [
    [" .--. ", "(____)", " )(|( ", " (|)) "],
    [" .--. ", "(____)", " ((|) ", " )|(( "],
]

SHARK_ART = [
    "        __",
    "       /  |",
    "______/   |__________",
    "<  o                  >===<",
    " \\____/\\______________/",
]

CHEST_CLOSED = ["  ______  ", " /______\\ ", " |__[]__| ", " |______| "]
CHEST_OPEN = ["  ______  ", " \\______/ ", " |~~[]~~| ", " |______| "]

MIRROR = str.maketrans("<>()[]{}/\\`'", "><)(][}{\\/'`")

SKY = [hexc("#0b1026"), hexc("#1a2a52")]
WATER = [hexc("#1f86a8"), hexc("#0d4c75"), hexc("#062a4d"), hexc("#020d1f")]
SAND = [hexc("#d4b483"), hexc("#a0814f"), hexc("#6e5634")]


def mirror(lines):
    width = max(len(l) for l in lines)
    return [l.ljust(width)[::-1].translate(MIRROR) for l in lines]


class Sprite:
    def __init__(self, x, y, vx, art, color, z=0.0):
        self.x, self.y, self.vx = x, y, vx
        self.art, self.color, self.z = art, color, z
        self.dead = False

    @property
    def w(self):
        return max(len(l) for l in self.art)

    def offscreen(self, W):
        return self.x > W + 2 or self.x < -self.w - 2

    def update(self, t, sc):
        pass

    def draw(self, buf):
        buf.sprite(self.x, self.y, self.art, self.color)


class Fish(Sprite):
    def __init__(self, sc, anywhere=False):
        art = random.choice(FISH_ART)
        right = random.random() < 0.5
        speed = random.uniform(0.15, 0.6)
        w = max(len(l) for l in art)
        y = random.randint(sc.top + 1, max(sc.top + 1, sc.floor - len(art) - 1))
        x, vx = (-w, speed) if right else (sc.w, -speed)
        if not right:
            art = mirror(art)
        if anywhere:
            x = random.uniform(0, max(1, sc.w - w))
        super().__init__(x, y, vx, art, hsv(random.random(), 0.6, 1.0), random.random())
        self.base_y = y
        self.phase = random.uniform(0, math.tau)

    @property
    def mouth(self):
        return (self.x + self.w if self.vx > 0 else self.x - 1, self.y)

    def update(self, t, sc):
        self.x += self.vx
        self.y = self.base_y + math.sin(t * 1.5 + self.phase) * 0.6
        self.dead = self.offscreen(sc.w)


class Jelly(Sprite):
    def __init__(self, sc):
        x = random.randint(2, max(2, sc.w - 8))
        super().__init__(x, sc.floor - 4, random.uniform(-0.04, 0.04),
                         JELLY_FRAMES[0], hexc("#ff79c6"), 0.5)
        self.phase = random.uniform(0, math.tau)

    def update(self, t, sc):
        pulse = max(0.0, math.sin(t * 3 + self.phase))
        self.y -= 0.02 + pulse * 0.15
        self.x += self.vx
        self.art = JELLY_FRAMES[int(pulse > 0.3)]
        self.color = lerp(hexc("#ff79c6"), hexc("#ffd6f0"), pulse)
        self.dead = self.y < sc.top - 4


class Shark(Sprite):
    def __init__(self, sc):
        right = random.random() < 0.5
        # SHARK_ART faces left (unlike FISH_ART), so mirror it when heading right
        art = mirror(SHARK_ART) if right else SHARK_ART
        w = max(len(l) for l in art)
        y = random.randint(sc.top + 1, max(sc.top + 1, sc.floor - len(art) - 1))
        x, vx = (-w, 0.9) if right else (sc.w, -0.9)
        super().__init__(x, y, vx, art, hexc("#a9b4c2"), 1.0)

    def update(self, t, sc):
        self.x += self.vx
        self.dead = self.offscreen(sc.w)


class Bubble(Sprite):
    def __init__(self, x, y):
        super().__init__(x, y, 0, ["·"], hexc("#c8f4ff"), 2.0)
        self.vy = -random.uniform(0.2, 0.45)
        self.age = 0

    def update(self, t, sc):
        self.age += 1
        self.y += self.vy
        self.x += math.sin(self.age * 0.3) * 0.15
        self.art = ["·" if self.age < 15 else "o" if self.age < 35 else "O"]
        self.dead = self.y < sc.top


class Aquarium(Scene):
    fps = 24

    def __init__(self):
        super().__init__()
        self.things = []
        self.paused = False

    def resize(self, w, h):
        super().resize(w, h)
        self.top = 3                      # water surface row
        self.floor = h - 3                # first sand row
        self.weeds = [(random.randint(1, max(1, w - 2)), random.randint(3, 10),
                       random.uniform(0, 6), hsv(random.uniform(0.25, 0.4), 0.7, random.uniform(0.5, 0.9)))
                      for _ in range(max(3, w // 10))]
        self.rocks = [random.randint(0, max(0, w - 6)) for _ in range(max(1, w // 30))]
        self.chest_x = random.randint(w // 4, max(w // 4, 3 * w // 4))
        self.sand_tex = [random.choice(" .,'`·") for _ in range(w * 3)]
        self.rows = [self._row_color(y) for y in range(h)]
        if not self.things:
            self.things = [Fish(self, anywhere=True) for _ in range(self.target_fish())]
        for th in self.things:
            lowest = max(self.top + 1, self.floor - len(th.art))
            th.y = min(th.y, lowest)
            if isinstance(th, Fish):
                th.base_y = min(th.base_y, lowest - 1)

    def target_fish(self):
        return max(4, self.w // 14)

    def _row_color(self, y):
        if y < self.top:
            return gradient(SKY, y / max(1, self.top))
        if y >= self.floor:
            return gradient(SAND, (y - self.floor) / max(1, self.h - self.floor))
        return gradient(WATER, (y - self.top) / max(1, self.floor - self.top))

    def key(self, k):
        super().key(k)
        if k in ("p", "space"):
            self.paused = not self.paused
        elif k == "f":
            self.things.append(Fish(self))
        elif k == "j":
            self.things.append(Jelly(self))
        elif k == "s":
            self.things.append(Shark(self))
        elif k == "b":
            bx = random.randint(0, self.w - 1)
            self.things += [Bubble(bx + random.uniform(-2, 2), self.floor - random.uniform(1, 3))
                            for _ in range(14)]

    def chest_open(self):
        return (self.t % 9) > 7.5

    def update(self, dt):
        if self.paused:
            return
        super().update(dt)
        t, things = self.t, self.things
        for th in things:
            th.update(t, self)
        for th in list(things):
            if isinstance(th, Fish) and random.random() < 0.01:
                things.append(Bubble(*th.mouth))
        for wx, height, _, _ in self.weeds:
            if random.random() < 0.003:
                things.append(Bubble(wx, self.floor - height))
        if self.chest_open() and random.random() < 0.5:
            things.append(Bubble(self.chest_x + 5 + random.uniform(-2, 2), self.floor - 4))
        self.things = [th for th in things if not th.dead]

        if sum(isinstance(th, Fish) for th in self.things) < self.target_fish() and random.random() < 0.03:
            self.things.append(Fish(self))
        if random.random() < 0.002:
            self.things.append(Jelly(self))
        if random.random() < 0.0008 and not any(isinstance(th, Shark) for th in self.things):
            self.things.append(Shark(self))

    def draw(self, buf):
        t, w, h = self.t, self.w, self.h

        # background: sky, water with caustics near the surface, sand
        for y in range(h):
            base = self.rows[y]
            depth = y - self.top
            if 0 <= depth < 10:
                fade = 1 - depth / 10
                for x in range(w):
                    k = math.sin(x * 0.23 + t * 1.3 + y * 0.7) + math.sin(x * 0.11 - t * 0.8)
                    buf.set_bg(x, y, scale(base, 1 + max(0.0, k) * 0.12 * fade))
            else:
                buf.fill(0, y, w, 1, base)

        # stars in the sky
        for x in range(0, w, 7):
            y = (x * 13) % max(1, self.top)
            if math.sin(t * 2 + x) > 0.3:
                buf.put(x + (x * 3) % 5, y, "·", hexc("#8899cc"))

        # surface waves
        wave = "~≈~-~≈~_"
        off = int(t * 5)
        surf = "".join(wave[(i + off) % len(wave)] for i in range(w))
        buf.put(0, self.top, surf, hexc("#bff6ff"), bold=True)

        # sand texture
        for y in range(self.floor, h):
            line = "".join(self.sand_tex[(i + y * 17) % len(self.sand_tex)] for i in range(w))
            buf.put(0, y, line, scale(self.rows[y], 0.7), transparent=True)

        # rocks
        for rx in self.rocks:
            buf.sprite(rx, self.floor - 2, [" ▄▆▄ ", "▟████▙"], hexc("#5d6675"))

        # treasure chest
        chest = CHEST_OPEN if self.chest_open() else CHEST_CLOSED
        buf.sprite(self.chest_x, self.floor - 4, chest, hexc("#c99a3b"))
        if self.chest_open():
            buf.put(self.chest_x + 4, self.floor - 2, "$$", hexc("#ffe066"), bold=True)

        # seaweed
        for wx, height, ph, color in self.weeds:
            for i in range(height):
                sway = math.sin(t * 1.2 + ph + i * 0.5)
                col = wx + int(round(sway * (i / height) * 1.5))
                buf.put(col, self.floor - 1 - i, "(" if sway > 0 else ")",
                        scale(color, 0.8 + 0.4 * i / height))

        for th in sorted(self.things, key=lambda th: th.z):
            th.draw(buf)

        if self.t < 6 and self.show_hints:
            hint = " f fish · j jelly · s shark · b bubbles · space pause · q back "
            buf.put((w - len(hint)) // 2, h - 1, hint, hexc("#2b2117"), bg=hexc("#e8d3a8"))
        if self.paused:
            buf.put((w - 10) // 2, 1, " ‖ paused ", hexc("#0b1026"), bg=hexc("#bff6ff"), bold=True)
