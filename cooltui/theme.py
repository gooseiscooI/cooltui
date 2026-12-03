"""Color themes. Everything UI-ish reads colors from `T` at draw time, so
switching themes (theme.use("nord")) changes the whole app instantly.

Roles, darkest to lightest: crust, mantle, base, surface0, surface1, overlay,
subtext, text. Accents: red, peach, yellow, green, teal, sky, blue, lavender,
mauve, pink."""

from .term import hexc

ROLES = ("crust mantle base surface0 surface1 overlay subtext text "
         "red peach yellow green teal sky blue lavender mauve pink").split()

THEMES = {
    "cooltui": "#0d0b17 #141123 #1a1530 #2a2540 #45475a #6c7086 #a6adc8 #cdd6f4 "
               "#f38ba8 #fab387 #f9e2af #a6e3a1 #94e2d5 #89dceb #89b4fa #b4befe #cba6f7 #f5c2e7",
    "catppuccin": "#11111b #181825 #1e1e2e #313244 #45475a #6c7086 #a6adc8 #cdd6f4 "
                  "#f38ba8 #fab387 #f9e2af #a6e3a1 #94e2d5 #89dceb #89b4fa #b4befe #cba6f7 #f5c2e7",
    "tokyo night": "#13141c #16161e #1a1b26 #292e42 #414868 #565f89 #a9b1d6 #c0caf5 "
                   "#f7768e #ff9e64 #e0af68 #9ece6a #73daca #7dcfff #7aa2f7 #b4f9f8 #bb9af7 #ff9ecd",
    "gruvbox": "#1d2021 #282828 #32302f #3c3836 #504945 #7c6f64 #bdae93 #ebdbb2 "
               "#fb4934 #fe8019 #fabd2f #b8bb26 #8ec07c #83a598 #458588 #d5c4a1 #d3869b #e3a1b5",
    "rose pine": "#151320 #191724 #1f1d2e #26233a #403d52 #6e6a86 #908caa #e0def4 "
                 "#eb6f92 #f6a878 #f6c177 #a3d9a5 #9ccfd8 #a5d8e6 #6fa3c7 #c4c0f0 #c4a7e7 #ebbcba",
    "nord": "#242933 #2e3440 #3b4252 #434c5e #4c566a #616e88 #d8dee9 #eceff4 "
            "#bf616a #d08770 #ebcb8b #a3be8c #8fbcbb #88c0d0 #81a1c1 #b8c5db #b48ead #d4a5c3",
}
NAMES = list(THEMES)


class Palette:
    def __init__(self):
        self.name = None
        self.use("cooltui")

    def use(self, name):
        if name not in THEMES:
            name = "cooltui"
        self.name = name
        for role, c in zip(ROLES, THEMES[name].split()):
            setattr(self, role, hexc(c))

    def __getitem__(self, role):
        return getattr(self, role)


T = Palette()


def use(name):
    T.use(name)
