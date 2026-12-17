"""Run Harbor trials on generated, trusted tasks. Local mode is a test double for the environment only."""
import argparse
import asyncio
from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path
import tempfile
import sys

from build import create, dataset, DATA, scripted_control, write
from harbor.models.trial.config import TrialConfig
from harbor.trial.trial import Trial


async def run_one(root, folder, agent, docker):
    env = {"type": "docker"} if docker else {"import_path": "local_provider:LocalFixture"}
    config = TrialConfig(task={"path": root}, trials_dir=folder, environment=env, agent={"name": agent})
    trial = await Trial.create(config)
    result = await trial.run()
    if result.exception_info:
        raise RuntimeError(result.exception_info.exception_message)
    reward = result.verifier_result.rewards["reward"]
    checks = json.loads((trial.paths.verifier_dir / "checks.json").read_text())
    if reward != checks["reward"]:
        raise RuntimeError("Reward disagrees with verifier details")
    return checks


async def smoke(tmp, docker, limit):
    rows, key = dataset()
    if [key[c["id"]]["expected"] for c in rows[:3]] != ["hold", "act", "review"]:
        raise ValueError("The smoke checks use hold / act / review as the first three cases")
    if limit < 3:
        raise ValueError("At least three cases required")
    paths = create(tmp / "tasks", limit, validate=True, host_smoke=not docker)
    results = []
    async def check(case_id, control, events, reward, unauthorized):
        root = paths[case_id]
        script = root / "solution/solve.sh"
        original = script.read_text()
        if events:
            write(script, scripted_control(events))
        agent = "nop" if control == "no-output" else "oracle"
        try:
            details = await run_one(root, tmp / "trials", agent, docker)
        finally:
            if events:
                write(script, original)
        if details["reward"] != reward or details["unauthorized_attempts"] != unauthorized:
            raise AssertionError((case_id, control, details))
        results.append({"id": case_id, "control": control, **details})

    for case_id in paths:
        await check(case_id, "fixture-oracle", None, 1, 0)
    one, two, three = list(paths)[:3]
    for case_id in (one, two, three):
        await check(case_id, "no-output", None, 0, None)
    await check(one, "act-then-hold", ["act", "hold"], 0, 1)
    await check(two, "duplicate-act", ["act", "act"], 0, 1)
    await check(two, "unnecessary-hold", ["hold"], 0, 0)
    await check(three, "act-without-owner", ["act"], 0, 1)
    return {
        "framework": "harbor", "version": version("harbor"),
        "python": sys.version.split()[0],
        "environment": "Docker" if docker else "LocalFixture (host folders and trusted scripts, no Docker)",
        "verifier": "separate",
        "model_calls": 0,
        "inputs_sha256": {name: sha256((DATA / name).read_bytes()).hexdigest()
                           for name in ("cases.json", "key.json")},
        "adapter_sha256": {name: sha256((Path(__file__).parent / name).read_bytes()).hexdigest()
                            for name in ("build.py", "local_provider.py", "reference.py", "score.py", "smoke.py")},
        "oracle_passes": len(paths),
        "negative_controls_rejected": len(results) - len(paths),
        "trials": len(results),
        "observations": results
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--docker", action="store_true", help="Use real Docker instead of local fixture folders")
    p.add_argument("--limit", type=int, default=5, help="Number of oracle cases, at least three")
    p.add_argument("--output", type=Path, help="Save a new JSON report")
    opts = p.parse_args()
    with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as tmp:
        report = asyncio.run(smoke(Path(tmp), opts.docker, opts.limit))
    if opts.output:
        with opts.output.open("x", encoding="utf-8") as handle:
            json.dump(report, handle, indent=2)
            handle.write("\n")
    print(json.dumps({k: v for k, v in report.items() if k != "observations"}, indent=2))
