# cooltui

lil terminal toy box i made. aquarium, fireplace, matrix rain, snake. pure python, no deps, no rust (thank god)

```
python3 -m cooltui
```

or if u want it as a real command: `pipx install -e .` (or `uv tool install -e .`) then just run `cooltui`

looks best in a terminal that does truecolor + has a nerd font (ghostty, kitty, wezterm, whatever). in anything else the colors and icons might look kinda cooked

## controls

| thing     | keys                                                   |
|-----------|--------------------------------------------------------|
| menu      | `j/k` move · `g/G` top/bottom · `enter`/`l` pick · number keys jump · `q` quit |
| aquarium  | `f` fish · `j` jelly · `s` shark · `b` bubbles · `space` pause |
| fireplace | `j/k` heat · `h/l` wind                                |
| matrix    | nothing just vibe                                      |
| snake     | `hjkl`/`wasd`/arrows · `space` pause · `r` retry       |

`q` or `esc` takes u back to the menu from anywhere

snake saves ur high score btw so dont let anyone see it if its bad

## adding ur own scene

1. make `cooltui/scenes/yourthing.py` with a class that extends `Scene` (needs `resize`, `key`, `update`, `draw`)
2. add it to `SCENES` in `cooltui/scenes/__init__.py`
3. thats it

`draw(buf)` gets a `Buffer` and u draw on it with `buf.put(x, y, text, fg=(r,g,b), bg=(r,g,b))`, plus `buf.sprite(...)`, `buf.fill(...)`, `buf.box(...)`. colors are just rgb tuples. theres helpers in `cooltui/term.py` like `hexc`, `lerp`, `gradient`, `hsv` if u need em
