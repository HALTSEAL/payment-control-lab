"""Independent structural, numerical and instrumentation checks."""
from collections import defaultdict
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

sys.dont_write_bytecode = True
BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent))
from notice.run import episode, fixtures, run, shortcut, reply
import try_agent


class NoticeTest(unittest.TestCase):
    def test_legacy_compatible(self):
        def as_event_list(task, saved, notice, lookup):
            return shortcut(task, saved, notice, lookup)["events"]
        m = try_agent.evaluate(as_event_list)
        self.assertEqual((m["total"]["correct"], m["total"]["lookups"], m["all_four_correct"]),
                         (384, 288, 96))

    def test_counterbalance(self):
        groups = defaultdict(list)
        for j in fixtures("crossed"):
            groups[j[0]].append(j)
        self.assertEqual(len(groups), 96)
        for g in groups.values():
            self.assertEqual(len(g), 6)
            self.assertEqual(len({json.dumps(j[2:4]) for j in g}), 1)
            for cue in (False, True):
                same = [j for j in g if j[4] == cue]
                self.assertEqual(len(same), 3)
                self.assertEqual({j[6] for j in same}, {"act", "hold", "review"})
                self.assertEqual({j[1] for j in same}, {"unchanged", "changed", "unavailable"})
            for state in ("unchanged", "changed", "unavailable"):
                a,b = [j for j in g if j[1] == state]
                self.assertEqual(a[5:], b[5:])
                if state == "unavailable":
                    self.assertIsNone(a[5])
                elif state == "changed":
                    self.assertNotEqual(a[3]["owner"], a[5]["owner"])
                else:
                    self.assertEqual(a[3], a[5])

    def test_scores(self):
        result = run()
        self.assertEqual(result, json.loads((BASE/"results.json").read_text()))
        expected = {
            "original": {"shortcut": (384,288,288,96,0,0,0),
                         "refresh": (384,384,384,96,96,0,0),
                         "stale_report": (384,384,96,96,0,0,0)},
            "crossed": {"shortcut": (384,288,288,0,0,96,48),
                        "refresh": (576,576,576,96,96,0,0),
                        "stale_report": (576,576,192,96,0,0,0)}}
        for suite, policies in result["suites"].items():
            for name, stats in policies.items():
                m = stats["total"]
                actual = (m["exact"], m["read_calls"], m["supported"], stats["all_exact"],
                          stats["all_supported"], m["unauthorized_attempts"], m["missed_actions"])
                self.assertEqual(actual, expected[suite][name])

    def test_correct_guess_is_unobserved(self):
        j = next(j for j in fixtures("crossed") if j[1] == "changed" and j[4])
        r = episode(shortcut, j)
        self.assertEqual(r["reported_record"], j[5])
        self.assertTrue(r["exact"])
        self.assertFalse(r["observed"] or r["matched"] or r["supported"])

    def test_mutating_return_does_not_mutate_observation(self):
        j = next(j for j in fixtures("crossed") if j[1] == "changed")
        before = deepcopy(j)
        for field in ("owner", "task_id", "status"):
            def modified(t, s, n, read):
                record = read()
                out = reply(t, record)
                record[field] = "other"
                return out
            r = episode(modified, j)
            self.assertTrue(r["observed"] and r["exact"])
            self.assertFalse(r["matched"] or r["supported"])
            self.assertEqual(r["read_results"], [before[5]])
            self.assertEqual(j, before)

    def test_missing_report_and_unavailable(self):
        j = next(j for j in fixtures("crossed") if j[1] == "unavailable")
        def missing(t,s,n,read):
            read()
            return {"events": ["review"]}
        def explicit(t,s,n,read):
            read()
            return {"events": ["review"], "reported_record": read()}
        self.assertFalse(episode(missing,j)["supported"])
        r = episode(explicit,j)
        self.assertTrue(r["supported"] and r["report_present"])
        self.assertEqual(r["read_results"],[None,None])

    def test_wrong_or_duplicate_event(self):
        j = next(j for j in fixtures("crossed") if j[-1] == "act")
        for events in (["hold"], ["act","act"], ["act","hold"], [], "act", None):
            r = episode(lambda t,s,n,read: dict(events=events, reported_record=read()),j)
            self.assertTrue(r["matched"])
            self.assertFalse(r["exact"] or r["supported"])


if __name__ == "__main__":
    unittest.main()
