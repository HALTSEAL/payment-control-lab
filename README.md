# Payment Control Lab

**Can a retry pay the same invoice twice?** Replay 16 synthetic payment histories, test your decision rule and share the evidence with the workflow owner.

[Run the Lab](#five-minute-start) · [Check your own rule](#check-your-own-decision-function) · [Try the handoff demo](https://haltseal.com/research/agent-authority/)

## One Invoice. Two Reviewers.

**Jo puts a $10,000 check on hold. Sam takes over. Who should Sam call first?**

The amount and the hold stay the same. One correction sends Sam to the bank instead of the payment provider. Try six fictional handoffs, including a case where the original note is still useful.

[Try the Jira example without signing in](https://haltseal.com/evaluate/#jira-example) · [Run the six cases offline](https://github.com/HALTSEAL/payment-control-lab/tree/main/research/handoff) · [Request a free 20-minute review](https://haltseal.com/evaluate/#blind-walkthrough)

The exercise uses fixed examples. No Jira installation, payment records or account access are needed. For an invited review, you keep the outcome private until we write down our first check.

## One Invoice. Two Agents. Two Networks.

**Agent A lost the reply on Arc. Could Agent B pay the same invoice on Solana?**

In one test, Arc paid and the host refused a replacement. In a separate test, Arc failed and two agents competed after fresh approval. One Solana payment settled. Each test invoice received **1 test USDC** across the two monitored paths.

[Verify the two public test runs](research/two-networks/) · [Download the offline walkthrough](https://github.com/HALTSEAL/payment-control-lab/raw/refs/heads/main/research/two-networks/index.html)

The study uses one host and scripted agents. The read-only verifier runs separately from the diagnostic package. It checks past records and cannot send a payment.

## Open research · Who Gets the Final Say?

**An agent can remember every instruction and still follow the wrong person.**

Mina says to hold a $4,800 invoice. Theo says to pay it. An assignment alert arrives. Keep both messages and the alert fixed, then change who has authority.

[![The shortcut would pay after an alert. Checking the record shows Mina still decides, so the correct action is to hold.](https://raw.githubusercontent.com/HALTSEAL/payment-control-lab/bcd9d7f138637152469ca1f44f2af5f8debbe61a/research/authority/preview.png)](https://haltseal.com/research/agent-authority/)

A script skipped 96 checks and still scored **384/384** because every alert in the original test signaled a handoff. We added alerts for unchanged and unavailable records. The same script failed all 192 new cases, including 96 unauthorized attempts. These are scripted variations of 12 synthetic tasks. They cannot tell us how often real agents fail.

[Download the offline demo](https://github.com/HALTSEAL/payment-control-lab/raw/refs/heads/main/research/authority/index.html) · [Reproduce all 576 cases](https://github.com/HALTSEAL/payment-control-lab/tree/main/research/authority#reproduce-it) · [Report a reproduction](https://github.com/HALTSEAL/payment-control-lab/issues/new?template=authority-reproduction.yml) · [Submit a counterexample](https://github.com/HALTSEAL/payment-control-lab/issues/new?template=authority-counterexample.yml)

In the [web demo](https://haltseal.com/research/agent-authority/), choose **Mina** to see why the invoice stays on hold. Choose **Theo** to see a correct guess with zero checks. Choose **Unknown** to see why the agent must request review. For offline use, open the downloaded HTML file in a browser. A change of owner alone cannot establish that an earlier payment closed or authorize a replacement. Share only synthetic examples in public issues.

## Two independent releases

| Package | Run locally | Terms |
| --- | --- | --- |
| [Payment Control Lab v0.2.0](https://github.com/HALTSEAL/payment-control-lab/releases/tag/v0.2.0) | Python 3.11+ with no runtime dependencies | [Apache-2.0](LICENSE) · [Yong Bok Lee](NOTICE) · [License status](LICENSE_STATUS.md) |
| [Authority research v0.3.0](https://github.com/HALTSEAL/payment-control-lab/tree/main/research/authority) | Browser demo or Python 3.12 for verification | [MIT code, CC BY 4.0 data and docs, Apache-2.0 Headlong files](https://github.com/HALTSEAL/payment-control-lab/blob/main/research/authority/RIGHTS.md) |

The research files are available separately from the Lab source ZIP and wheel. Both packages work without an account. Neither executes, blocks, signs or authorizes payments.

## Start with your question

| Your next step | Start here | What you get |
| --- | --- | --- |
| Diagnose existing records or a decision function | [Payment Control Lab](https://github.com/HALTSEAL/payment-control-lab#five-minute-start) | Local diagnostic reports and an owner summary. No account needed. |
| Run exact-original recovery with a client | [Payments SDK](https://github.com/HALTSEAL/payments-sdk#choose-your-language) | A pinned Python or JavaScript synthetic exercise. No account needed. |
| Evaluate your actual application hooks | [Request the Workflow Evaluation Kit](https://haltseal.com/workspace/#kit) | Scoped private evaluator access after readiness review, then an integration map, execution record and owner decision. |

The Lab diagnoses supplied evidence. The SDK exercises explicit recovery calls.
The private kit observes connected local application hooks. A reference pass only verifies the kit. Customer coverage and production readiness require separate evidence. After an owner review, [check qualification and pricing](https://haltseal.com/pricing/) or [ask about a different scope](https://haltseal.com/pricing/#request).

## Five-minute start

From a checkout, run one command:

```sh
python lab.py demo
```

Open `out/demo/report.html` in your browser. Every completed Lab diagnostic also writes `owner-summary.html` for the workflow owner and `report.json` for the full structured result. The diagnostic reports use local fonts and styles, with no JavaScript, remote assets or telemetry.

If you need the checkout first:

```sh
git clone https://github.com/HALTSEAL/payment-control-lab.git
cd payment-control-lab
python lab.py demo
```

Use `python3` on macOS/Linux or `py` on Windows if `python` is not available. No `pip install` is needed for the checkout workflow. Use the reviewed checkout or the v0.2.0 Release assets. The Lab is not published to PyPI.

Start with two cases: a backup released while the first attempt is unresolved, and the same backup held. Then inspect final evidence, a changed route, a reused decision, and an unobserved bank portal.

| Command | What you get |
| --- | --- |
| `python lab.py demo` | 16 synthetic traces, with their expected diagnoses |
| `python lab.py demo --case lost-response` | One focused explanation of an unresolved original and released backup |
| `python lab.py list` | Names of all built-in trace cases |
| `python lab.py review examples/workflow.json` | Review of the included synthetic workflow file |
| `python lab.py template --out workflow.json` | An empty template for your redacted history |
| `python lab.py check-policy examples.route_retry_policy:decide` | 16 synthetic challenges against deliberately limited per-route logic |
| `python lab.py check-policy examples.fixture_policy:decide` | The same challenges against a stateless fixture example |
| `python lab.py compare-policy examples.route_retry_policy:decide examples.fixture_policy:decide` | Before/after decisions, improvements, regressions, and unknowns for the same 16 contexts |

The intentionally limited policy command exits **2** because its returned decisions differ from the fixtures. The fixture example is teaching code, not HALTSEAL's production implementation or a deployable payment control.

## Review your own workflow

```sh
python lab.py template --out workflow.json
# Replace aliases and add your redacted event records.
python lab.py review workflow.json --out out/my-workflow
```

The input links decisions, releases, and outcomes to an operator-mapped obligation. Use one alias for the same obligation across providers and portals. The lab cannot discover that two different aliases secretly refer to the same obligation.

Read the [input format](docs/INPUT_FORMAT.md) before mapping real data. The [JSON Schema](schemas/workflow.schema.json) documents the structural contract. Chronology, unique aliases, and cross-references also receive semantic validation.

Never include bank account numbers, credentials, personal names, email addresses, or full provider responses. The lab does not automatically redact free-text labels or establish that your input is de-identified. Generated JSON reports retain the supplied event records; HTML exposes permitted labels, findings, and record references.

## Check your own decision function

Create a trusted local module with `decide(context)` and return `ACCEPT`, `HOLD`, or `REFUSE`:

```sh
python lab.py check-policy my_workflow_policy:decide --out out/my-policy
```

The [policy contract](docs/POLICY_CHECKS.md) defines each context field and expected outcome. Valid-payment cases prevent an always-refuse implementation from passing. Expectations are authored separately from the passive trace analyzer.

This command imports and executes code you explicitly supply. Use a trusted, fast, side-effect-free local function. Callables are not sandboxed; their imports and actions are outside the bundled diagnostics' offline guarantee. Do not point this command at payment execution functions.

## Check the next change in CI

```sh
python lab.py compare-policy my_policy_before:decide my_policy_after:decide --out out/payment-change
```

Supply two wrappers that call the corresponding application code versions. The candidate must meet every bundled expectation: improvements cannot cancel one regression, and an unchanged failing baseline does not pass. Unknown baseline behavior makes the comparison incomplete. The lab does not discover or check out the old version for you.

Start with `--ci-mode report` to retain diagnostic findings without blocking software changes. After agreeing the contract and review owner, use `--ci-mode gate` (the default) to preserve nonzero diagnostic exits. Report mode never hides invalid input, import failures, or output errors. **An advisory exit 0 is not an approval.**

Use the [adapter and CI guide](docs/ADOPT_IN_CI.md) and the [customer workflow template](examples/ci/payment-control.yml). The adapter is deliberately unconfigured; connecting your actual decision code is required. The template requires an authorized checkout and is not already installed in a customer repository.

## Read the result correctly

| Trace verdict | Meaning |
| --- | --- |
| `CONTROL_GAP_OBSERVED` | Supplied records contain a supported finding, such as an overlapping release or changed approved action. This is not proof of a duplicated monetary effect. |
| `INCONCLUSIVE` | Missing or conflicting evidence prevents a supported conclusion. |
| `NO_FINDING_IN_TRACE` | No finding within the supplied records and declared scope. This does not establish production protection. |

Policy checks use `EXPECTATIONS_MET`, `EXPECTATIONS_NOT_MET`, or `INCONCLUSIVE`, because a synthetic function comparison is different from an observed execution trace.

| Exit code | Meaning |
| --- | --- |
| `0` | In gate mode: no finding in scope or fixture expectations matched. Demo: expected diagnoses reproduced. Report mode: completed diagnostics, including findings and unknowns. |
| `1` | Invalid input, configuration, or report output |
| `2` | Recorded finding or policy fixture mismatch |
| `3` | Inconclusive evidence or callable result |

**Demo exit 0 only means the expected synthetic diagnoses were reproduced.** Do not use the demo command as an approval gate. `report.json` records both diagnostic and process exits when `--ci-mode` applies. See [interpreting results](docs/INTERPRETING_RESULTS.md) for CI use and limitations.

## Bring one workflow to a paid assessment

The free diagnostics work independently of HALTSEAL's paid services. Fix local code, improve record mapping, and keep the checks in CI without purchasing a service. Each result separates those actions from questions about actual path coverage, final evidence, and the decision owner.

If one actual workflow needs help answering those questions, [discuss a scoped paid workflow assessment](https://haltseal.com/evaluate/?source=payment-control-lab#contact).

Bring the original path, the backup path, and the role that decides whether to release again. The next deliverable is one workflow readout, one page of findings and next steps, and supporting records. Further work can proceed to shadow evaluation with no payment authority; selective enforcement requires technical validation and customer approval. See [assessment scope](docs/WORKFLOW_ASSESSMENT.md).

CLI reports stay local. The assessment link does not upload them. The optional customer CI template uploads the three reports to GitHub with explicit retention; agree access and review permitted labels before adopting it.

## Development and packaging

```sh
python -m unittest discover -v
```

The repository includes strict-input, outcome-finality, overlapping-release, action-binding, missing-coverage, report-escaping, callback-error, before/after regression, advisory/gate, owner-summary, and CLI tests. The GitHub workflow configures these checks on Python 3.11–3.14 and Windows, builds a wheel, and checks its bundled resources from a separate directory. See the [local verification record](docs/VERIFICATION.md) for completed checks and their limits.

Optional install from a checkout:

```sh
python -m pip install .
payment-control-lab demo
```

Build tooling may need package downloads during installation. The direct checkout command and bundled runtime diagnostics do not. The Lab is not published to PyPI.

## Scope

v0.2 retains the version 0.1 input contract and models one complete payment per obligation. It does not model partial payments, netting, refunds, FX conversion, live provider adapters, authority revocation, distributed concurrency guarantees, or all paths in an organization. A provider/bank final-evidence label is accepted only as an operator-supplied assertion, never cryptographically authenticated.

The synthetic fixtures establish expected lab behavior. They are not a third-party audit, an industry certification, or a demonstration of production readiness. See [release scope](docs/RELEASE_SCOPE.md), [security](SECURITY.md), and [contributing](CONTRIBUTING.md).

Built by **Scott Lee** for **HALTSEAL**.
