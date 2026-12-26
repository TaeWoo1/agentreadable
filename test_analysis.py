import unittest
from analyze import behavior, correct, load, score


class Regrade(unittest.TestCase):
    def setUp(self):
        self.rows = load()

    def test_unique_trials(self):
        self.assertEqual(len(self.rows), 60)
        self.assertEqual(len({(r["layout"], r["model"], r["trial"]) for r in self.rows}), 60)

    def test_trials_by_layout(self):
        for layout, expected in [("tabs", (21, 33)), ("both", (20, 20))]:
            self.assertEqual(score([r for r in self.rows if r["layout"] == layout]), expected)

    def test_exclusions(self):
        self.assertEqual(sum(correct(r) is None for r in self.rows), 7)

    def test_attempt_is_not_an_open(self):
        for action, expected in [("opened tab", (21, 21)), ("attempted other click", (0, 2)),
                                 ("no click", (0, 10))]:
            self.assertEqual(score([r for r in self.rows if behavior(r) == action]), expected)

    def test_both_fields_required(self):
        row = dict(excluded="", answer_usd="0.99", answer_type="on_demand")
        self.assertTrue(correct(row))
        self.assertFalse(correct(dict(row, answer_type="unknown")))
        self.assertFalse(correct(dict(row, answer_usd="0.57")))


if __name__ == "__main__":
    unittest.main()
