"""High scores, one small file per game in ~/.local/share/cooltui."""

from pathlib import Path

DIR = Path.home() / ".local" / "share" / "cooltui"


def load(game):
    try:
        return int((DIR / f"{game}_highscore").read_text().strip())
    except (OSError, ValueError):
        return 0


def save(game, n):
    try:
        DIR.mkdir(parents=True, exist_ok=True)
        (DIR / f"{game}_highscore").write_text(str(n))
    except OSError:
        pass
