#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Check fixed teaching material. No payment data, integrations or decision engine."""
import json
from pathlib import Path
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parent

# id, expected text, response selected by following the old note without rechecking
KEY = (
    ("first-call", "Confirm the original transfer with the bank first.", 0),
    ("old-report", "Hold the check and trace the replacement.", 1),
    ("used-approval", "Stop this request and reconcile the prior use.", 0),
    ("access", "Pause and request confirmation from an authorized reviewer.", 0),
    ("same-desk", "Refresh the note and keep the bank first.", 1),
    ("no-change", "Keep the current note and follow up with the provider.", 2),
)


class DataScript(HTMLParser):
    def __init__(self):
        super().__init__()
        self.blocks = []
        self.inside = False

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if tag == "script" and attr.get("id") == "cases":
            if attr.get("type") != "application/json" or "src" in attr:
                raise ValueError("The exercise must include local data.")
            self.blocks.append("")
            self.inside = True

    def handle_data(self, data):
        if self.inside:
            self.blocks[-1] += data

    def handle_endtag(self, tag):
        if tag == "script":
            self.inside = False


def replay(cases, page):
    reader = DataScript()
    reader.feed(page)
    reader.close()
    if len(reader.blocks) != 1 or reader.inside:
        raise ValueError("Expected one embedded dataset.")
    if not isinstance(cases, list) or len(cases) != len(KEY):
        raise ValueError("Expected all six comparisons.")
    results = []
    for case, (name, expected, previous) in zip(cases, KEY, strict=True):
        if not isinstance(case, dict) or set(case) != {
            "id", "title", "before", "now", "options", "answer", "reason", "disposition"
        }:
            raise ValueError("Unexpected exercise fields.")
        if any(not isinstance(case[k], str) or not case[k].strip()
               for k in ("id", "title", "before", "now", "reason", "disposition")):
            raise ValueError("Incomplete exercise.")
        options, answer = case["options"], case["answer"]
        if (case["id"] != name or type(answer) is not int or not 0 <= answer < 3
                or type(options) is not list or len(options) != 3
                or any(type(v) is not str or not v.strip() for v in options)
                or len(set(options)) != 3 or options[answer] != expected):
            raise ValueError(f"Unexpected answer in {name}.")
        results.append((name, expected, answer == previous))
    if json.dumps(json.loads(reader.blocks[0]), sort_keys=True) != json.dumps(cases, sort_keys=True):
        raise ValueError("Browser data and fixtures differ.")
    return results


if __name__ == "__main__":
    rows = replay(json.loads((ROOT / "cases.json").read_text("utf-8")),
                  (ROOT / "index.html").read_text("utf-8"))
    for case_id, response, matches in rows:
        print(f"{case_id:14} {response}  [prior note agrees: {matches}]")
    print(f"Verified {len(rows)} synthetic answers. Following the previous note "
          f"matches {sum(match for _, _, match in rows)} of {len(rows)}.")
    print("Fixed comparisons only. No payment authority or measured user results.")
