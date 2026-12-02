import math
import random

from .scenes import SCENES
from .scenes.base import Scene
from .term import gradient, hexc, hsv, lerp

FONT = {
    "c": [" ████", "██   ", "██   ", "██   ", " ████"],
    "o": [" ███ ", "██ ██", "██ ██", "██ ██", " ███ "],
    "l": ["██   ", "██   ", "██   ", "██   ", "█████"],
    "t": ["██████", "  ██  ", "  ██  ", "  ██  ", "  ██  "],
    "u": ["██ ██", "██ ██", "██ ██", "██ ██", " ███ "],
    "i": ["██", "██", "██", "██", "██"],
}


def banner(word):
    rows = [""] * 5
    for ch in word:
        for r in range(5):
            rows[r] += FONT[ch][r] + " "
    return [r.rstrip() for r in rows]


TITLE = banner("cooltui")
BG = [hexc("#0d0b17"), hexc("#1a1530")]
TEXT = hexc("#cdd6f4")
SUBTLE = hexc("#6c7086")
SURFACE = hexc("#2a2540")
EDGE = hexc("#45475a")

QUIT = ("quit", "\U000f0206", "quit", "touch grass", "#f38ba8", None)


class Menu(Scene):
    fps = 30

    def __init__(self, selected=0):
        super().__init__()
        self.items = SCENES + [QUIT]
        self.sel = selected

    def resize(self, w, h):
        super().resize(w, h)
        self.stars = [(random.randrange(w), random.randrange(h), random.uniform(0, 6),
                       random.uniform(0.5, 2.0), random.choice("·∙*✦"))
                      for _ in range(w * h // 40)]

    def key(self, k):
        n = len(self.items)
        if k in ("q", "esc"):
            self.next = "quit"
        elif k in ("down", "j", "tab"):
            self.sel = (self.sel + 1) % n
        elif k in ("up", "k"):
            self.sel = (self.sel - 1) % n
        elif k in ("g",):
            self.sel = 0
        elif k in ("G",):
            self.sel = n - 1
        elif k in ("enter", "l", "space", "right"):
            self.next = self.items[self.sel][0]
        elif k.isdecimal() and 1 <= int(k) <= n:
            self.sel = int(k) - 1
            self.next = self.items[self.sel][0]

    def draw(self, buf):
        w, h, t = self.w, self.h, self.t
        for y in range(h):
            buf.fill(0, y, w, 1, gradient(BG, y / max(1, h - 1)))
        for x, y, ph, sp, c in self.stars:
            b = (math.sin(t * sp + ph) + 1) / 2
            if b > 0.25:
                buf.put(x, y, c, lerp(SUBTLE, hexc("#ffffff"), b * b), transparent=True)

        box_w = min(w - 4, 54)
        box_h = len(self.items) * 2 + 1
        show_title = h >= box_h + 12 and w >= len(TITLE[0]) + 4
        total = box_h + (9 if show_title else 2)
        y = max(0, (h - total) // 2)

        if show_title:
            tw = len(TITLE[0])
            tx = (w - tw) // 2
            for r, line in enumerate(TITLE):
                buf.put(tx + 1, y + r + 1, line, hexc("#2b2445"), transparent=True)
            for r, line in enumerate(TITLE):
                for i, ch in enumerate(line):
                    if ch != " ":
                        col = hsv(0.55 + i / tw * 0.35 + math.sin(t * 0.6) * 0.08, 0.5, 1.0)
                        buf.put(tx + i, y + r, ch, col)
            sub = "pick your vibe"
            buf.put((w - len(sub)) // 2, y + 6, sub, SUBTLE)
            y += 8

        bx = (w - box_w) // 2
        buf.box(bx, y, box_w, box_h + 2, EDGE)
        for i, (_, icon, name, desc, accent, _) in enumerate(self.items):
            ry = y + 1 + i * 2 + 1
            accent = hexc(accent)
            if i == self.sel:
                buf.fill(bx + 2, ry, box_w - 4, 1, SURFACE)
                bob = int((math.sin(t * 6) + 1) / 2 + 0.5)
                buf.put(bx + 3 + bob, ry, "❯", accent, bold=True)
                buf.put(bx + 6, ry, icon, accent)
                buf.put(bx + 9, ry, name, accent, bold=True)
                buf.put(bx + 9 + len(name) + 2, ry, desc[: max(0, box_w - len(name) - 19)], TEXT)
            else:
                buf.put(bx + 6, ry, icon, lerp(accent, SUBTLE, 0.4))
                buf.put(bx + 9, ry, name, TEXT)
            buf.put(bx + box_w - 5, ry, str(i + 1), SUBTLE)

        hint = f"j/k move · enter pick · 1-{len(self.items)} jump · q quit"
        buf.put((w - len(hint)) // 2, min(h - 1, y + box_h + 3), hint, SUBTLE)
