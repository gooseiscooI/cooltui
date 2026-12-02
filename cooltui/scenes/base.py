from ..term import hexc


class Scene:
    """A screen. Set self.next to a scene key (or "menu" / "quit") to switch."""

    fps = 30
    min_size = (0, 0)     # (w, h) below which draw_too_small() kicks in

    def __init__(self):
        self.next = None
        self.t = 0.0
        self.w = self.h = 0

    def resize(self, w, h):
        self.w, self.h = w, h

    def key(self, k):
        if k in ("q", "esc"):
            self.next = "menu"

    def update(self, dt):
        self.t += dt

    def draw(self, buf):
        pass

    # ── helpers ──

    @property
    def too_small(self):
        return self.w < self.min_size[0] or self.h < self.min_size[1]

    def draw_too_small(self, buf):
        msg = [f"make me bigger pls ({self.w}x{self.h})",
               f"need at least {self.min_size[0]}x{self.min_size[1]}", "esc to go back"]
        buf.fill(0, 0, self.w, self.h, hexc("#11111b"))
        for i, line in enumerate(msg):
            buf.put((self.w - len(line)) // 2, self.h // 2 - 1 + i, line, hexc("#f38ba8") if i == 0 else hexc("#6c7086"))

    def banner(self, buf, lines, accent):
        """Centered popup box; first line is the title."""
        bw = max(len(l) for l in lines) + 8
        bh = len(lines) + 2
        bx, by = (self.w - bw) // 2, (self.h - bh) // 2
        buf.box(bx, by, bw, bh, accent, bg=hexc("#1e1e2e"))
        for i, line in enumerate(lines):
            buf.put(bx + (bw - len(line)) // 2, by + 1 + i, line,
                    accent if i == 0 else hexc("#cdd6f4"), bold=i == 0)


class Game(Scene):
    """A scene with a score to lose. esc opens a "continue? / back to menu" prompt
    (or goes straight to the menu once the game is over); q does nothing special.

    Subclasses implement game_key / tick / render instead of key / update / draw,
    and set `finished` while their game-over screen is showing."""

    PROMPT = ("continue", "back to menu")

    def __init__(self):
        super().__init__()
        self.prompt = None     # selected option index while the esc prompt is open

    @property
    def finished(self):
        return False

    def key(self, k):
        if self.prompt is not None:
            if k in ("up", "down", "j", "k", "w", "s", "tab", "left", "right", "h", "l", "a", "d"):
                self.prompt = 1 - self.prompt
            elif k in ("enter", "space"):
                if self.prompt == 1:
                    self.next = "menu"
                self.prompt = None
            elif k in ("esc", "c"):
                self.prompt = None
            elif k == "m":
                self.next = "menu"
        elif k == "esc":
            if self.finished or self.too_small:
                self.next = "menu"
            else:
                self.prompt = 0
        else:
            self.game_key(k)

    def update(self, dt):
        if self.prompt is None:      # the game is frozen while the prompt is up
            super().update(dt)
            self.tick(dt)

    def draw(self, buf):
        self.render(buf)
        if self.prompt is not None and not self.too_small:
            self.draw_prompt(buf)

    def game_key(self, k):
        pass

    def tick(self, dt):
        pass

    def render(self, buf):
        pass

    def draw_prompt(self, buf):
        bw, bh = 30, 9
        bx, by = (self.w - bw) // 2, (self.h - bh) // 2
        accent = hexc("#89b4fa")
        buf.box(bx, by, bw, bh, accent, bg=hexc("#1e1e2e"))
        title = "continue?"
        buf.put(bx + (bw - len(title)) // 2, by + 2, title, accent, bold=True)
        for i, label in enumerate(self.PROMPT):
            y = by + 4 + i
            if i == self.prompt:
                buf.fill(bx + 3, y, bw - 6, 1, hexc("#313244"))
                buf.put(bx + 5, y, "❯ " + label, hexc("#f9e2af"), bold=True)
            else:
                buf.put(bx + 7, y, label, hexc("#a6adc8"))
        hint = "j/k · enter · esc resume"
        buf.put(bx + (bw - len(hint)) // 2, by + bh - 1, f" {hint} "[: bw - 2], hexc("#6c7086"))
