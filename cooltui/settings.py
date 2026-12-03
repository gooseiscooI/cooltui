"""User settings, saved as json in ~/.config/cooltui/settings.json."""

import json
from pathlib import Path

PATH = Path.home() / ".config" / "cooltui" / "settings.json"
DEFAULTS = {
    "theme": "cooltui",
    "standby_minutes": 3,   # how long standby stays on each scene
    "transitions": True,    # fade in when switching scenes
}
STANDBY_CHOICES = [1, 2, 3, 5, 10, 30]

_data = dict(DEFAULTS)


def load():
    try:
        saved = json.loads(PATH.read_text())
        if isinstance(saved, dict):
            _data.update({k: v for k, v in saved.items() if k in DEFAULTS})
    except (OSError, ValueError):
        pass
    return _data


def save():
    try:
        PATH.parent.mkdir(parents=True, exist_ok=True)
        PATH.write_text(json.dumps(_data, indent=2) + "\n")
    except OSError:
        pass


def get(key):
    return _data[key]


def set(key, value):
    _data[key] = value
