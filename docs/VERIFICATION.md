# v0.2.0 verification record

This page records the October 2026 checks for [Payment Control Lab v0.2.0](https://github.com/HALTSEAL/payment-control-lab/releases/tag/v0.2.0). The current diagnostic license is documented in [LICENSE_STATUS.md](../LICENSE_STATUS.md). The [authority study](https://github.com/HALTSEAL/payment-control-lab/tree/main/research/authority) has a separate release, license record and verification procedure.

Local verification on October 3, 2026 used Python 3.12.14 on Linux. These checks establish the lab's behavior against its authored inputs and expectations. They do not establish production payment protection or independent customer reproduction.

| Check | Result |
| --- | --- |
| Private development regression suite | 147 tests passed, including distribution, artifact-integrity, fresh-history and current-owner publication regressions |
| Reviewed diagnostic source ZIP | 59 diagnostic files; private preparation records excluded; all 110 bundled diagnostic regressions passed in the fresh installation environment; local documentation links resolve inside the ZIP |
| Bundled trace demonstration | 16 of 16 expected diagnoses reproduced |
| Stateless example function | 16 of 16 independent expectations matched |
| Deliberately limited per-route example | Cross-route mismatches reported with exit 2 |
| Isolated wheel installation | Console and module entrypoints worked outside the checkout |
| Reviewed release wheel | Built in an empty directory from the reviewed ZIP; all 29 runtime files and the included status notice matched source hashes; every wheel RECORD entry verified |
| Disclosure boundary regression | Untracked-package and stale-build probes excluded; two repeated wheel builds with the same backend were byte-for-byte equal |
| Wheel resources | 29 packaged module/data files matched the tested source, including all 16 traces and the owner-summary module |
| Diagnostic exit codes | Findings 2; incomplete evidence 3; no finding 0; invalid input 1 |
| Before/after comparison | Repaired candidate: 11 improved, zero regressed, expectations met; reverse change: 11 regressed, exit 2 |
| CI modes | Advisory results retain mismatches and unknowns; default gate retains exits 2/3; configuration and output failures retain exit 1 |
| Customer adapter | An unbound adapter stays inconclusive in both modes; a customer's module loads from its application root outside the lab checkout |
| Customer CI template | Diagnostic and job-summary steps replayed locally for matching, mismatched, unbound, gate, invalid-import, and regressed-comparison cases; stale reports cleared |
| Report rendering | Full report and owner brief for nine results checked at 1440, 720, 390, and 320 CSS pixels: 72 screen/print layout checks |
| Report interaction and privacy | Keyboard disclosures worked; no document overflow, page errors, scripts, or external asset requests |
| Print layout | No document overflow in the same four layouts; nine owner briefs each rendered to one A4 page |
| Report bundle | Deterministic HTML/JSON/owner brief; output protection and ordinary write-failure rollback verified for all three files |

Browser checks used Chromium 153.0.8010.0. The owner brief and comparison report were also visually inspected at desktop and mobile widths. These are local checks, not a claim that every browser or device has been tested. Compact HTML truncates long labels; JSON retains the complete fields. One-page rendering of these nine bounded examples does not guarantee one-page output for arbitrary future inputs.

The customer CI exercise replayed its diagnostic and job-summary commands from a separate application root. It did not install a workflow in a customer's repository, test a private cross-repository checkout, or upload artifacts to GitHub. The template's reviewed-commit placeholder must be configured before adoption.

## Historical publication checks · October 2026

The original preview included 70 repository files. Its curated source ZIP included 61 paths. The preview passed 135 repository regressions. Those counts apply to that snapshot. The research directory and its review tools are excluded from the diagnostic source ZIP and wheel.

The preview also exercised publication under different owner and publisher configurations. Those mechanical checks did not establish ownership. The [license record](../LICENSE_STATUS.md), [notice](../NOTICE) and [published prerelease](https://github.com/HALTSEAL/payment-control-lab/releases/tag/v0.2.0) describe the released Lab.

The release manifest binds the source ZIP and wheel hashes alongside their file inventories. The verifier checks for changed assets, unsafe paths, duplicate records and unexpected dependencies. Obtain the manifest digest independently from the relevant release record before verifying a downloaded bundle.

The standalone and shared-shell website candidates passed eight local layouts each. The website integrity verifier passed 3,039 checks. See the historical hosted results below for the limits of these checks.

## Reproduce the core checks

```sh
python -m unittest discover -v
python lab.py demo
python lab.py check-policy examples.fixture_policy:decide
python lab.py compare-policy examples.route_retry_policy:decide examples.fixture_policy:decide
python lab.py check-policy examples.customer_adapter:decide --ci-mode report
```

The deliberately limited function is expected to exit 2:

```sh
python lab.py check-policy examples.route_retry_policy:decide
```

Build a wheel, install it into a fresh virtual environment, change to a directory outside the checkout, then run `payment-control-lab demo` and `python -I -m payment_control_lab demo`. This checks that bundled resources and entrypoints work without the source directory on the import path.

The GitHub workflow configures Python 3.11–3.14 on Linux and Python 3.12 on Windows. Its live Actions status is separate from this local verification record; do not infer that a hosted job ran from the presence of its YAML file.

## Hosted browser and platform verification

The Python matrix runs on Linux 3.11–3.14 and Windows 3.12. A separate development-only Chromium job reruns nine diagnostic results and their owner briefs at four widths: 72 screen/print layout combinations, keyboard disclosure/table checks, no scripts or external asset requests, and nine one-page A4 owner summaries. Synthetic screenshots, PDFs, and verification.json are retained as a GitHub artifact.

Read the [live Actions result](https://github.com/HALTSEAL/payment-control-lab/actions) for the exact commit. Local checks, hosted execution, and external customer reproduction are separate evidence categories. Browser tooling is installed only for development verification; users of the offline Python CLI do not need it.

## Historical hosted results · October 3, 2026

On October 3, 2026 the predecessor main commit [`728be69`](https://github.com/HALTSEAL/payment-control-lab/commit/728be69f057d09f4e2c35871c3a1fd8d85a8842d) passed all six [platform/report jobs](https://github.com/HALTSEAL/payment-control-lab/actions/runs/37140810002) and the [release-candidate job](https://github.com/HALTSEAL/payment-control-lab/actions/runs/37140809937). That hosted browser job also checked the pinned standalone website candidate from website main `09c9175`. These results apply only to those commits. Check the current Actions results before relying on a later build.

The website's own Quality and Live Edge jobs for `09c9175` ended without a runner assignment or any executed step. They are not recorded as passed. Its standalone/shared-shell developer candidate passed 16 local screen/print/enlarged-text layouts, theme controls, keyboard and no-script checks. The route was staged at the time. Those checks did not establish public deployment.
