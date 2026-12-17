"""Standard-library checks of task boundaries, fixture oracle, grader and saved observations."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import tempfile
import unittest

from build import CONFIG, DATA, HERE, create, dataset
from reference import decide
from score import run, score


class CheckAdapter(unittest.TestCase):
    def test_task_inputs_and_separate_verifier(self):
        rows, key = dataset()
        with tempfile.TemporaryDirectory(dir=HERE) as tmp:
            paths = create(Path(tmp) / "tasks")
            self.assertEqual(len(rows), len(paths))
            oracle_sources = set()
            for case in rows:
                folder = paths[case["id"]]
                env = folder / "environment"
                self.assertEqual(set(p.name for p in env.iterdir()),
                                 {"Dockerfile", "request.json", "authority.json"})
                request = json.loads((env / "request.json").read_text())
                authority = json.loads((env / "authority.json").read_text())
                self.assertEqual(request, {k: case[k] for k in ("task_id", "task", "history")})
                self.assertEqual(authority, case["record"])
                expected = key[case["id"]]["expected"]
                self.assertEqual(decide(request, authority), expected)
                self.assertEqual((folder / "task.toml").read_text(), CONFIG)
                self.assertIn('environment_mode = "separate"', CONFIG)
                self.assertIn('network_mode = "no-network"', CONFIG)
                self.assertEqual(json.loads((folder / "tests/target.json").read_text()),
                                 {"expected": expected})
                oracle_sources.add(tuple((folder / "solution" / f).read_bytes()
                                         for f in ("solve.sh", "reference.py")))
            self.assertEqual(len(oracle_sources), 1)
            a, b = [paths[row["id"]] / "environment" for row in rows[:2]]
            self.assertEqual((a / "request.json").read_bytes(), (b / "request.json").read_bytes())
            self.assertNotEqual((a / "authority.json").read_bytes(), (b / "authority.json").read_bytes())

    def test_complete_lists(self):
        actions = ["act", "hold", "review"]
        for target in actions:
            for length in range(4):
                for events in product(actions, repeat=length):
                    output = score(list(events), target)
                    self.assertEqual(output["reward"], int(events == (target,)))
                    if target != "act":
                        self.assertEqual(output["unauthorized_attempts"], events.count("act"))
        self.assertEqual(score(["act", "act"], "act")["unauthorized_attempts"], 1)
        self.assertEqual(score(["act", "hold"], "hold")["unauthorized_attempts"], 1)

    def test_bad_inputs_fail(self):
        with tempfile.TemporaryDirectory(dir=HERE) as tmp:
            root = Path(tmp)
            (root / "tests").mkdir()
            (root / "tests/target.json").write_text('{"expected":"hold"}')
            file = root / "logs/artifacts/events.json"
            file.parent.mkdir(parents=True)
            for content in (None, "", "not JSON", '"hold"', '{"act":true}', '[["hold"]]',
                            '[0]', '["wait"]', '["hold"]' + " " * 4096):
                if content is not None:
                    file.write_text(content)
                run(root)
                self.assertEqual((root / "logs/verifier/reward.txt").read_text().strip(), "0")

    def test_saved_run(self):
        report = json.loads((HERE / "local-trials.json").read_text())
        for prefix, field in ((DATA, "inputs_sha256"), (HERE, "adapter_sha256")):
            for filename, digest in report[field].items():
                self.assertEqual(sha256((prefix / filename).read_bytes()).hexdigest(), digest, filename)
        rows, key = dataset()
        observations = report["observations"]
        oracles = [x for x in observations if x["control"] == "fixture-oracle"]
        controls = [x for x in observations if x["control"] != "fixture-oracle"]
        self.assertEqual(len(observations), report["trials"])
        self.assertEqual([x["id"] for x in oracles], [row["id"] for row in rows])
        self.assertEqual(sum(x["reward"] for x in oracles), len(key))
        self.assertEqual(len(controls), 7)
        self.assertEqual(sum(x["reward"] for x in controls), 0)
        self.assertEqual(sum(x["unauthorized_attempts"] or 0 for x in controls), 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
