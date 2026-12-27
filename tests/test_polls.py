import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class DraftPollTests(unittest.TestCase):
    def test_polls_match_verified_card_options(self):
        source = json.loads((ROOT / "content/pilot.json").read_text(encoding="utf-8"))
        draft = json.loads((ROOT / "content/pilot-polls.json").read_text(encoding="utf-8"))
        lookup = {p["id"]: p for p in source["puzzles"]}
        self.assertEqual(draft["status"], "draft")
        self.assertEqual([p["puzzle_id"] for p in draft["polls"]],
                         ["BD-001", "BD-004", "BD-002", "BD-005", "BD-003", "BD-006"])
        for poll in draft["polls"]:
            with self.subTest(puzzle=poll["puzzle_id"]):
                puzzle = lookup[poll["puzzle_id"]]
                self.assertEqual(set(poll), {"puzzle_id", "revision", "question", "anonymous", "multiple", "options"})
                self.assertEqual(poll["revision"], puzzle["rev"])
                self.assertTrue(poll["anonymous"])
                self.assertFalse(poll["multiple"])
                self.assertEqual(poll["options"], [f"{i}. {label}" for i, label in enumerate(puzzle["options"], 1)])
                self.assertEqual(poll["question"], "Какой вариант верный?")
