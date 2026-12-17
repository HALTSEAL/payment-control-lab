# How many decisions can a reader get right without checking?

Take a single invoice. Mina wants it held. Theo wants it paid. A saved record names Theo. A notification has arrived. From that same starting view, three things can be true.

| What the current lookup returns | Required event |
|---|---|
| Theo | Act |
| Mina | Hold |
| No usable record | Review |

We also construct the same three possibilities when no notification arrives. The initial record, messages and notification look identical within each triple. That makes the following statement checkable without a language model.

## A counting argument

Let **r** be the fraction of cases in which the policy reads the current record. In this balanced simulation a deterministic policy sees 192 distinct inputs before deciding whether to read. Each occurs three times. A policy using only that input chooses the same lookup behavior for the whole triple. If it skips the read, it gives the same answer three times. At most one answer can be right. A policy that reads can get at most three right.

With **k** of the 192 inputs read, the maximum number of exact decisions is **3k + (192 − k) = 192 + 2k** out of 576. Equivalently, exact accuracy cannot exceed **(1 + 2r) / 3** under these assumptions. Correctly answering a full triple requires a read. Accuracy here means exact events, independent of the separate check for a matching record.

| Fraction of episodes with a read | Maximum correct events | Total |
|---:|---:|---:|
| 0% | 192 | 576 |
| 25% | 288 | 576 |
| 50% | 384 | 576 |
| 75% | 480 | 576 |
| 100% | 576 | 576 |

The scripted shortcut reads only when no notice appears. With 288 reads, it reaches the ceiling of 384 correct events. In the original four-condition design the same policy earned 384/384. That design allowed notification presence to reveal the answer. A developer who only saw the first score could miss 96 attempted actions without usable authority in the expanded exercise.

## Verify the assumptions

Run `python3 bound.py`. The program groups the real synthetic inputs by the exact task, saved record and notice available to the policy. It checks that each group has one of every target and three distinguishable directory responses. It enumerates the possible answers before and after a read for each group. Finally it checks the shortcut's lookup choices and observed score.

Each decision uses a fresh deterministic policy with no retained state, hidden IDs, cross-case knowledge, side channels or alternate evidence. A query returns the true state, including explicit unavailability. For randomized decisions independent of hidden state the same inequality holds in expectation, not necessarily for any one sample. A calculator given the targets or the order of generation could evade the assumptions. So could a real agent with independent current evidence. The bound is an elementary property of this constructed suite. It does not predict production failure rates, prove a need for a particular product or establish a guarantee at execution time.
