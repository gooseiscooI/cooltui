# cooltui

lil terminal toy box i made. chill scenes to leave running and games to waste time on. pure python, no deps, no rust (thank god)

```
python3 -m cooltui
```

or if u want it as a real command: `pipx install -e .` (or `uv tool install -e .`) then just run `cooltui`

looks best in a terminal that does truecolor + has a nerd font (ghostty, kitty, wezterm, whatever). in anything else the colors and icons might look kinda cooked

## skipping the menu

```
cooltui fireplace          # straight into a scene
cooltui standby            # screensaver mode, put it on ur second monitor
cooltui snake -t nord      # pick a theme just for this run
cooltui --list             # every scene + theme
```

## whats in it

**chill:** standby (cycles thru all the chill ones), aquarium, fireplace, rain on a window, lava lamp, warp, game of life, matrix rain

**games:** snake, bricks, typefall, 2048, mines, rooftop (cat parkour, its original dont sue me)

**extras:** high scores, settings (themes, how long standby stays on each scene, fades on/off)

themes: cooltui, catppuccin, tokyo night, gruvbox, rose pine, nord. they change the menu + all the games. the chill scenes keep their own colors bc fire should look like fire

## controls

| thing     | keys |
|-----------|------|
| menu      | `h/l`/`tab` switch tabs · `j/k` move · `g/G` top/bottom · `enter` pick · number keys jump · `q` quit |
| standby   | `n` next scene · anything else goes back to the menu |
| aquarium  | `f` fish · `j` jelly · `s` shark · `b` bubbles · `space` pause |
| fireplace | `j/k` heat · `h/l` wind |
| rain      | nothing just vibe |
| lava lamp | `c`/`space` change color |
| warp      | `j/k` speed |
| life      | `r` reseed · `space` pause · `j/k` speed |
| matrix    | nothing just vibe |
| snake     | `hjkl`/`wasd`/arrows · `space` pause · `r` retry |
| bricks    | `h/l`/`a/d`/arrows move · `space` launch · `p` pause · `r` retry |
| typefall  | just type the words · `backspace` drop target · `space` pause |
| 2048      | `hjkl`/`wasd`/arrows slide · `u` undo · `r` restart |
| mines     | `hjkl` move · `space` dig (on a number it opens the rest around it) · `f` flag · `r` new board |
| rooftop   | `space`/`k` jump, press again in the air to double jump |

in the chill scenes `q` or `esc` takes u back to the menu. in games `esc` pauses and asks if u wanna continue or go back to the menu (`q` does nothing there, no more rage-quitting by accident)

high scores live in `~/.local/share/cooltui` and settings in `~/.config/cooltui/settings.json`. dont let anyone see the scores if theyre bad

## tests

```
python3 -m unittest
```

## adding ur own scene

1. make `cooltui/scenes/yourthing.py` with a class that extends `Scene` (needs `resize`, `key`, `update`, `draw`)
2. add an `Entry` for it to a tab in `TABS` in `cooltui/scenes/__init__.py`
3. thats it

making a game instead? extend `Game` (also in `scenes/base.py`) and write `game_key`, `tick`, `render` instead of `key`, `update`, `draw`. u get the esc → continue/menu prompt for free. set a `finished` property so esc skips the prompt on ur game over screen

`draw(buf)` gets a `Buffer` and u draw on it with `buf.put(x, y, text, fg=(r,g,b), bg=(r,g,b))`, plus `buf.sprite(...)`, `buf.fill(...)`, `buf.box(...)`. colors are just rgb tuples. use `T.red`, `T.text`, `T.crust` etc from `cooltui/theme.py` if u want it to follow the theme. theres also helpers in `cooltui/term.py` like `hexc`, `lerp`, `gradient`, `hsv`

if u add a chill scene, check `self.show_hints` before drawing key hints so they dont pop up in standby, and add it to `PLAYLIST` in `scenes/standby.py`
