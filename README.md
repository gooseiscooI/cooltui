# cooltui

A cozy truecolor toy box for your terminal. Pure Python, no dependencies.

```
python3 -m cooltui
```

Or install it as a command: `pipx install -e .` (or `uv tool install -e .`), then run `cooltui`.

Best in a truecolor terminal with a Nerd Font (Ghostty, kitty, WezTerm, …).

| scene     | keys                                                   |
|-----------|--------------------------------------------------------|
| menu      | `j/k` move · `enter`/`l` pick · `1-5` jump · `q` quit  |
| aquarium  | `f` fish · `j` jelly · `s` shark · `b` bubbles · `space` pause |
| fireplace | `j/k` heat · `h/l` wind                                |
| matrix    | just vibe                                              |
| snake     | `hjkl`/`wasd`/arrows · `space` pause · `r` retry       |

`q`/`esc` goes back to the menu from any scene.

## Adding a scene

1. Make `cooltui/scenes/yourthing.py` with a subclass of `Scene` (`resize`, `key`, `update`, `draw`).
2. Register it in `SCENES` in `cooltui/scenes/__init__.py`.

`draw(buf)` gets a `Buffer`: `buf.put(x, y, text, fg=(r,g,b), bg=(r,g,b))`, `buf.sprite(...)`, `buf.fill(...)`, `buf.box(...)`. Colors are RGB tuples; see the helpers in `cooltui/term.py` (`hexc`, `lerp`, `gradient`, `hsv`).
