import time

from .menu import Menu
from .scenes import SCENES
from .term import Buffer, Term

FACTORIES = {key: cls for key, _, _, _, _, cls in SCENES}
ORDER = [key for key, *_ in SCENES]


def run():
    try:
        with Term() as term:
            loop(term)
    except KeyboardInterrupt:
        pass


def loop(term):
    w, h = term.size()
    scene = Menu()
    scene.resize(w, h)
    buf, prev = Buffer(w, h), Buffer(w, h)
    force = True
    last = time.monotonic()

    while True:
        start = time.monotonic()
        dt, last = start - last, start

        nw, nh = term.size()
        if (nw, nh) != (w, h):
            w, h = nw, nh
            buf, prev = Buffer(w, h), Buffer(w, h)
            scene.resize(w, h)
            term.write("\x1b[0m\x1b[2J")
            force = True

        for k in term.keys():
            scene.key(k)

        if scene.next:
            nxt, came_from = scene.next, type(scene)
            if nxt == "quit":
                return
            if nxt == "menu":
                sel = next((i for i, k in enumerate(ORDER) if FACTORIES[k] is came_from), 0)
                scene = Menu(selected=sel)
            else:
                scene = FACTORIES[nxt]()
            scene.resize(w, h)
            dt = 0

        scene.update(min(dt, 0.1))
        buf.clear()
        scene.draw(buf)
        term.write(buf.render(prev, force))
        force = False
        buf, prev = prev, buf

        spare = 1 / scene.fps - (time.monotonic() - start)
        if spare > 0:
            time.sleep(spare)
