# SPDX-License-Identifier: Apache-2.0
"""Repository-only exercise. These cases are independent of the policy CLI."""
import json
from pathlib import Path
import unittest

from research.handoff.replay import replay

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "research" / "handoff"


class Handoff(unittest.TestCase):
    def setUp(self):
        self.cases = json.loads((STUDY / "cases.json").read_text("utf-8"))
        self.html = (STUDY / "index.html").read_text("utf-8")

    def test_expected_results_and_positive_control(self):
        rows = replay(self.cases, self.html)
        self.assertEqual([name for name, _, agrees in rows if agrees], ["no-change"])
        self.assertEqual(len(rows), 6)
        self.assertEqual(len({case["disposition"] for case in self.cases}), 6)

    def test_embedded_data_cannot_drift(self):
        for changed in (self.html.replace(self.cases[0]["title"], "Different title"),
                        self.html + self.html, "<html></html>"):
            with self.assertRaises(ValueError):
                replay(self.cases, changed)

    def test_independent_answer_key(self):
        for index, case in enumerate(self.cases):
            for value in (False, None, 3, -1, (case["answer"] + 1) % 3):
                with self.subTest(case=case["id"], value=value), self.assertRaises(ValueError):
                    items = self.cases.copy()
                    items[index] = dict(case, answer=value)
                    replay(items, '<script id="cases" type="application/json">'
                           + json.dumps(items) + '</script>')

    def test_next_steps_are_static_and_precede_explanations(self):
        for target in ("jira-example", "blind-walkthrough"):
            url = f'https://haltseal.com/evaluate/#{target}'
            self.assertEqual(self.html.count(url), 1)
            self.assertLess(self.html.index('id="score"'), self.html.index(url))
            self.assertLess(self.html.index(url), self.html.index('id="results"'))
            self.assertIn(f'href="{url}" target="_blank" rel="noopener noreferrer"', self.html)
        self.assertIn('<noscript>', self.html)
        self.assertIn('by invitation', self.html.lower())

    def test_readme_separates_review_questions_from_custom_assessment(self):
        readme = (ROOT / "README.md").read_text("utf-8")
        self.assertIn("](https://haltseal.com/pricing/#workflow-review)", readme)
        self.assertIn("](https://haltseal.com/evaluate/?source=payment-control-lab#contact)", readme)
        self.assertIn("](https://haltseal.com/research/agent-authority/)", readme)
        self.assertIn("/research/handoff/index.html)", readme)

    def test_website_links_and_scope(self):
        for doc in [self.html, (ROOT / "README.md").read_text("utf-8"),
                    (STUDY / "README.md").read_text("utf-8")]:
            for anchor in ("jira-example", "blind-walkthrough"):
                self.assertIn("https://haltseal.com/evaluate/#" + anchor, doc)
        for term in ("fetch(", "localStorage", "sessionStorage", "atlassian.net", "<iframe",
                     "<form", "sendBeacon", "XMLHttpRequest", "api.atlassian.com"):
            self.assertNotIn(term, self.html)
        inventory = json.loads((ROOT / "release/public-files.json").read_text())
        names = ["tests/test_handoff.py"] + ["research/handoff/" + filename
                for filename in ("index.html", "README.md", "cases.json", "replay.py")]
        for name in names:
            self.assertNotIn(name, inventory["files"])
            self.assertIn(name, inventory["repository_only"])
