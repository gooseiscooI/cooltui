import argparse
import sys
import time

from . import settings, theme
from .menu import Menu
from .scenes import SCENES
from .term import Buffer, Term

FACTORIES = {e.key: e.cls for e in SCENES}
FADE_IN = 0.25     # seconds


def parse_args(argv):
    p = argparse.ArgumentParser(prog="cooltui", description="a cozy truecolor terminal toy box")
    p.add_argument("scene", nargs="?", help="jump straight into a scene (see --list)")
    p.add_argument("-s", "--scene", dest="scene_flag", metavar="SCENE", help="same as the positional arg")
    p.add_argument("-t", "--theme", choices=theme.NAMES, metavar="THEME",
                   help="theme for this run: " + ", ".join(theme.NAMES))
    p.add_argument("-l", "--list", action="store_true", help="list scenes and themes, then exit")
    args = p.parse_args(argv)
    args.scene = args.scene_flag or args.scene
    if args.scene and args.scene not in FACTORIES:
        p.error(f"unknown scene '{args.scene}' (try --list)")
    return args


def run(argv=None):
    args = parse_args(sys.argv[1:] if argv is None else argv)
    if args.list:
        width = max(len(e.key) for e in SCENES)
        print("scenes:")
        for e in SCENES:
            print(f"  {e.key:<{width}}  {e.desc}")
        print("\nthemes:\n  " + "\n  ".join(theme.NAMES))
        return
    settings.load()
    theme.use(args.theme or settings.get("theme"))
    try:
        with Term() as term:
            loop(term, args.scene)
    except KeyboardInterrupt:
        pass


def loop(term, start_scene=None):
    w, h = term.size()
    scene = FACTORIES[start_scene]() if start_scene else Menu()
    scene.resize(w, h)
    buf, prev = Buffer(w, h), Buffer(w, h)
    force = True
    last = time.monotonic()
    fade = 0.0                    # seconds since the last scene switch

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
                break             # don't feed the rest of a key burst to a scene that's leaving

        if scene.next:
            nxt, came_from = scene.next, type(scene)
            if nxt == "quit":
                return
            if nxt == "menu":
                scene = Menu(came_from=came_from)
            else:
                scene = FACTORIES[nxt]()
            scene.resize(w, h)
            dt = 0
            fade = 0.0

        scene.update(min(dt, 0.1))
        buf.clear()
        scene.draw(buf)
        fade += dt
        if fade < FADE_IN and settings.get("transitions"):
            buf.dim(0.15 + 0.85 * fade / FADE_IN)
        term.write(buf.render(prev, force))
        force = False
        buf, prev = prev, buf

        spare = 1 / scene.fps - (time.monotonic() - start)
        if spare > 0:
            time.sleep(spare)
