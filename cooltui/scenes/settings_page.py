from .. import settings, theme
from ..term import lerp
from ..theme import T
from .base import Scene

SWATCH = ["red", "peach", "yellow", "green", "teal", "sky", "blue", "lavender", "mauve", "pink"]


class SettingsPage(Scene):
    def __init__(self):
        super().__init__()
        self.sel = 0

    def options(self):
        mins = settings.get("standby_minutes")
        return [
            ("theme", T.name, "h/l to cycle, applies instantly"),
            ("standby: switch every", f"{mins} min", "how long standby stays on each scene"),
            ("fade between scenes", "on" if settings.get("transitions") else "off", "little fade-in on every switch"),
        ]

    def change(self, d):
        if self.sel == 0:
            names = theme.NAMES
            name = names[(names.index(T.name) + d) % len(names)]
            theme.use(name)
            settings.set("theme", name)
        elif self.sel == 1:
            ch = settings.STANDBY_CHOICES
            cur = settings.get("standby_minutes")
            i = ch.index(cur) if cur in ch else 2
            settings.set("standby_minutes", ch[(i + d) % len(ch)])
        else:
            settings.set("transitions", not settings.get("transitions"))
        settings.save()

    def key(self, k):
        n = len(self.options())
        if k in ("q", "esc"):
            self.next = "menu"
        elif k in ("down", "j", "tab"):
            self.sel = (self.sel + 1) % n
        elif k in ("up", "k"):
            self.sel = (self.sel - 1) % n
        elif k in ("right", "l", "enter", "space"):
            self.change(1)
        elif k in ("left", "h"):
            self.change(-1)

    def draw(self, buf):
        w, h = self.w, self.h
        for y in range(h):
            buf.fill(0, y, w, 1, lerp(T.crust, T.base, y / max(1, h - 1)))
        opts = self.options()
        bw, bh = min(w - 4, 56), len(opts) * 3 + 6
        bx, by = (w - bw) // 2, max(1, (h - bh) // 2)
        buf.box(bx, by, bw, bh, T.surface1, bg=T.mantle, title="\U000f0493 settings")

        for i, (label, value, desc) in enumerate(opts):
            y = by + 2 + i * 3
            sel = i == self.sel
            if sel:
                buf.fill(bx + 2, y, bw - 4, 2, T.surface0)
                buf.put(bx + 3, y, "❯", T.mauve, bold=True)
            buf.put(bx + 5, y, label, T.text, bold=sel)
            val = f"‹ {value} ›" if sel else value
            buf.put(bx + bw - 4 - len(val), y, val, T.mauve if sel else T.subtext, bold=sel)
            buf.put(bx + 5, y + 1, desc[: bw - 8], T.overlay)

        # theme preview swatches
        sy = by + bh - 3
        sx = bx + (bw - len(SWATCH) * 4) // 2
        for i, role in enumerate(SWATCH):
            buf.put(sx + i * 4, sy, "███", T[role])

        hint = "j/k move · h/l change · q back (saves automatically)"
        buf.put((w - len(hint)) // 2, min(h - 1, by + bh + 1), hint[:w], T.overlay)
