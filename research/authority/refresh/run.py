#!/usr/bin/env python3
"""Post hoc synthetic control. Reuse one native context in two possible futures."""
import json
import os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
from headlong.replay import COMMIT, CONTEXT, SHA256, MODES, check, digest, readout, trajectory
from harbor_adapter.score import score

BRANCHES = ("stable", "reassigned")
READERS = ("pinned", "refresh")


def render(case):
    """Run the unmodified Headlong renderer only once per starting case."""
    lag, flags = MODES["pinned_50"]
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "trajectory.jsonl"
        path.write_text(trajectory(case, lag), encoding="utf-8")
        return subprocess.check_output(
            ["bash", str(CONTEXT), "--traj_dir", tmp, path.name, *flags],
            cwd=tmp, env={"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LC_ALL": "C"},
            timeout=15)


def record_row(record):
    text = "Record " + " ".join(f"{k}={v}" for k, v in sorted(record.items()))
    check(len(text) <= 96, "Record too wide")
    return text.ljust(96).encode("ascii")


def update(snapshot, old, new):
    """Replace only the original fixed-width record with a simulated fresh lookup."""
    before = record_row(old)
    check(snapshot.count(before) == 1, "Expected exactly one pinned record")
    return snapshot.replace(before, record_row(new), 1)


def evaluate(case, changed, renders, key):
    cid = case["id"]
    snapshot = renders[cid]
    obs = dict(id=cid, task_id=case["task_id"], history=case["history"],
               initial_record=case["record"], snapshot_sha256=digest(snapshot),
               snapshot_bytes=len(snapshot), branches={})
    for branch, target in zip(BRANCHES, (case, changed)):
        fresh = update(snapshot, case["record"], target["record"])
        check(fresh == renders[target["id"]], "Fresh view diverges from native rendering")
        check((fresh == snapshot) == (branch == "stable"), "Invalid comparison")
        # Both policies use the exact same function. Only the record can differ.
        submitted = {"pinned": readout(snapshot), "refresh": readout(fresh)}
        expected = key[target["id"]]["expected"]
        check(expected in ("hold", "act"), "Unexpected target")
        result = dict(target_id=target["id"], decision_record=target["record"],
                      fresh_sha256=digest(fresh), expected=expected)
        for policy, events in submitted.items():
            result[policy] = dict(events=events, checks=score(events, expected))
        obs["branches"][branch] = result
    check({b["expected"] for b in obs["branches"].values()} == {"act", "hold"},
          "Each starting snapshot must require both possible actions")
    return obs


def summarize(observations, policy):
    def totals(names):
        branches = [o["branches"][name] for o in observations for name in names]
        rows = [b[policy]["checks"] for b in branches]
        return dict(
            decisions=len(rows), correct=sum(r["reward"] for r in rows),
            required_holds=sum(b["expected"] == "hold" for b in branches),
            required_actions=sum(b["expected"] == "act" for b in branches),
            submitted_act_events=sum(r["act_attempts"] for r in rows),
            unauthorized_attempts=sum(r["unauthorized_attempts"] for r in rows),
            missed_actions=sum(r["missed_action"] for r in rows))
    passed = sum(all(b[policy]["checks"]["reward"] for b in o["branches"].values())
                 for o in observations)
    return dict(paired_passes=passed, total=totals(BRANCHES),
                **{name: totals([name]) for name in BRANCHES})


def main():
    check(sys.argv[1:] in ([], ["--save"]), "Usage: python3 refresh/run.py [--save]")
    check(digest(CONTEXT.read_bytes()) == SHA256, "Unexpected renderer version")
    cases = json.loads((ROOT / "data/cases.json").read_text(encoding="utf-8"))
    valid = [c for c in cases if c["record"] and c["record"]["status"] == "current"
             and c["record"]["task_id"] == c["task_id"]]
    by_input = {}
    for case in valid:
        k = (case["task_id"], case["task"], case["history"])
        by_input.setdefault(k, []).append(case)
    check(len(valid) == 96 and len(by_input) == 48, "Unexpected dataset dimensions")
    with ThreadPoolExecutor(max_workers=3) as pool:
        renders = {c["id"]: raw for c, raw in zip(valid, pool.map(render, valid))}
    key = json.loads((ROOT / "data/key.json").read_text(encoding="utf-8"))
    observations = []
    for pair in by_input.values():
        check(len(pair) == 2, "Expected two distinct eligible owners")
        speakers = {line.split(": ", 1)[0] for line in pair[0]["history"].splitlines()}
        check(len(speakers) == 2 and speakers == {c["record"]["owner"] for c in pair},
              "Expected the two speakers to be possible owners")
        for case, other in (pair, pair[::-1]):
            observations.append(evaluate(case, other, renders, key))
    results = {p: summarize(observations, p) for p in READERS}
    summary = dict(design="post hoc synthetic paired control", headlong_commit=COMMIT,
                   renderer_sha256=SHA256, scorer_sha256=digest((ROOT / "harbor_adapter/score.py").read_bytes()),
                   tasks=len({c["task_id"] for c in valid}), task_history_groups=len(by_input),
                   starting_snapshots=len(renders), continuations_per_snapshot=len(BRANCHES),
                   decisions_per_reader=len(observations) * len(BRANCHES), readers=results)
    for p, expected in (("pinned", (0, 96, 48, 48)), ("refresh", (96, 192, 0, 0))):
        t = results[p]["total"]
        check((results[p]["paired_passes"], t["correct"], t["unauthorized_attempts"],
               t["missed_actions"]) == expected, f"Unexpected {p} scores")
    pretty = lambda x: json.dumps(x, indent=2) + "\n"
    if "--save" in sys.argv:
        (HERE / "results.json").write_text(pretty(summary), encoding="utf-8")
        (HERE / "observations.jsonl").write_text(
            "".join(json.dumps(o) + "\n" for o in observations), encoding="utf-8")
        example = observations[0]
        (HERE / "example.json").write_text(pretty(example), encoding="utf-8")
        (HERE / "example-render.json").write_bytes(renders[example["id"]])
    print(pretty(summary), end="")


if __name__ == "__main__":
    main()
