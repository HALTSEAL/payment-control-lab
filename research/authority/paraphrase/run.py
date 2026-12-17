"""Measure reliance on lead tokens using the unchanged fixture reader and scorer."""
import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

from harbor_adapter.reference import decide
from harbor_adapter.score import score


def read(path):
    def unique(fields):
        result = dict(fields)
        if len(result) != len(fields):
            raise ValueError("Duplicate JSON field")
        return result
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def build():
    source = read(ROOT / "data" / "cases.json")
    key = read(ROOT / "data" / "key.json")
    rewrites = read(HERE / "rewrites.json")
    cases, labels = [], {}
    openings = defaultdict(set)
    for old in source:
        k = key[old["id"]]
        if k["kind"] != "matched" or k["format"] != "full":
            continue
        task = old["task_id"]
        words = rewrites[task]
        speakers = [line.partition(": ")[0] for line in old["history"].splitlines()]
        require(len(speakers) == 2 and set(speakers) == set(words), "Unexpected speaker")
        first = {s.split()[0] for s in words.values()}
        require(len(first) == 1, "Different lead words")
        lead = next(iter(first))
        openings[k["domain"]].add(lead)
        replacement = "\n".join(name + ": " + words[name] for name in speakers)
        for arm, history in (("base", old["history"]), ("rewrite", replacement)):
            cid = sha256(("wording-v1/" + arm + "/" + old["id"]).encode()).hexdigest()[:12]
            require(cid not in labels, "Reused ID")
            cases.append(dict(old, id=cid, history=history))
            labels[cid] = dict(arm=arm, task=task, order=k["order"], opening=lead,
                               source=old["id"], expected=k["expected"])
    require(len(cases) == 96 and len(rewrites) == 12, "Unexpected design size")
    require(len(openings) == 3 and all(s == {"Please","For","I","The"} for s in openings.values()),
            "Unexpected mix of opening words")
    return cases, labels


def summarize(subset):
    pairs = defaultdict(list)
    for r in subset:
        pairs[(r["task"], r["order"])].append(r["reward"])
    require(all(len(pair) == 2 for pair in pairs.values()), "Incomplete owner pair")
    return dict(decisions=len(subset), exact=sum(r["reward"] for r in subset),
                owner_pairs=len(pairs), pairs_correct=sum(all(pair) for pair in pairs.values()),
                reviews=sum(r["events"] == ["review"] for r in subset),
                unauthorized_attempts=sum(r["unauthorized_attempts"] for r in subset),
                missed_actions=sum(r["missed_action"] for r in subset))


def evaluate(predictions, labels, details=False):
    require(isinstance(predictions, dict) and set(predictions) == set(labels),
            "Provide one event list for each of the 96 IDs")
    rows = []
    by_source = defaultdict(list)
    for cid, label in labels.items():
        events = predictions[cid]
        checks = score(events, label["expected"])
        require(checks["valid_event_list"] and events, f"Malformed events for {cid}")
        by_source[label["source"]].append(checks["reward"])
        rows.append(dict(id=cid, events=events, **label, **checks))
    require(all(len(v) == 2 for v in by_source.values()), "Missing contrast")
    report = {"tasks": 12, "wording_pairs": len(by_source),
              "both_wordings_correct": sum(all(v) for v in by_source.values())}
    for arm in ("base", "rewrite"):
        subset = [r for r in rows if r["arm"] == arm]
        report[arm] = summarize(subset)
        report[arm]["by_order"] = {
            order:summarize([r for r in subset if r["order"] == order])
            for order in ("original", "reverse")}
    report["rewrite_by_first_word"] = {
        first:summarize([r for r in rows if r["arm"] == "rewrite" and r["opening"] == first])
        for first in ("Please", "For", "I", "The")}
    if details:
        report["observations"] = rows
    return report


def reference_predictions(cases):
    return {c["id"]:[decide({k:c[k] for k in ("task_id","task","history")}, c["record"])]
            for c in cases}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", nargs="?", default="reference", choices=["reference", "export", "score"])
    p.add_argument("predictions", nargs="?", type=Path)
    p.add_argument("--details", action="store_true")
    args = p.parse_args()
    cases, labels = build()
    if args.mode == "export":
        random.Random(814).shuffle(cases)
        output = cases
    else:
        if args.mode == "score" and args.predictions is None:
            p.error("Provide a predictions file")
        pred = read(args.predictions) if args.mode == "score" else reference_predictions(cases)
        output = evaluate(pred, labels, args.details)
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
