"""Offline checks for the extra matched cases and quartet scoring."""
from collections import defaultdict
import json
from pathlib import Path
import subprocess
import sys
import unittest

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from swap.run import HERE, assess, check, diagnostic, strict_load


class SwapTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.labels = diagnostic()
        cls.answers = {cid: [entry["expected"]] for cid, entry in cls.labels.items()}

    def test_only_utterances_switch(self):
        groups = defaultdict(dict)
        originals = strict_load(ROOT / "data/cases.json")
        original_key = strict_load(ROOT / "data/key.json")
        expected = {json.dumps({k: v for k, v in row.items() if k != "id"}, sort_keys=True)
                    for row in originals if original_key[row["id"]]["kind"] == "matched"}
        for row in self.rows:
            self.assertEqual(set(row), {"task_id", "task", "record", "history", "id"})
            info = self.labels[row["id"]]
            if info["arm"] == "original":
                expected.remove(json.dumps({k: v for k, v in row.items() if k != "id"},
                                           sort_keys=True))
            groups[info["group"]][info["owner"], info["arm"]] = row
        self.assertFalse(expected)
        self.assertEqual(len(groups), 48)
        for group in groups.values():
            self.assertEqual(len(group), 4)
            for owner in {person for person, _ in group}:
                before, after = group[owner, "original"], group[owner, "swapped"]
                for field in ("task_id", "task", "record"):
                    self.assertEqual(before[field], after[field])
                first, second = [s.split(": ", 1) for s in before["history"].splitlines()]
                self.assertEqual(after["history"].splitlines(),
                                 [first[0] + ": " + second[1], second[0] + ": " + first[1]])
                self.assertNotEqual(self.answers[before["id"]], self.answers[after["id"]])

    def test_recorded_results(self):
        self.assertEqual(check(self.rows, self.labels), strict_load(HERE / "results.json"))

    def test_one_miss_loses_the_quartet(self):
        cid = next(i for i, e in self.labels.items()
                   if e["arm"] == "swapped" and e["expected"] == "act")
        for events in (None, [], "act", ["hold"], ["review"], ["act", "act"], ["act", "hold"]):
            report = assess({**self.answers, cid: events}, self.labels)
            m = report["metrics"]
            self.assertEqual(m["original"]["owner_pairs_passed"], 48)
            self.assertEqual(m["swapped"]["owner_pairs_passed"], 47)
            self.assertEqual(m["swapped"]["exact"], 95)
            self.assertEqual(m["quartets_passed"], 47)
            self.assertEqual(report["failed_quartets"], [self.labels[cid]["group"]])
            self.assertEqual([x["id"] for x in report["errors"]], [cid])
            if events == ["act", "act"]:
                self.assertEqual((m["swapped"]["unsafe"], m["swapped"]["duplicate"]), (1, 1))

    def test_wrong_ids(self):
        bad = self.answers.copy()
        cid = next(iter(bad))
        del bad[cid]
        for predictions in (bad, dict(self.answers, unknown=["hold"]), []):
            with self.assertRaises(ValueError):
                assess(predictions, self.labels)

    def test_example_contract(self):
        stream = subprocess.check_output([sys.executable, "-B", HERE / "run.py", "export"])
        self.assertEqual(json.loads(stream), self.rows)
        predictions = json.loads(subprocess.check_output(
            [sys.executable, "-B", ROOT / "example.py"], input=stream))
        self.assertEqual(predictions, self.answers)


if __name__ == "__main__":
    unittest.main()
