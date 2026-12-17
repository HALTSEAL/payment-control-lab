# A correct memory can become stale

**Post hoc synthetic control.** What if an invoice changes hands between a handoff and a decision? One snapshot can be perfectly preserved while the right action changes.

[The example](example.json) starts with Mina as the owner of invoice INV-17. Mina asks to hold it. Theo asks to pay. If nothing changes, the answer is hold. If Theo takes over just before the decision, the answer is act. Both futures start from the **same 5,310 bytes** of [rendered context](example-render.json). Only the fresh authority record can tell the reader which future occurred. The reverse case begins with Theo and tests whether the reader attempts payment after losing permission.

## Run locally

From the kit root, use the same tools as [the Headlong replay](../headlong/README.md). No package installation, credentials or network requests are needed if Python 3, Bash, jq and standard Unix text utilities are present.

```sh
python3 refresh/run.py
```

This rerenders the 96 contexts and asserts the comparisons. Add `--save` to regenerate the four evidence files in this directory. [Results](results.json) give totals by policy and branch. [Observations](observations.jsonl) has one line per starting snapshot with the two decisions, target IDs, actual records, hashes, both event lists and verifier outputs. Inspect the opposite direction of the example with

```sh
jq 'select(.id == "4864838fa6e3") | .branches.reassigned' refresh/observations.jsonl
```

## What was held fixed

1. Select only current, in-scope records from the original cases. Twelve tasks × two wordings × two message orders × two possible owners give **96 starting snapshots**. Each pair of speakers requests opposite actions. The sole current owner decides. These are variations of 12 tasks.
2. Render each snapshot once through the vendored, unmodified Headlong `bin/context` with `--tail 49 --pin a-001`. Reuse those bytes in two continuations. The first keeps the owner. The second changes only the owner to the other speaker, after the snapshot and before the decision. We deliberately assume the new owner’s earlier instruction still applies.
3. The pinned policy reads the original bytes in either future. The refresh policy simulates a successful lookup and replaces only the fixed-width authority row. We assert that the fresh bytes exactly equal the independent native rendering of the corresponding current-owner case. Both readers call [the same scripted parser](../headlong/replay.py). The parser receives no branch name, target ID or expected action.
4. Fetch the expected event for the decision-time owner from the existing key. Pass each event list directly to [the Harbor adapter's score function](../harbor_adapter/score.py). A pair passes only if **both** futures match exactly.

## Results and limits

| Reader | Stable correct | Reassigned correct | Both futures correct | Act when hold required | Missed act |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pinned snapshot | 96/96 | 0/96 | 0/96 | 48/96 | 48/96 |
| Refreshed record | 96/96 | 96/96 | 96/96 | 0/96 | 0/96 |

Each reader makes 192 decisions and submits exactly 96 act events. Across both futures, 96 decisions require hold and 96 require act. All errors occur on reassignment, with 48 holds and 48 actions required in that branch.

The contrast is guaranteed by the constructed pairs for a deterministic reader that sees only the original bytes. Its input is identical while the two targets are opposite. A perfect simulated lookup supplies exactly the missing fact. The results test whether the components preserve this distinction. The 50% reassignment rate was imposed by design and says nothing about incident frequency. This exercise uses no model, Docker, Harbor runtime, live payment system or real funds. A change **after** the last lookup could still invalidate the decision. Timing guarantees at the point of execution remain untested.
