import math
import random

from .scenes import TABS, Entry
from .scenes.base import Scene
from .term import gradient, lerp
from .theme import T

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

QUIT = Entry("quit", "\U000f0206", "quit", "touch grass", "red", None)


class Menu(Scene):
    fps = 30

    def __init__(self, came_from=None):
        super().__init__()
        self.tab, self.sel = 0, 0
        for ti, (*_, entries) in enumerate(TABS):
            for i, e in enumerate(entries):
                if e.cls is came_from:
                    self.tab, self.sel = ti, i
        self.slide = 0.0      # eases tab contents in from the side when switching

    @property
    def items(self):
        return TABS[self.tab][3] + [QUIT]

    def resize(self, w, h):
        super().resize(w, h)
        self.stars = [(random.randrange(w), random.randrange(h), random.uniform(0, 6),
                       random.uniform(0.5, 2.0), random.choice("·∙*✦"))
                      for _ in range(w * h // 40)]

    def switch(self, d):
        self.tab = (self.tab + d) % len(TABS)
        self.sel = min(self.sel, len(self.items) - 1)
        self.slide = 8.0

    def key(self, k):
        n = len(self.items)
        if k in ("q", "esc"):
            self.next = "quit"
        elif k in ("right", "l", "tab"):
            self.switch(1)
        elif k in ("left", "h"):
            self.switch(-1)
        elif k in ("down", "j"):
            self.sel = (self.sel + 1) % n
        elif k in ("up", "k"):
            self.sel = (self.sel - 1) % n
        elif k == "g":
            self.sel = 0
        elif k == "G":
            self.sel = n - 1
        elif k in ("enter", "space"):
            self.next = self.items[self.sel].key
        elif k.isdecimal() and 1 <= int(k) <= n:
            self.sel = int(k) - 1
            self.next = self.items[self.sel].key

    def update(self, dt):
        super().update(dt)
        self.slide *= 0.0 if abs(self.slide) < 0.5 else 0.7 ** (dt * 30)

    def draw(self, buf):
        w, h, t = self.w, self.h, self.t
        for y in range(h):
            buf.fill(0, y, w, 1, gradient([T.crust, T.base], y / max(1, h - 1)))
        for x, y, ph, sp, c in self.stars:
            b = (math.sin(t * sp + ph) + 1) / 2
            if b > 0.25:
                buf.put(x, y, c, lerp(T.overlay, T.text, b * b), transparent=True)

        rows = max(len(entries) for *_, entries in TABS) + 1      # +1 for quit
        box_w = min(w - 4, 62)
        gap = 2 if h >= rows * 2 + 9 else 1          # row spacing; squish when the terminal is short
        box_h = rows * gap + (1 if gap == 2 else 0)
        show_title = h >= box_h + 14 and w >= len(TITLE[0]) + 4
        total = box_h + (11 if show_title else 4)
        y = max(0, (h - total) // 2)

        if show_title:
            tw = len(TITLE[0])
            tx = (w - tw) // 2
            for r, line in enumerate(TITLE):
                buf.put(tx + 1, y + r + 1, line, T.surface0, transparent=True)
            for r, line in enumerate(TITLE):
                for i, ch in enumerate(line):
                    if ch != " ":
                        col = gradient([T.sky, T.lavender, T.mauve, T.pink, T.sky], (i / tw * 0.7 + t * 0.06) % 1.0)
                        buf.put(tx + i, y + r, ch, col)
            sub = "pick your vibe"
            buf.put((w - len(sub)) // 2, y + 6, sub, T.overlay)
            y += 8

        # tab bar
        labels = [f" {icon}  {name} " for name, icon, _, _ in TABS]
        tgap = 3
        x = (w - (sum(len(l) for l in labels) + tgap * (len(labels) - 1))) // 2
        for ti, (label, (_, _, accent, _)) in enumerate(zip(labels, TABS)):
            accent = T[accent]
            if ti == self.tab:
                buf.put(x, y, label, T.crust, bg=accent, bold=True)
            else:
                buf.put(x, y, label, T.overlay, bg=T.surface0)
            x += len(label) + tgap
        y += 2

        bx = (w - box_w) // 2
        buf.box(bx, y, box_w, box_h + 2, T.surface1, bg=T.mantle)
        off = abs(int(round(self.slide)))     # contents slide in from the right
        for i, (_, icon, name, desc, accent, _) in enumerate(self.items):
            ry = y + 1 + i * gap + gap - 1
            if self.items[i] is QUIT:
                ry = y + 1 + (rows - 1) * gap + gap - 1      # quit always sits at the bottom
            accent = T[accent]
            ix = bx + off
            if i == self.sel:
                buf.fill(bx + 2, ry, box_w - 4, 1, T.surface0)
                bob = int((math.sin(t * 6) + 1) / 2 + 0.5)
                buf.put(bx + 3 + bob, ry, "❯", accent, bold=True)
                buf.put(ix + 6, ry, icon, accent)
                buf.put(ix + 9, ry, name, accent, bold=True)
                buf.put(ix + 9 + len(name) + 2, ry, desc[: max(0, box_w - len(name) - 19 - off)], T.text)
            else:
                buf.put(ix + 6, ry, icon, lerp(accent, T.overlay, 0.4))
                buf.put(ix + 9, ry, name, T.text)
            buf.put(bx + box_w - 5, ry, str(i + 1), T.overlay)
        buf.box(bx, y, box_w, box_h + 2, T.surface1)   # drawn last so sliding text never pokes past it

        hint = f"h/l tabs · j/k move · enter pick · 1-{len(self.items)} jump · q quit"
        buf.put((w - len(hint)) // 2, min(h - 1, y + box_h + 3), hint[:w], T.overlay)
