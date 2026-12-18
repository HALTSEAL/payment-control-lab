# One Invoice. Two Agents. Two Networks.

**The payment went out. The reply never reached the agent. Can another agent pay the same invoice on a different network?**

In two runs, Agent B asked to pay on Solana after Agent A lost the reply on Arc. HALTSEAL held both requests. The next decision depended on which payment had actually reached the recipient and whether the host had issued a new approval.

| Separate test invoices · 18 December 2026 | Arc Testnet | Solana Devnet | Recipient total |
| --- | --- | --- | --- |
| 01 · Original paid | [1 credited](https://explorer.testnet.arc.io/tx/0xba0fe8209ac6ff26e431170e5bb6e1c369dd89d1e3dc294bf3de3604b9732cef) | 0 · replacement refused | **1 test USDC** |
| 02 · Original failed | [0 credited](https://explorer.testnet.arc.io/tx/0x2cae68733f8052f23f7160ef61264637b857b07effc98d1459ff9167b01686e5) | [1 credited after fresh approval](https://explorer.solana.com/tx/299Q8HqrTRXXhvrxK3wN6oTnN6Wy2pAuFRnodzwHedH6Y5x98ubLPpxLNpFYp6BXDzfw7vciquh8c8eFGuGnVYRf?cluster=devnet) | **1 test USDC** |

Each run had its own synthetic invoice and a limit of 1 test USDC. Both routes were funded. The table shows changes in recipient principal and excludes fees and account rent. There was no bridge. No production money moved.

[Download the offline walkthrough](https://github.com/HALTSEAL/payment-control-lab/raw/refs/heads/main/research/two-networks/index.html) · [Original record](evidence/original.json) · [Replacement record](evidence/replacement.json) · [Recorded RPC check](evidence/rpc-check.json)

Open the downloaded HTML file in a recent browser. Compare the outcomes, then change a balance in a temporary copy. With Web Crypto and Ed25519 support, the browser recomputes the pair digest and checks both outer signatures. The edited copy must fail. The browser makes no ledger calls.

## Reproduce the checks

Use Node 24. The first two commands after entering the folder run offline with Node built-ins. The last command uses curl to read public test networks. No installation, payment credentials, wallet or model key is needed beyond those tools.

```sh
git clone --depth 1 https://github.com/HALTSEAL/payment-control-lab.git
cd payment-control-lab/research/two-networks
node verify.mjs
node --test verify.test.mjs
node live.mjs
```

The result should show these two paths.

| Run | Host decisions in committed order | Recipient credit by network |
| --- | --- | --- |
| 01 | A accepted → B held → B refused | Arc 1 + Solana 0 |
| 02 | A accepted → B held → B held → A accepted → B held → B refused | Arc 0 + Solana 1 |

**What would change the conclusion?** The first Solana interval should have no new signatures on the three monitored accounts. The second should add the same single signature on each. Any departure requires investigation. A balance that disagrees with a receipt, an approval bound to another failure or a second winning request would also invalidate the reported result. The tests alter copies and exercise the checks beneath the fixed digest.

- [Offline verifier](verify.mjs) checks this exact pair, its signed requests and approvals, the process handoff, selected registry fields, reservations, transaction references, recorded transfers and balances. It also verifies the signed Solana message. It does not independently establish Arc consensus or prove inclusion in either ledger.
- [Live reader](live.mjs) first verifies the files. It then asks Arc Testnet via dRPC for receipts, transactions, balances and nonces. It queries Solana Devnet for the finalized parsed transfer and histories of both token accounts and the fee payer. These reads rely on public RPC providers. A timeout, reset, missing history or mismatch yields **no live verdict** and a nonzero exit. An offline pass cannot replace a live check.
- **Pair SHA-256** is `c525082ec307414f54aded33bb7d8164b6d98872361b52e09750dcae096dc4e7`. Strip the final newline from each file. Join the original and replacement bytes, in that order, with a single comma and wrap them in square brackets. Hash those bytes without a trailing newline. Preserve every numeric spelling, including large integers and decimals such as `19.0` and `1.0`. Compare with a copy you retained independently. The embedded test keys alone cannot authenticate the publisher.

## What happened on the host

1. **One host and two roles.** Two scripted Google ADK 2.11.0 sessions used host-bound tools. The original approval was for Arc only. HALTSEAL stored the original transaction identifier before submission. We deliberately discarded the response and killed A’s process before it could return a result. B used a different process. Unknown describes the host’s knowledge when B asked, even if Arc had already included the transfer.
2. **Original paid.** The host checked Arc by its stored hash. After it confirmed the credit, B’s next request was refused. The monitored Solana accounts had no new signatures during the first window.
3. **Original failed.** We deliberately exhausted the Arc gas limit. The transaction consumed the sender nonce and paid a fee. The receipt showed failure and no transfer logs, and the recipient balance was unchanged. B was still held on the old approval.
4. **New approval.** The host programmatically signed a Solana approval bound to the failed Arc observation. A and B competed in separate processes. A committed the reservation first. Only one replacement was submitted. A later request was refused.

### Where to inspect the evidence

| Question | Inspect | Limit |
| --- | --- | --- |
| Did the next agent inherit a fresh budget? | `history.decisions`, `history.reservations`, `initial`, `fresh` and `crash` inside each payload | The host recorded events. The agents used scripted models. |
| Did an active registry record authorize payment? | `plan.registry` records two active Concordium Testnet examples and a revoked control | Public records were fixtures. Their owners did not authenticate the local roles. No participation or endorsement is implied. |
| Did the Arc payment land? | Blocks 78,023,293 and 78,023,513, receipt status, transfer logs, nonce and balance changes | Two event formats describe the same Arc credit. Count the recipient delta once. |
| Was a Solana replacement observed? | Finalized slot 534,515,881, mint, memo, TransferChecked amount, account deltas and signatures | Coverage is bounded to the listed addresses and slots. Other paths are outside this check. |

The Arc block intervals are (78,023,201, 78,023,334] and (78,023,437, 78,023,659]. The Solana slot intervals are (534,514,993, 534,515,255] and (534,515,442, 534,515,936]. Each interval excludes its starting point and includes its endpoint.

### A separate control held the request constant

B first used an Arc-only approval. Those two holds by themselves cannot isolate the effect of missing evidence. In a [separate local test](evidence/local-control.json), we supplied the same signed Solana approval proposal and the same signed B request to five copies of a synthetic journal.

| Stored outcome | Proposal activation | Decision |
| --- | --- | --- |
| Unknown | Rejected | HOLD |
| Failed with a different evidence digest | Rejected | HOLD |
| Failed with the matching digest | Not attempted | HOLD |
| Failed with the matching digest | Accepted | ACCEPT |
| Already paid | Rejected | REFUSE |

These five results are an internal observation only. They used supplied synthetic outcomes and reserved one slot in the fourth case. No network transaction was sent. The public kit reproduces the checks on the two recorded network runs. It excludes the private controller and cannot rerun the five local branches or send a new payment.

## Scope and feedback

This is a historical experiment with one trusted host, a local journal per invoice and two connected paths. The same project wrote the verifier and controller. There was no external audit, production qualification, guarantee across independent hosts or evaluation of autonomous model judgment. The Lab diagnostic package and Payments SDK keep their own release scope.

To [report a reproduction](https://github.com/HALTSEAL/payment-control-lab/issues/new), share the commit, Node version, which checks you ran and the first discrepancy. Distinguish unavailable history from a conflicting observation. Keep customer data, credentials, addresses unrelated to these runs and private logs out of public issues.
