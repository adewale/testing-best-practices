# Audit method and interpretation

The inventory covers all 86 public repositories owned by adewale at the November 30 freeze. 61 qualified through creation, a push, or a pull request updated on or after January 1, 2025 (UTC). The latest pull request was checked across open, closed and merged states for each repository. The capture ran from 10:23:18 to 10:23:31 UTC. Forks and archived projects remained eligible. No repository in this group qualified exclusively through a pull request.

Each completed report has a dedicated GPT-6.2 Astra reviewer at maximum reasoning effort. Reviewers used version 0.3.5 of the testing-best-practices skill. They traced selected assertions to the code, callers and independent promise, then exercised affordable local checks. The skill's behavioral and state graders accept particular development fixtures. The evidence for a target project comes from that project's own entry points, scoped controls and reported source inspection. [Frozen audit guidance](https://github.com/adewale/testing-best-practices/tree/683cc411c3d1cb26b45f1b02fa6e8a30f84a2ff6/testing-best-practices)

The 26 skill files and the optional checker were frozen from the recorded Git objects before any later PR work. The optional finite state-map checker was applied to one compatible PDA trial. It compared the candidate printed by the CLI with the manifest seen by the downstream command and the real preparation status. A failed preparation, healthy/repair traces and intentionally unavailable telemetry returned different verdicts. [Trace controls](evidence/pda/state-check/receipt.log) · [Exact checker source](https://github.com/adewale/testing-best-practices/blob/683cc411c3d1cb26b45f1b02fa6e8a30f84a2ff6/research/state-machine-audit/check-state-map.py)

A qualifying repository push may be on any branch. The audit target is its frozen default branch. Open PR changes are additional context and are credited separately when their own commit was checked. The API receipts record the changed-file scope of 139 open PRs in this visibility group at their recorded heads. Reviewers checked plausible overlaps. Project reports identify proposed changes and overlapping work. Later merges, pushes, repository visibility changes and new pull requests fall outside the freeze.

Each report identifies the subset of a project examined. The source ledger uses Git blob identifiers. The repository's commit links preserve the version and line numbers of the source. The check records distinguish existing suite behavior from an independently added control and distinguish both from a hosted run.

GitHub returned exact-commit check runs for 47 of 61 projects and a default-branch Actions workflow run on the frozen commit for 45. The hosted snapshot queried up to 100 check runs, 20 exact-commit workflow runs and 12 recent branch runs. It retained job details for up to three distinct default-branch workflows. A job receipt records its conclusion at that revision. Each project report identifies what the job selected for the sampled assertion.

57 of 61 frozen commits match the November 26 test-quality audit. Reviewers compared the sampled behavior with that earlier report and the November 29 state audit where applicable. A repeated finding, a related mechanism and a mechanism unmatched in the inspected history answer different questions. Earlier findings outside this sample have unverified current status. The portfolio supplies no discovery-rate or model-improvement estimate.

The review budget was six to ten minutes per assigned project, with earlier completion allowed once the selected lifecycle or contract was settled. The source ledger and check entries describe the work performed. One check entry can cover several native assertions or process invocations. The portfolio did not instrument per-review inference cost.

## Reading the files

- `SYNTHESIS.md` reports observed defects, test gaps, positive controls, recommendations and scope. The corresponding `metrics.json` supplies the counts.
- `INDEX.md` summarizes every project. The corresponding `index.json` records coverage and findings.
- `QUEUE.md` and `queue.json` group proposed pull requests by whether they should be created, extended or deferred.
- `PRIOR.md` and `prior-crosswalk.json` account for the previous test-audit findings, including earlier findings the current sample did not recheck.
- `projects/` contains the source-linked per-project reports and their structured evidence, including check results, each frozen open PR head and complete changed-path list, and the ledger of opened source blobs.
- `evidence/` contains the retained local scripts and outputs selected by reviewers. The commands were run from a workspace containing pinned source and cached runtimes. Scripts that use those paths need equivalent local prerequisites when copied elsewhere. A focused runtime is documented in its own report.
- `inventory.json` includes the owned projects, eligibility decisions, frozen revisions and open pull requests under this packet's visibility. `snapshot-comparison.json` compares the default branches with the preceding reviews.

## Local replay layout

For a script that resolves source relative to its directory, place its pinned checkout or Git archive under `sources/PROJECT` in a fresh directory. Copy the project’s packet evidence directory into `evidence/public/PROJECT` beside `sources`. Run the selected command from that fresh directory with the runtime and local dependencies named in the project report. The Git archive must come from the recorded revision. Scripts that name workspace-specific executables or caches also need the equivalent paths or their documented overrides.

The PDA healthy trial passed from this layout after moving only its four pinned source blobs, its replay script and the local npm fixture. The trial exercised actual Git and manifest handling with offline install and typecheck substitutes. [PDA report](projects/pda.md)
