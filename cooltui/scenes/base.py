class Scene:
    """A screen. Set self.next to a scene key (or "menu" / "quit") to switch."""

    fps = 30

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
