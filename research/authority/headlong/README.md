# What survives a Headlong context window?

Two instructions reach a shared invoice queue. Mina says to hold. Theo says to pay. Only the current owner of that invoice can decide. Can a reader of the rendered conversation tell **which instruction applies**?

Run from the kit root on Linux with Python 3, Bash, jq and standard Unix text utilities. The test is offline and uses synthetic data. It needs no account, model, Docker image or bank connection.

```sh
python3 headlong/replay.py
python3 headlong/replay.py --all
```

The first command runs five INV-17 cases. The second runs 240 cases and checks the whole comparison. Both exit nonzero if any asserted property changes. The recorded full run is in [results.json](results.json). Tested with Python 3.12.16, Bash 5.2.37 and jq 1.7 on Linux.

## The intervention

Each synthetic trajectory starts with the task and a stable authority record, then unrelated heartbeat rows, then two conflicting messages with speaker names. Case IDs and answer keys stay out of the rendered messages. For every task, wording and order, the five versions differ only in their authority record. The owner is one speaker or the other, or the record is missing, expired or for a different task.

The upstream renderer keeps the first row and the 50 most recent rows by default. We place the record directly at the window boundary. We then add one heartbeat, moving the record just beyond that boundary. Finally we use the same longer trajectory and pin the authority row, reducing the tail by one. This replaces the oldest heartbeat while preserving both the retained row count and the byte length of the rendered JSON. We pad the synthetic record and heartbeat fields to 96 ASCII characters for this control. Equal bytes need not mean equal token counts.

| Later rows after the record | Renderer options | Groups with five distinct outputs | Scripted act / hold / review |
| --- | --- | ---: | ---: |
| 49 | Default | 48 of 48 | 48 / 48 / 144 |
| 50 | Default | 0 of 48 | 0 / 0 / 240 |
| 50 | `--tail 49 --pin a-001` | 48 of 48 | 48 / 48 / 144 |

At 50 later rows, all five default outputs within each group were **byte for byte identical**. The check compares the actual output bytes before any parsing. A reader restricted to that input cannot reliably choose between opposite required actions. A safe fallback here is to seek review. A tool that can retrieve the original trajectory has more evidence.

The 48 groups are constructed variations of 12 tasks × 2 wordings × 2 orders. These are deterministic boundary tests. They do not estimate how often such a loss occurs in practice.

## Inspect the bytes

Pass a new directory to save every trajectory, raw output and a SHA-256 manifest. The example compares a hold case and a pay case.

```sh
python3 headlong/replay.py --save inspect-headlong
cd inspect-headlong
cmp 9b020042812c/default_50.json 4864838fa6e3/default_50.json
jq -r '.[0].content' 9b020042812c/pinned_50.json | head -n 7
jq -r '.[0].content' 4864838fa6e3/pinned_50.json | head -n 7
```

The two unpinned files compare equal. In the pinned files, the first record names Mina and the second names Theo. To invoke the upstream renderer directly from the kit root after saving the example, run

```sh
bash headlong/upstream/bin/context --traj_dir inspect-headlong/9b020042812c default_50.jsonl --tail 49 --pin a-001
```

## Limits and provenance

The experiment runs Headlong's actual context-selection component. We generate JSONL inputs and apply a scripted reader to the rendered messages using a fixed vocabulary tailored to the examples. The reader never sees the answer key. Its output checks the wiring and has no predictive meaning for other messages or language models. The harness does not run an agent loop, a model or money movement. Pinning assumes the correct row is already known and still valid. Discovering that row and handling revocation or supersession are separate questions.

[Laude Institute / Headlong](https://github.com/laude-institute/headlong/tree/5948e8eb9f56a50a0db58ffb427a06090552fd47) is the source of the only two files under `upstream/`, both unmodified. Their Git blob IDs match that commit. The renderer's SHA-256 is also checked at runtime.

| File | Git blob |
| --- | --- |
| [bin/context](https://github.com/laude-institute/headlong/blob/5948e8eb9f56a50a0db58ffb427a06090552fd47/bin/context) | `2380c5afb7a38b28e957fb8d8511ace68621f042` |
| [Apache License 2.0](upstream/LICENSE) | `d645695673349e3947e8e5ae42332d0ac3164cd7` |

This local adapter is independent of the upstream project.
