# One Invoice. Two Reviewers.

A supplier asks about a missing transfer. Jo puts a replacement check on hold. By the time Sam takes over, one of the facts has changed. Would Sam still make the right first call using Jo’s note?

[Try the Jira example in your browser](https://haltseal.com/evaluate/#jira-example) · [Download the offline exercise](https://github.com/HALTSEAL/payment-control-lab/raw/refs/heads/main/research/handoff/index.html)

## Run a handoff drill

1. Open `index.html` in a browser. A local copy works offline with JavaScript enabled. Only the website links need a connection.
2. For each pair, choose the next step using the evidence available to Sam. Explain which fact mattered. Finish all six before reading the answer key.
3. Compare the first contact, the reason and what should happen to the previous note. An unchanged case checks that a usable note survives review.

To check the exercise in a full checkout with Python 3.11 or later, run these commands from the repository root.

```sh
python research/handoff/replay.py
python -m unittest tests.test_handoff -v
```

The replay checks that the embedded exercise matches the fixed data and expected answers. It compares the answer key with a shortcut that always follows the earlier note. The shortcut is deliberately simple. Its results do not estimate human error rates.

<details>
<summary>Answer key and assumptions</summary>

| Case | Key fact | Expected response |
| --- | --- | --- |
| First call | The original transfer is pending | Ask the bank first |
| Old report | The provider could still reissue | Replace the report and trace the replacement |
| Used approval | A separate record confirms use | Stop reuse even with zero potential overlap |
| Access | The second reviewer lacks the required evidence | Seek authorized confirmation |
| Same desk | Reissue information changed | Update the note even though the bank is still first |
| No change | The evidence and access are current | Keep the note and the hold |

</details>

## What this checks

These are six independent teaching examples for one full invoice per exercise. The two approvals in the zero-overlap comparison are alternatives. An amount is potential overlap in the example, never a measured saving. The provider behavior is fictional.

Jo and Sam are characters. No Jira users, shared receipts or permissions are provisioned. The Jira demonstration keeps synthetic use receipts separate per reviewer. The exercise does not read a bank, determine eligibility to pay, control payments or validate a customer's policy. The diagnostic CLI keeps its existing 16 histories and decision contract.

## Compare a case with us

[Request a free 20-minute review by invitation](https://haltseal.com/evaluate/#blind-walkthrough). Ask for two times without sending any files or case details. Use our fictional example or describe a closed case in general terms during the call. We write down who to ask, what to ask and why before you reveal the outcome. You keep the note.
