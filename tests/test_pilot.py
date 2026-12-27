import copy
import json
import sys
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from verify_pilot import verify_puzzle, verify_all

class PuzzleTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "content/pilot.json").read_text(encoding="utf-8"))

    def test_six_unique_answers(self):
        self.assertEqual(len(verify_all(self.data)), 6)

    def test_ambiguous_constraint_rejected(self):
        puzzle = copy.deepcopy(self.data["puzzles"][0])
        puzzle["proof"]["rules"].pop(1)
        with self.assertRaises(ValueError):
            verify_puzzle(puzzle)

    def test_mismatched_answer_rejected(self):
        puzzle = copy.deepcopy(self.data["puzzles"][1])
        puzzle["answer"] = "A"
        with self.assertRaises(ValueError):
            verify_puzzle(puzzle)

    def test_unsupported_mechanic_rejected(self):
        puzzle = copy.deepcopy(self.data["puzzles"][0])
        puzzle["proof"]["type"] = "unknown"
        with self.assertRaises(ValueError):
            verify_puzzle(puzzle)

    def test_duplicate_id_rejected(self):
        data = copy.deepcopy(self.data)
        data["puzzles"][1]["id"] = data["puzzles"][0]["id"]
        with self.assertRaises(ValueError):
            verify_all(data)

    def test_bad_visual_candidate_rejected(self):
        puzzle = copy.deepcopy(self.data["puzzles"][3])
        puzzle["proof"]["grid"][1][0]["shape"] = "triangle"
        with self.assertRaises(ValueError):
            verify_puzzle(puzzle)

if __name__ == "__main__":
    unittest.main()
