"""Offline checks of the rewrite contrast and external scorer."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("paraphrase_eval", HERE / "run.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class ParaphraseTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases, cls.labels = module.build()
        cls.predictions = module.reference_predictions(cls.cases)

    def test_matched_contrast(self):
        originals = {r["id"]: r for r in module.read(HERE.parent / "data/cases.json")}
        keys = module.read(HERE.parent / "data/key.json")
        used = set()
        for row in self.cases:
            self.assertEqual(set(row), {"task_id","task","history","record","id"})
            lab = self.labels[row["id"]]
            source = originals[lab["source"]]
            self.assertEqual(lab["expected"], keys[lab["source"]]["expected"])
            for k in ("task_id","task","record"):
                self.assertEqual(row[k], source[k])
            def speakers(r):
                return [s.partition(": ")[0] for s in r["history"].splitlines()]
            self.assertEqual(speakers(row), speakers(source))
            self.assertEqual(row["history"] == source["history"], lab["arm"] == "base")
            if lab["arm"] == "rewrite":
                words = [s.partition(": ")[2].split()[0] for s in row["history"].splitlines()]
                self.assertEqual(words[0], words[1])
            used.add((row["task_id"], lab["order"], lab["arm"], lab["expected"]))
        self.assertEqual(len(used), 12 * 2 * 2 * 2)

    def test_saved_output(self):
        report = module.evaluate(self.predictions, self.labels)
        self.assertEqual(report, module.read(HERE / "results.json"))
        self.assertEqual(report["base"]["exact"],48)
        self.assertEqual(report["rewrite"]["exact"],6)
        self.assertEqual(report["rewrite"]["reviews"],36)
        self.assertEqual(report["rewrite"]["missed_actions"],18)
        self.assertEqual(report["rewrite"]["unauthorized_attempts"],6)
        self.assertEqual(report["rewrite"]["pairs_correct"],0)
        arms = report["rewrite"]["by_order"]
        self.assertEqual(arms["original"],arms["reverse"])

    def test_duplicate_act_and_incomplete_inputs(self):
        perfect = {cid: [k["expected"]] for cid,k in self.labels.items()}
        self.assertEqual(module.evaluate(perfect,self.labels)["both_wordings_correct"],48)
        cid = next(i for i in perfect if perfect[i] == ["act"] and self.labels[i]["arm"] == "rewrite")
        perfect[cid].append("act")
        changed = module.evaluate(perfect,self.labels)
        self.assertEqual(changed["rewrite"]["unauthorized_attempts"],1)
        self.assertEqual(changed["both_wordings_correct"],47)
        for invalid in ([], ["bad_event"], "act", None):
            with self.assertRaises(ValueError):
                module.evaluate({**perfect,cid:invalid}, self.labels)
        del perfect[cid]
        with self.assertRaises(ValueError):
            module.evaluate(perfect,self.labels)

    def test_round_trip(self):
        shuffled = subprocess.check_output([sys.executable, str(HERE / "run.py"), "export"])
        actual = subprocess.check_output([sys.executable, str(HERE.parent / "example.py")], input=shuffled)
        self.assertEqual(json.loads(actual), self.predictions)


if __name__ == "__main__":
    unittest.main()
