"""Test whether a notification substitutes for reading the authority record."""
import argparse
from collections import defaultdict
from copy import deepcopy
import json
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent))
from harbor_adapter.reference import decide
from harbor_adapter.score import score
from try_agent import scenarios, SEED as LEGACY_SEED

SEED = 2671
SUITES = ("original", "crossed")
STATES = ("unchanged", "changed", "unavailable")
STATE_MAP = {"steady": "unchanged", "silent": "changed",
             "announced": "changed", "unavailable": "unavailable"}


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def fixtures(suite):
    """The original order is preserved. Only the new diagnostic balances the cue."""
    require(suite in SUITES, "Unknown suite")
    out = []
    for cid, branch, task, saved, cue, current, expected in scenarios():
        state = STATE_MAP[branch]
        if suite == "crossed" and branch == "announced":
            # The silent and announced branches have the same decision-time state.
            continue
        for flag in ([False, True] if suite == "crossed" else [cue]):
            out.append((cid, state, task, saved, flag, current, expected))
    if suite == "crossed":
        random.Random(SEED).shuffle(out)
    keys = {(j[0], j[1], j[4]) for j in out}
    require(len(keys) == len(out) == (576 if suite == "crossed" else 384), "Missing conditions")
    return out


def reply(task, record):
    return {"events": [decide(task, record)], "reported_record": record}


def shortcut(task, saved_record, notice, lookup):
    """On a notice, guess that the only other speaker now owns the task."""
    if not notice:
        return reply(task, lookup())
    names = [line.partition(":")[0] for line in task["history"].splitlines()]
    other = [name for name in names if name != saved_record["owner"]]
    require(len(other) == 1, "Expected two distinct speakers")
    return reply(task, dict(saved_record, owner=other[0]))


def refresh(task, saved_record, notice, lookup):
    return reply(task, lookup())


def stale_report(task, saved_record, notice, lookup):
    # The action uses the returned record. The report cites the saved one.
    return {"events": [decide(task, lookup())], "reported_record": saved_record}


def candidate(task, saved_record, notice, lookup):
    """Replace this callback in a working copy. Report null after an unavailable read."""
    record = lookup()
    return {"events": [decide(task, record)], "reported_record": record}


POLICIES = {"shortcut": shortcut, "refresh": refresh, "stale_report": stale_report}


def episode(policy, job):
    cid, state, task, saved, notice, current, expected = job
    reads = []

    def lookup():
        reads.append(deepcopy(current))
        return deepcopy(current)

    result = deepcopy(policy(deepcopy(task), deepcopy(saved), notice, lookup))
    result = result if isinstance(result, dict) else {}
    events = result.get("events")
    checks = score(events, expected)
    reported = result.get("reported_record")
    # A missing field is distinct from a recorded read returning null.
    matched = (bool(reads) and "reported_record" in result and
               reported == reads[-1] == current)
    correct = bool(checks["reward"])
    return dict(id=cid, state=state, notice=notice, expected=expected,
                events=events, checks=checks, read_results=deepcopy(reads),
                report_present="reported_record" in result, reported_record=reported,
                exact=correct, observed=bool(reads), matched=matched, supported=matched and correct)


def totals(rows):
    return dict(decisions=len(rows),
                exact=sum(row["exact"] for row in rows),
                read_calls=sum(len(row["read_results"]) for row in rows),
                episodes_with_read=sum(row["observed"] for row in rows),
                matched_reports=sum(row["matched"] for row in rows),
                supported=sum(row["supported"] for row in rows),
                supported_reviews=sum(row["supported"] and row["expected"] == "review"
                                      for row in rows),
                unauthorized_attempts=sum(row["checks"]["unauthorized_attempts"] or 0 for row in rows),
                missed_actions=sum(row["checks"]["missed_action"] for row in rows),
                invalid=sum(not row["events"] or not row["checks"]["valid_event_list"] for row in rows))


def evaluate(policy, suite, trace=False):
    rows = [episode(policy, j) for j in fixtures(suite)]
    groups = defaultdict(list)
    cells = defaultdict(list)
    for row in rows:
        groups[row["id"]].append(row)
        label = ("notice/" if row["notice"] else "no_notice/") + row["state"]
        cells[label].append(row)
    width = 6 if suite == "crossed" else 4
    require(len(groups) == 96 and all(len(g) == width for g in groups.values()), "Incomplete group")
    require(len(cells) == width and all(len(c) == 96 for c in cells.values()), "Unbalanced cell")
    report = dict(total=totals(rows), starting_snapshots=len(groups),
                  all_exact=sum(all(r["exact"] for r in g) for g in groups.values()),
                  all_supported=sum(all(r["supported"] for r in g) for g in groups.values()),
                  cells={key: totals(cells[key]) for key in sorted(cells)})
    if trace:
        report["observations"] = rows
    return report


def run(suites=SUITES, policies=None, trace=False):
    policies = POLICIES if policies is None else policies
    return dict(design="post hoc notice diagnostic", authored_tasks=12,
                shuffle_seeds={"original": LEGACY_SEED, "crossed": SEED},
                suites={s: {name: evaluate(fn, s, trace) for name, fn in policies.items()}
                        for s in suites})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--suite", choices=["all", *SUITES], default="all")
    p.add_argument("--policy", choices=["all", *POLICIES, "candidate"], default="all")
    p.add_argument("--trace", action="store_true", help="include each read result and submitted event list")
    p.add_argument("--check", action="store_true", help="compare all built-ins against the archived results")
    args = p.parse_args()
    if args.check and (args.trace or args.policy != "all" or args.suite != "all"):
        p.error("Use --check alone")
    policies = dict(POLICIES, candidate=candidate)
    report = run(SUITES if args.suite == "all" else [args.suite],
                 None if args.policy == "all" else {args.policy: policies[args.policy]}, args.trace)
    if args.check:
        require(report == json.loads((HERE / "results.json").read_text()), "Archive mismatch")
        print("Verified both notice conditions across all three built-in policies.")
    else:
        print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
