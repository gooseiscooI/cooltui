"""Standby: cycles through the chill scenes like a screensaver. Any key exits."""

import random

from .. import settings
from .aquarium import Aquarium
from .base import Scene
from .fireplace import Fireplace
from .lavalamp import LavaLamp
from .life import Life
from .matrix import Matrix
from .rain import Rain
from .warp import Warp

PLAYLIST = [Aquarium, Fireplace, Rain, LavaLamp, Warp, Life, Matrix]
FADE = 1.2   # seconds to fade out (and again to fade in)


class Standby(Scene):
    def __init__(self):
        super().__init__()
        self.order = PLAYLIST[:]
        random.shuffle(self.order)
        self.idx = 0
        self.child = self.spawn(self.order[0])
        self.since = 0.0          # time on the current scene
        self.fading_out = False
        self.bright = 0.0         # fades in from black on start

    @staticmethod
    def spawn(cls):
        scene = cls()
        scene.show_hints = False
        return scene

    @property
    def fps(self):
        return self.child.fps

    @property
    def hold(self):
        return settings.get("standby_minutes") * 60

    def resize(self, w, h):
        super().resize(w, h)
        self.child.resize(w, h)

    def key(self, k):
        if k == "n":                         # skip to the next scene
            self.fading_out = True
        else:
            self.next = "menu"

    def update(self, dt):
        super().update(dt)
        self.since += dt
        if self.since > self.hold:
            self.fading_out = True
        if self.fading_out:
            self.bright -= dt / FADE
            if self.bright <= 0:
                self.idx = (self.idx + 1) % len(self.order)
                self.child = self.spawn(self.order[self.idx])
                self.child.resize(self.w, self.h)
                self.since, self.bright, self.fading_out = 0.0, 0.0, False
        else:
            self.bright = min(1.0, self.bright + dt / FADE)
        self.child.update(dt)

    def draw(self, buf):
        self.child.draw(buf)
        if self.bright < 1:
            buf.dim(max(0.0, self.bright))
