# cooltui

lil terminal toy box i made. chill scenes (aquarium, fireplace, matrix rain) and games (snake, bricks, typefall). pure python, no deps, no rust (thank god)

```
python3 -m cooltui
```

or if u want it as a real command: `pipx install -e .` (or `uv tool install -e .`) then just run `cooltui`

looks best in a terminal that does truecolor + has a nerd font (ghostty, kitty, wezterm, whatever). in anything else the colors and icons might look kinda cooked

## controls

| thing     | keys                                                   |
|-----------|--------------------------------------------------------|
| menu      | `h/l`/`tab` switch tabs · `j/k` move · `g/G` top/bottom · `enter` pick · number keys jump · `q` quit |
| aquarium  | `f` fish · `j` jelly · `s` shark · `b` bubbles · `space` pause |
| fireplace | `j/k` heat · `h/l` wind                                |
| matrix    | nothing just vibe                                      |
| snake     | `hjkl`/`wasd`/arrows · `space` pause · `r` retry       |
| bricks    | `h/l`/`a/d`/arrows move · `space` launch · `p` pause · `r` retry |
| typefall  | just type the words · `backspace` drop target · `space` pause |

in the chill scenes `q` or `esc` takes u back to the menu. in games `esc` pauses and asks if u wanna continue or go back to the menu (`q` does nothing there, no more rage-quitting by accident)

the games save ur high scores btw (in `~/.local/share/cooltui`) so dont let anyone see them if theyre bad

## adding ur own scene

1. make `cooltui/scenes/yourthing.py` with a class that extends `Scene` (needs `resize`, `key`, `update`, `draw`)
2. add an `Entry` for it to the `chill` or `games` tab in `TABS` in `cooltui/scenes/__init__.py`
3. thats it

making a game instead? extend `Game` (also in `scenes/base.py`) and write `game_key`, `tick`, `render` instead of `key`, `update`, `draw`. u get the esc → continue/menu prompt for free. set a `finished` property so esc skips the prompt on ur game over screen

`draw(buf)` gets a `Buffer` and u draw on it with `buf.put(x, y, text, fg=(r,g,b), bg=(r,g,b))`, plus `buf.sprite(...)`, `buf.fill(...)`, `buf.box(...)`. colors are just rgb tuples. theres helpers in `cooltui/term.py` like `hexc`, `lerp`, `gradient`, `hsv` if u need em
