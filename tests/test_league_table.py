import json
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from league_table.core import analyze, chart_svg, demo_data
from league_table.server import health
from league_table.web import PAGE

ROOT = os.path.join(os.path.dirname(__file__), "..")


class TestDemoTable(unittest.TestCase):
    def setUp(self):
        self.r = analyze(demo_data())

    def test_leader_and_shape(self):
        self.assertEqual(self.r["matches_played"], 14)
        self.assertEqual(len(self.r["table"]), 8)
        self.assertEqual([row["position"] for row in self.r["table"]], list(range(1, 9)))
        pts = [row["points"] for row in self.r["table"]]
        self.assertEqual(pts, sorted(pts, reverse=True))

    def test_points_math(self):
        for row in self.r["table"]:
            self.assertEqual(row["points"], 3 * row["won"] + row["drawn"])
            self.assertEqual(row["played"], row["won"] + row["drawn"] + row["lost"])
            self.assertEqual(row["gd"], row["gf"] - row["ga"])
            self.assertEqual(row["home"]["played"] + row["away"]["played"], row["played"])
            self.assertLessEqual(len(row["form"]), 5)

    def test_zones(self):
        zones = [row["zone"] for row in self.r["table"]]
        self.assertEqual(zones[0], "title")
        self.assertEqual(zones[1:3], ["continental", "continental"])
        self.assertEqual(zones[-2:], ["relegation", "relegation"])

    def test_goals(self):
        self.assertEqual(self.r["goals"], sum(
            m["home_goals"] + m["away_goals"] for m in demo_data()["matches"]))
        self.assertAlmostEqual(self.r["goals_per_match"],
                               round(self.r["goals"] / 14, 2))


class TestTiebreakers(unittest.TestCase):
    def test_head_to_head_breaks_full_tie(self):
        # A and B identical on points/wins/gd/gf; A beat B, so A ranks first
        # even though alphabetically B would also lose — use names where the
        # alphabetical order would flip it: "Zulu" beat "Alpha".
        data = {"teams": ["Zulu", "Alpha", "Mid", "Low"],
                "zones": {"title": 1, "continental": 0, "relegation": 1},
                "matches": [
                    {"home": "Zulu", "away": "Alpha", "home_goals": 1, "away_goals": 0},
                    {"home": "Alpha", "away": "Mid", "home_goals": 1, "away_goals": 0},
                    {"home": "Mid", "away": "Zulu", "home_goals": 1, "away_goals": 0},
                    {"home": "Zulu", "away": "Low", "home_goals": 2, "away_goals": 0},
                    {"home": "Alpha", "away": "Low", "home_goals": 2, "away_goals": 0},
                ]}
        table = analyze(data)["table"]
        # Zulu/Alpha: 6 pts, 2 wins, gd +2, gf 3. Zulu won the head-to-head.
        self.assertEqual([r["team"] for r in table[:2]], ["Zulu", "Alpha"])
        self.assertEqual(table[0]["h2h_points"], 3)

    def test_wins_before_goal_difference(self):
        data = {"teams": ["A", "B", "C", "D"],
                "matches": [
                    {"home": "A", "away": "D", "home_goals": 1, "away_goals": 0},
                    {"home": "D", "away": "A", "home_goals": 5, "away_goals": 0},
                    {"home": "B", "away": "C", "home_goals": 3, "away_goals": 3},
                    {"home": "B", "away": "C", "home_goals": 3, "away_goals": 3},
                    {"home": "B", "away": "C", "home_goals": 3, "away_goals": 3},
                ]}
        table = analyze(data)["table"]
        # A: 3 pts, 1 win, gd -4. B: 3 pts, 0 wins, gd 0. Wins come first.
        order = [r["team"] for r in table]
        self.assertLess(order.index("A"), order.index("B"))

    def test_two_points_for_a_win(self):
        data = demo_data()
        data["points_win"] = 2
        r = analyze(data)
        for row in r["table"]:
            self.assertEqual(row["points"], 2 * row["won"] + row["drawn"])


class TestMathematics(unittest.TestCase):
    def test_relegation_math(self):
        data = {"teams": ["Top", "Safe", "Doomed"],
                "zones": {"title": 1, "continental": 0, "relegation": 1},
                "matches": [
                    {"home": "Top", "away": "Doomed", "home_goals": 3, "away_goals": 0},
                    {"home": "Safe", "away": "Doomed", "home_goals": 3, "away_goals": 0},
                    {"home": "Top", "away": "Safe", "home_goals": 1, "away_goals": 0},
                    {"home": "Safe", "away": "Top", "home_goals": 2, "away_goals": 0},
                ],
                "remaining": [{"home": "Doomed", "away": "Top"}]}
        table = analyze(data)["table"]
        doomed = table[-1]
        self.assertEqual(doomed["team"], "Doomed")
        self.assertTrue(doomed["mathematically_relegated"])
        self.assertFalse(doomed["can_finish_first"])
        self.assertTrue(table[0]["can_finish_first"])


class TestValidationAndChart(unittest.TestCase):
    def test_errors(self):
        with self.assertRaises(ValueError):
            analyze({"teams": ["only"]})
        with self.assertRaises(ValueError):
            analyze({"teams": ["A", "A"]})
        with self.assertRaises(ValueError):
            analyze({"teams": ["A", "B"], "matches": [
                {"home": "A", "away": "A", "home_goals": 1, "away_goals": 0}]})
        with self.assertRaises(ValueError):
            analyze({"teams": ["A", "B"], "matches": [
                {"home": "A", "away": "Z", "home_goals": 1, "away_goals": 0}]})
        with self.assertRaises(ValueError):
            analyze({"teams": ["A", "B"], "zones": {"title": 1, "continental": 1,
                                                    "relegation": 1}})
        with self.assertRaises(ValueError):
            analyze({"teams": ["A", "B"], "points_win": 1, "points_draw": 1})

    def test_chart_deterministic(self):
        r = analyze(demo_data())
        self.assertEqual(chart_svg(r), chart_svg(r))
        self.assertIn("#22d3ee", chart_svg(r))
        self.assertTrue(chart_svg(r).rstrip().endswith("</svg>"))

    def test_health(self):
        self.assertEqual(health(), {"ok": True, "agente": "ara1798", "porta": 17980})


class TestTrilingual(unittest.TestCase):
    def _keys(self, start, end):
        i, j = PAGE.index(start), PAGE.index(end)
        return set(re.findall(r"(?m)^([a-z_]+):\"", PAGE[i:j]))

    def test_page_dictionaries(self):
        for needle in ('data-lang="en"', 'data-lang="pt"', 'data-lang="es"',
                       'localStorage.getItem("ara1798-lang")||"en"',
                       'localStorage.setItem("ara1798-lang"',
                       "document.documentElement.lang"):
            self.assertIn(needle, PAGE)
        en = self._keys("\nen:{\n", "\n},\npt:{")
        pt = self._keys("\npt:{\n", "\n},\nes:{")
        es = self._keys("\nes:{\n", "\n}};")
        self.assertGreaterEqual(len(en), 30)
        self.assertEqual(en, pt)
        self.assertEqual(en, es)
        self.assertNotRegex(PAGE, r"https?://(?!127\.0\.0\.1)")

    def test_readmes(self):
        for name in ("README.md", "README.pt-BR.md", "README.es.md"):
            with open(os.path.join(ROOT, name), encoding="utf-8") as fh:
                text = fh.read()
            others = [f for f in ("README.md", "README.pt-BR.md", "README.es.md")
                      if f != name]
            for needle in (*others, "assets/demo.gif", "127.0.0.1:17980"):
                self.assertIn(needle, text, f"{name} missing {needle}")


if __name__ == "__main__":
    unittest.main()
