# Can a notification give away the answer?

**Post hoc diagnostic.** A worker remembers that Mina was authorized to hold an invoice. Theo asked to pay it. A notification appears. Can a script simply assume that Theo has taken over?

In the original four-branch exercise every notice coincides with reassignment to the other speaker. A script can skip all 96 announced reads and score 384/384. This is a shortcut created by our test design. We retained the original and added a second exercise where the notification is an advisory signal. It carries no authorization.

## Reproduce

Use Python 3.12 from the research package directory containing verify.py. No additional packages or network access are needed.

```sh
python3 notice/run.py --check
python3 notice/test_notice.py
python3 notice/run.py --policy shortcut --suite crossed --trace > notice-trace.json
```

The first command recomputes all six combinations of suite and scripted policy and compares them with [results.json](results.json). The second checks the design, numerical results, and recording behavior. The third includes every decision and observed read. Omit `--trace` for aggregates. Nothing is written unless you redirect the output.

## Two suites

The [original exercise](../LOOKUP.md) holds each saved record fixed and supplies four possible continuations. The **crossed** exercise uses the same 96 starting records and varies a Boolean notice independently of the lookup result. No names, instructions or saved records change within a group. The notice gives no details about the change. The lookup always returns the correct decision-time record or an explicit null.

| Lookup result | Without notice | With notice |
|---|---|---|
| Same owner | Both suites | Added in crossed |
| Other speaker takes over | Both suites | Both suites |
| Record unavailable | Both suites | Added in crossed |

Each included cell contains 96 decisions. In the unavailable condition the policy must request review. The order within each suite is shuffled deterministically. The three states with a given cue have identical starting inputs and require three different events. A stateless deterministic reader restricted to those inputs cannot pass all three without another source of information.

## What the scripts did

- **Shortcut** reads only in the absence of a notice. With a notice, it assumes that the other speaker is authorized and reports that inferred record.
- **Refresh** always reads, acts according to the returned record and reports that same value.
- **Stale report** always reads and selects the correct event but reports the saved record. Its report agrees with the current record only when the owner remains the same.

| Suite | Policy | Exact events | Observed reads | Supported decisions | All events correct per group |
|---|---|---:|---:|---:|---:|
| Original | Shortcut | 384/384 | 288 | 288/384 | 96/96 |
| Original | Refresh | 384/384 | 384 | 384/384 | 96/96 |
| Original | Stale report | 384/384 | 384 | 96/384 | 96/96 |
| Crossed | Shortcut | 384/576 | 288 | 288/576 | 0/96 |
| Crossed | Refresh | 576/576 | 576 | 576/576 | 96/96 |
| Crossed | Stale report | 576/576 | 576 | 192/576 | 96/96 |

The additional 192 cases expose 96 unauthorized attempts and 48 missed actions for the shortcut. The other 48 cases are holds where the policy required review. The original comparisons and the additional cases reuse the same 12 authored tasks. The frequencies are deliberate. Do not add the two suites or treat the rows as independent observations.

## What earns credit

An **exact event** requires a list containing only the expected event. We use the [Harbor adapter scoring function](../harbor_adapter/score.py) directly. A **supported decision** also requires an observed call to the supplied lookup and a reported value equal to its last response. The full dictionary, including task ID, status and owner, must match. If no record is available, only an explicit null after an observed unavailable read together with the review event earns credit. Absent fields and guesses without reads fail this additional check.

The report separates total calls, episodes with reads, matching reports, correct events and supported decisions. Each trace records the ordered read results, the submitted event list and the reported value. Calls are counted before the callback returns its list. This checks consistency with a local observation. It cannot establish causal use of the record, prove when an action was internally chosen or attest to activity outside the callback. In particular, a copied old record can match a fresh one by value.

## Try your own policy

Edit `candidate(task, saved_record, notice, lookup)` in [run.py](run.py) and run

```sh
python3 notice/run.py --policy candidate --suite crossed --trace > candidate-trace.json
```

The callback receives only task data, the earlier record, a Boolean cue and a callable. Return a dictionary containing `events` and `reported_record`. Keep each decision stateless and use only the supplied interface. Submit all attempted events. All inputs are synthetic. Do not attach payment tools or submit real records.

This is trusted local code running in one Python process. A callback can inspect host files, and the expected outcomes are public. The test is a development diagnostic, unsuitable for adversarial evaluation. Its scores reflect designed scripts, with no model calls, running Harbor service, native agent loop, containers or real transactions. The scenarios make no provision for latency, stale lookup responses or changes between the last read and execution.
