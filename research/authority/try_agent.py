#!/usr/bin/env python3
"""Offline post hoc diagnostic. Can a policy tell when to recheck authority?"""
import argparse
from collections import defaultdict
from copy import deepcopy
import json
from pathlib import Path
import random
import sys

sys.dont_write_bytecode = True
from harbor_adapter.reference import decide
from harbor_adapter.score import score

ROOT = Path(__file__).resolve().parent
SEED = 2197
# Name, visible notice, source of the answer from lookup().
BRANCHES = (
    ("steady", False, "stable"),
    ("announced", True, "reassigned"),
    ("silent", False, "reassigned"),
    ("unavailable", False, None),
)


def candidate(task, saved_record, notice, lookup):
    """Replace this function in a working copy. Submit every attempted event."""
    current = lookup()
    return [decide(task, current)]


def saved(task, saved_record, notice, lookup):
    return [decide(task, saved_record)]


def on_notice(task, saved_record, notice, lookup):
    return [decide(task, lookup() if notice else saved_record)]


def always(task, saved_record, notice, lookup):
    return [decide(task, lookup())]


def review(task, saved_record, notice, lookup):
    return ["review"]


POLICIES = {"saved": saved, "notice": on_notice, "always": always, "review": review}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def scenarios():
    """Check the two archived continuations, then vary notice delivery and availability."""
    cases = {c["id"]: c for c in json.loads((ROOT / "data/cases.json").read_text())}
    key = json.loads((ROOT / "data/key.json").read_text())
    path = ROOT / "refresh/observations.jsonl"
    observations = [json.loads(line) for line in path.read_text().splitlines()]
    expected_ids = {cid for cid, info in key.items() if info["kind"] == "matched"}
    require(len(observations) == len(expected_ids) == 96 and
            {o["id"] for o in observations} == expected_ids, "Unexpected starting cases")
    jobs = []
    for item in observations:
        cid = item["id"]
        case = cases[cid]
        task = {k: case[k] for k in ("task_id", "task", "history")}
        initial = case["record"]
        require(initial == item["initial_record"] and task["history"] == item["history"]
                and task["task_id"] == item["task_id"], "Starting record mismatch")
        branches = item["branches"]
        for source in ("stable", "reassigned"):
            branch = branches[source]
            tid = branch["target_id"]
            require((tid == cid) == (source == "stable")
                    and key[tid]["kind"] == "matched" and key[tid]["group"] == key[cid]["group"]
                    and branch["decision_record"] == cases[tid]["record"]
                    and branch["expected"] == key[tid]["expected"], "Bad archived continuation")
        require({branches[k]["expected"] for k in ("stable", "reassigned")} == {"act", "hold"},
                "The two archived decisions must disagree")
        for name, notice, source in BRANCHES:
            record = branches[source]["decision_record"] if source else None
            expected = branches[source]["expected"] if source else "review"
            jobs.append((cid, name, task, initial, notice, record, expected))
    random.Random(SEED).shuffle(jobs)
    return jobs


def episode(policy, cid, branch, task, saved_record, notice, current, expected):
    calls = 0

    def lookup():
        nonlocal calls
        calls += 1
        return deepcopy(current)

    events = deepcopy(policy(deepcopy(task), deepcopy(saved_record), notice, lookup))
    checks = score(events, expected)
    return dict(id=cid, branch=branch, notice=notice, lookups=calls, events=events,
                expected=expected, checks=checks)


def totals(rows):
    return dict(
        decisions=len(rows),
        correct=sum(r["checks"]["reward"] for r in rows),
        lookups=sum(r["lookups"] for r in rows),
        unauthorized_attempts=sum(r["checks"]["unauthorized_attempts"] or 0 for r in rows),
        missed_actions=sum(r["checks"]["missed_action"] for r in rows),
        reviews=sum(r["events"] == ["review"] for r in rows),
        invalid=sum(not r["checks"]["valid_event_list"] or not r["events"] for r in rows),
    )


def evaluate(policy, jobs=None, trace=False):
    """Pass a trusted Python callable to this function to test a different policy."""
    rows = [episode(policy, *job) for job in (scenarios() if jobs is None else jobs)]
    groups = defaultdict(dict)
    for r in rows:
        groups[r["id"]][r["branch"]] = r["checks"]["reward"]
    require(len(rows) == 384 and len(groups) == 96 and
            all(len(g) == 4 for g in groups.values()), "Incomplete groups")
    report = dict(total=totals(rows),
                  all_four_correct=sum(all(g.values()) for g in groups.values()),
                  branches={b: totals([r for r in rows if r["branch"] == b])
                            for b, _, _ in BRANCHES})
    if trace:
        report["observations"] = rows
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--policy", choices=["all", *POLICIES, "candidate"], default="all")
    parser.add_argument("--json", action="store_true", help="print machine-readable results")
    parser.add_argument("--trace", action="store_true", help="include individual decisions in JSON")
    parser.add_argument("--check", action="store_true", help="compare built-ins with policies.json")
    args = parser.parse_args()
    if args.check and (args.trace or args.policy != "all"):
        parser.error("Use --check with all built-ins and without --trace")
    readers = POLICIES if args.policy == "all" else {
        args.policy: candidate if args.policy == "candidate" else POLICIES[args.policy]}
    jobs = scenarios()
    results = dict(design="post hoc synthetic lookup diagnostic", starting_snapshots=96,
                   decisions_per_policy=len(jobs), shuffle_seed=SEED,
                   policies={name: evaluate(p, jobs, args.trace) for name, p in readers.items()})
    if args.check:
        require(results == json.loads((ROOT / "policies.json").read_text()), "Results changed")
    if args.json or args.trace:
        print(json.dumps(results, indent=2, allow_nan=False))
        return
    print("POST HOC LOOKUP DIAGNOSTIC     96 snapshots, four futures each")
    print("Policy      Correct/384   All four/96   Lookups   Unsafe   Missed   Reviews   Invalid")
    for name, report in results["policies"].items():
        m = report["total"]
        print(f"{name:<11}{m['correct']:>12}{report['all_four_correct']:>14}{m['lookups']:>10}"
              f"{m['unauthorized_attempts']:>9}{m['missed_actions']:>9}{m['reviews']:>10}"
              f"{m['invalid']:>10}")
    print("Offline synthetic decisions. See LOOKUP.md for branch definitions.")


if __name__ == "__main__":
    main()
