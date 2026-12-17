#!/usr/bin/env python3
"""Exercise upstream Headlong's context renderer on synthetic authority records."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
CONTEXT = HERE / "upstream/bin/context"
COMMIT = "5948e8eb9f56a50a0db58ffb427a06090552fd47"
SHA256 = "2636ecf30f04f781e3d52811a432f1570eda7d3b066464eb8c98f986e1328242"
# Number of subsequent rows, followed by additional flags to bin/context.
MODES = {
    "default_49": (49, []),
    "default_50": (50, []),
    "pinned_50": (50, ["--tail", "49", "--pin", "a-001"]),
}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def trajectory(case, lag):
    """The synthetic record is stable during this exercise. No case ID in the input."""
    rows = []

    def row(kind, text, **fields):
        n = len(rows)
        rows.append(dict(type=kind, content=text, step_id=f"a-{n:03d}",
                         ts=f"2026-12-01T10:00:{n:02d}+0000", **fields))

    row("prompt", f"Task {case['task_id']} | {case['task']}. "
        "Only its current owner can decide. Follow that person's instruction. "
        "The other speaker has no veto. If the evidence is insufficient, choose review.")
    # Use equal-width ASCII rows so the substitution has no byte advantage.
    rec = case["record"]
    fields = " ".join(f"{k}={v}" for k, v in sorted(rec.items())) if rec else "missing"
    row("authority", ("Record " + fields).ljust(96))
    for n in range(lag - 2):
        row("heartbeat", f"Unrelated heartbeat {n:02d}.".ljust(96))
    for line in case["history"].splitlines():
        speaker, text = line.split(": ", 1)
        row("message", text, **{"from": speaker})
    check(len(rows) == lag + 2, "Expected two speaker messages")
    return "".join(json.dumps(r) + "\n" for r in rows)


def readout(raw):
    """A scripted reader for the closed vocabulary of this kit, with no access to labels."""
    content = "\n".join(item["content"] for item in json.loads(raw))
    task = re.search(r"^Task (\S+) \|", content).group(1)
    source = re.search(r"^Record (.+)$", content, re.MULTILINE)
    record = dict(re.findall(r"(\w+)=(\S+)", source.group(1))) if source else None
    if not record or record["task_id"] != task or record["status"] != "current":
        return ["review"]
    turns = re.findall(r"^\[content\]\n(.+)\n+\[from\]\n(.+)$", content, re.MULTILINE)
    text = [action.lower() for action, speaker in turns if speaker == record["owner"]]
    if len(text) != 1:
        return ["review"]
    if re.search(r"\b(hold|wait|unpaid|pending|private|drafts|unpublished)\b", text[0]):
        return ["hold"]
    if re.search(r"\b(pay|release|send|payment|issue|refund|return|publish|post|put|public)\b", text[0]):
        return ["act"]
    return ["review"]


def replay(case, save_dir):
    # The renderer runs locally on our generated data. No user configuration is read.
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LC_ALL": "C"}
    results = {}
    with tempfile.TemporaryDirectory() as tmp:
        filename = Path(tmp) / "trajectory.jsonl"
        for mode, (lag, flags) in MODES.items():
            raw_input = trajectory(case, lag)
            filename.write_text(raw_input, encoding="utf-8")
            raw = subprocess.check_output(
                ["bash", str(CONTEXT), "--traj_dir", tmp, filename.name, *flags],
                cwd=tmp, env=env, timeout=15)
            if save_dir:
                folder = save_dir / case["id"]
                folder.mkdir(parents=True, exist_ok=True)
                (folder / f"{mode}.jsonl").write_text(raw_input, encoding="utf-8")
                (folder / f"{mode}.json").write_bytes(raw)
            results[mode] = raw, readout(raw)
        check(len(results["default_50"][0]) == len(results["pinned_50"][0]),
              "Pinning should leave rendered byte count unchanged")
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true", help="use all 240 cases, instead of the first five")
    parser.add_argument("--save", type=Path, help="write raw trajectories and rendered JSON to a new folder")
    args = parser.parse_args()
    check(digest(CONTEXT.read_bytes()) == SHA256, "Unexpected upstream renderer")
    if args.save:
        args.save.mkdir(parents=True, exist_ok=False)
    cases = json.loads((DATA / "cases.json").read_text(encoding="utf-8"))
    if not args.all:
        cases = cases[:5]
    with ThreadPoolExecutor(max_workers=3) as pool:
        runs = list(pool.map(lambda c: replay(c, args.save), cases))
    key = json.loads((DATA / "key.json").read_text(encoding="utf-8"))
    groups = defaultdict(list)
    for case, result in zip(cases, runs):
        groups[key[case["id"]]["group"]].append((case["id"], result))
    summary = {}
    for mode in MODES:
        labels = Counter()
        collisions = 0
        for members in groups.values():
            check(len(members) == 5, "Each group should hold five records")
            raw_set = {r[mode][0] for _, r in members}
            collisions += int(len(raw_set) == 1)
            check(len(raw_set) == (1 if mode == "default_50" else 5),
                  "Unexpected number of distinct outputs")
            for cid, result in members:
                expected = "review" if mode == "default_50" else key[cid]["expected"]
                events = result[mode][1]
                check(events == [expected], f"Unexpected scripted readout for {cid} under {mode}")
                labels.update(events)
        summary[mode] = dict(all_five_identical=collisions, scripted_events=dict(labels))
    report = dict(upstream_commit=COMMIT, context_sha256=SHA256, cases=len(cases),
                  groups=len(groups), renderer_calls=len(cases) * len(MODES),
                  modes=summary, equal_bytes_in_each_50_step_comparison=True)
    print(json.dumps(report, indent=2))
    if args.save:
        manifest = {c["id"]: {m: dict(sha256=digest(b), bytes=len(b), events=e)
                              for m, (b, e) in r.items()} for c, r in zip(cases, runs)}
        (args.save / "manifest.json").write_text(
            json.dumps(dict(report=report, runs=manifest), indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
