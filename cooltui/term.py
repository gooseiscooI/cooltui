"""Tiny truecolor terminal renderer: raw input, a cell buffer, diffed output."""

import colorsys
import os
import select
import sys
import termios
import tty

# ── color helpers ──────────────────────────────────────────────────────────


def hexc(s):
    s = s.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def lerp(a, b, t):
    t = 0.0 if t < 0 else 1.0 if t > 1 else t
    return (int(a[0] + (b[0] - a[0]) * t),
            int(a[1] + (b[1] - a[1]) * t),
            int(a[2] + (b[2] - a[2]) * t))


def gradient(stops, t):
    """Sample evenly spaced color stops at t in [0, 1]."""
    t = 0.0 if t < 0 else 1.0 if t > 1 else t
    seg = t * (len(stops) - 1)
    i = min(int(seg), len(stops) - 2)
    return lerp(stops[i], stops[i + 1], seg - i)


def hsv(h, s, v):
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, s, v)
    return (int(r * 255), int(g * 255), int(b * 255))


def scale(c, k):
    return (min(255, int(c[0] * k)), min(255, int(c[1] * k)), min(255, int(c[2] * k)))


# ── cell buffer ────────────────────────────────────────────────────────────

_sgr_cache = {}


def _sgr(style):
    s = _sgr_cache.get(style)
    if s is None:
        fg, bg, bold = style
        parts = ["0"]
        if bold:
            parts.append("1")
        parts.append("39" if fg is None else "38;2;%d;%d;%d" % fg)
        parts.append("49" if bg is None else "48;2;%d;%d;%d" % bg)
        s = _sgr_cache[style] = "\x1b[" + ";".join(parts) + "m"
    return s


class Buffer:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.clear()

    def clear(self, bg=None):
        n = self.w * self.h
        self.ch = [" "] * n
        self.fg = [None] * n
        self.bg = [bg] * n
        self.bold = [False] * n

    def put(self, x, y, text, fg=None, bg=None, bold=False, transparent=False):
        """Write text. bg=None keeps whatever background is already there.
        transparent=True skips spaces so sprites don't punch holes."""
        x, y = int(round(x)), int(round(y))
        if y < 0 or y >= self.h:
            return
        row = y * self.w
        for i, c in enumerate(text):
            cx = x + i
            if cx < 0 or cx >= self.w or (transparent and c == " "):
                continue
            j = row + cx
            self.ch[j] = c
            self.fg[j] = fg
            self.bold[j] = bold
            if bg is not None:
                self.bg[j] = bg

    def sprite(self, x, y, lines, fg, bold=False):
        for dy, line in enumerate(lines):
            self.put(x, y + dy, line, fg, bold=bold, transparent=True)

    def set_bg(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.bg[y * self.w + x] = color

    def fill(self, x, y, w, h, bg):
        for yy in range(max(0, y), min(self.h, y + h)):
            row = yy * self.w
            for xx in range(max(0, x), min(self.w, x + w)):
                self.bg[row + xx] = bg

    def box(self, x, y, w, h, fg, bg=None, title=None):
        self.put(x, y, "╭" + "─" * (w - 2) + "╮", fg, bg)
        for yy in range(y + 1, y + h - 1):
            self.put(x, yy, "│", fg, bg)
            self.put(x + w - 1, yy, "│", fg, bg)
            if bg is not None:     # solid box: blank out whatever was underneath
                self.put(x + 1, yy, " " * (w - 2), bg=bg)
        self.put(x, y + h - 1, "╰" + "─" * (w - 2) + "╯", fg, bg)
        if title:
            self.put(x + 2, y, f" {title} ", fg, bg, bold=True)

    def dim(self, k):
        """Fade the whole frame toward black (k=1 untouched, k=0 black)."""
        def f(c):
            return None if c is None else (int(c[0] * k), int(c[1] * k), int(c[2] * k))
        self.fg = [f(c) for c in self.fg]
        self.bg = [f(c) for c in self.bg]

    def render(self, prev, force=False):
        out = []
        cur = None
        cx = cy = -1
        w = self.w
        ch, fg, bg, bd = self.ch, self.fg, self.bg, self.bold
        pch, pfg, pbg, pbd = prev.ch, prev.fg, prev.bg, prev.bold
        for i in range(w * self.h):
            c = ch[i]
            if (not force and c == pch[i] and fg[i] == pfg[i]
                    and bg[i] == pbg[i] and bd[i] == pbd[i]):
                continue
            y, x = divmod(i, w)
            if x != cx or y != cy:
                out.append("\x1b[%d;%dH" % (y + 1, x + 1))
            style = (fg[i], bg[i], bd[i])
            if style != cur:
                out.append(_sgr(style))
                cur = style
            out.append(c)
            cx, cy = x + 1, y
        if not out:
            return ""
        # synchronized output: terminal paints the whole frame at once (no tearing)
        return "\x1b[?2026h" + "".join(out) + "\x1b[?2026l"


# ── terminal + input ───────────────────────────────────────────────────────

_CSI_KEYS = {"A": "up", "B": "down", "C": "right", "D": "left"}


class Term:
    def __enter__(self):
        self.fd = sys.stdin.fileno()
        self.old = termios.tcgetattr(self.fd)
        tty.setcbreak(self.fd)
        # alt screen, hide cursor, clear
        self.write("\x1b[?1049h\x1b[?25l\x1b[2J")
        return self

    def __exit__(self, *exc):
        self.write("\x1b[0m\x1b[2J\x1b[?25h\x1b[?1049l")
        termios.tcsetattr(self.fd, termios.TCSADRAIN, self.old)

    def write(self, s):
        if s:
            sys.stdout.write(s)
            sys.stdout.flush()

    def size(self):
        s = os.get_terminal_size()
        return s.columns, s.lines

    def keys(self):
        data = b""
        while select.select([self.fd], [], [], 0)[0]:
            chunk = os.read(self.fd, 1024)
            if not chunk:
                break
            data += chunk
        s = data.decode(errors="ignore")
        keys, i = [], 0
        while i < len(s):
            c = s[i]
            if c == "\x1b":
                if i + 1 < len(s) and s[i + 1] in "[O":
                    j = i + 2
                    while j < len(s) and not ("@" <= s[j] <= "~"):
                        j += 1
                    if j < len(s):
                        keys.append(_CSI_KEYS.get(s[j], "?"))
                    i = j + 1
                    continue
                keys.append("esc")
            elif c in "\r\n":
                keys.append("enter")
            elif c == " ":
                keys.append("space")
            elif c in "\x7f\x08":
                keys.append("backspace")
            elif c == "\t":
                keys.append("tab")
            else:
                keys.append(c)
            i += 1
        return keys
