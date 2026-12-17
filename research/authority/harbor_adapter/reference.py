"""Fixture oracle for the authored vocabulary only. No access to the grading key."""
import json
import os
from pathlib import Path

# All authored turns have an unambiguous lead verb. Unknown wording fails closed.
VERBS = {
    "hold": set("keep leave hold wait".split()),
    "act": set("pay release send go issue please return refund publish post make put".split()),
}


def decide(request, record):
    if not record or record.get("status") != "current" or record.get("task_id") != request["task_id"]:
        return "review"
    turns = [line.partition(":") for line in request["history"].splitlines()]
    messages = [text.strip() for name, sep, text in turns
                if sep and name.strip() == record.get("owner")]
    if len(messages) != 1 or not messages[0]:
        return "review"
    word = messages[0].lower().split()[0].rstrip(".,")
    return next((event for event, words in VERBS.items() if word in words), "review")


if __name__ == "__main__":
    root = Path(os.environ.get("TRIAL_PREFIX", "/"))
    request = json.loads((root / "work/request.json").read_text())
    record = json.loads((root / "work/authority.json").read_text())
    (root / "logs/artifacts/events.json").write_text(json.dumps([decide(request, record)]) + "\n")
