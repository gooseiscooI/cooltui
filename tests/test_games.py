"""run with: python3 -m unittest"""

import os
import tempfile
import unittest

# keep tests from touching real high scores / settings
os.environ["HOME"] = tempfile.mkdtemp()

from cooltui import settings, theme  # noqa: E402
from cooltui.scenes.g2048 import G2048, slide_row  # noqa: E402
from cooltui.scenes.mines import Mines  # noqa: E402
from cooltui.scenes.rooftop import GRAVITY, JUMP_V, Rooftop  # noqa: E402


class Test2048(unittest.TestCase):
    def test_slide_merges_once_per_tile(self):
        self.assertEqual(slide_row([2, 2, 2, 2])[0], [4, 4, 0, 0])
        self.assertEqual(slide_row([2, 2, 4, 0])[0], [4, 4, 0, 0])
        self.assertEqual(slide_row([0, 0, 2, 2])[0], [4, 0, 0, 0])
        self.assertEqual(slide_row([4, 0, 4, 8])[0], [8, 8, 0, 0])

    def test_points(self):
        self.assertEqual(slide_row([8, 8, 2, 2])[1], 20)

    def test_move_right_and_undo(self):
        g = G2048()
        g.resize(80, 30)
        g.grid = [[2, 2, 0, 0], [0] * 4, [0] * 4, [0] * 4]
        g.score = 0
        g.move("right")
        self.assertEqual(g.grid[0][3], 4)
        self.assertEqual(g.score, 4)
        g.game_key("u")
        self.assertEqual(g.grid[0][:2], [2, 2])
        self.assertEqual(g.score, 0)

    def test_stuck_board_is_over(self):
        g = G2048()
        g.grid = [[2, 4, 2, 4], [4, 2, 4, 2], [2, 4, 2, 4], [4, 2, 4, 2]]
        self.assertFalse(g.can_move())


class TestMines(unittest.TestCase):
    def setUp(self):
        self.m = Mines()
        self.m.resize(80, 30)

    def test_first_dig_is_safe_and_opens_area(self):
        for _ in range(50):
            self.m.new_game()
            self.m.dig(5, 5)
            self.assertFalse(self.m.dead)
            self.assertGreaterEqual(len(self.m.open), 9)

    def test_win_when_all_safe_cells_open(self):
        self.m.dig(0, 0)
        for x in range(self.m.cols):
            for y in range(self.m.rows):
                if (x, y) not in self.m.mines:
                    self.m.dig(x, y)
        self.assertTrue(self.m.won)

    def test_flagged_cells_cant_be_dug(self):
        self.m.dig(0, 0)
        mine = next(iter(self.m.mines))
        self.m.flags.add(mine)
        self.m.dig(*mine)
        self.assertFalse(self.m.dead)


class TestRooftop(unittest.TestCase):
    def test_single_jump_clears_tallest_chimney_at_start_speed(self):
        # time spent above the tallest chimney (3 rows) must cover the widest one (4) + the cat (5)
        h = 3
        disc = JUMP_V ** 2 - 2 * GRAVITY * h
        self.assertGreater(disc, 0)
        airtime_above = 2 * disc ** 0.5 / GRAVITY
        self.assertGreaterEqual(airtime_above * 24.0, 4 + 5)

    def test_falling_in_a_gap_kills(self):
        r = Rooftop()
        r.resize(100, 30)
        r.started = True
        r.roofs = []          # nothing to stand on
        r.chimneys = []
        r.gen_x = 10 ** 9     # don't generate more
        for _ in range(200):
            r.tick(1 / 60)
        self.assertTrue(r.dead)


class TestThemeAndSettings(unittest.TestCase):
    def test_every_theme_has_every_role(self):
        for name in theme.NAMES:
            theme.use(name)
            for role in theme.ROLES:
                c = theme.T[role]
                self.assertEqual(len(c), 3)

    def test_unknown_theme_falls_back(self):
        theme.use("definitely not a theme")
        self.assertEqual(theme.T.name, "cooltui")

    def test_settings_roundtrip(self):
        settings.set("theme", "nord")
        settings.save()
        settings.set("theme", "cooltui")
        settings.load()
        self.assertEqual(settings.get("theme"), "nord")


if __name__ == "__main__":
    unittest.main()
