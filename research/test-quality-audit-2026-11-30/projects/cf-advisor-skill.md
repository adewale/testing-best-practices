# adewale/cf-advisor-skill

The documented ZIP command delivered SKILL.md and all 12 reference files. The troubleshooting instructions still ask for two installations, although the README supports either location alone. This reproduces the November 26 documentation finding. The repository is archived. Open PR #2 proposes a README banner directing readers to cfdoctor. No new PR is proposed.

Frozen default branch `main` at [`c5b1e314e9ea`](https://github.com/adewale/cf-advisor-skill/tree/c5b1e314e9eaed3de22c795bcf1ac9bb46707e7f).

## Reviewed scope

The complete frozen tree contains 16 blobs, comprising 15 Markdown files and .gitignore. Five documents were inspected for installation, packaging, host discovery, external documentation and example Worker testing. The archived bytes of all 13 skill payload files were checked. No repository-owned automated suite, workflow or grader appears in the tree. The Worker Vitest setup at references/development-lifecycle.md:83 belongs to a tutorial.

**Manual installation diagnostics** — README.md:35 checks the personal entry file. README.md:449 and README.md:452 ask a reader troubleshooting activation to list the personal and project paths.

Both commands ran locally against disposable, scoped copies. The frozen CI lookup returned zero exact-SHA check runs, zero exact-SHA workflow runs and zero recent main workflow runs.

**Web and mobile ZIP packaging** — README.md:70 runs zip -r cloudflare-skill.zip SKILL.md references/ from the repository root before manual upload.

The command exited 0 on a fresh copy. All 13 file members had the paths and Git blob IDs expected from the frozen tree.

**Manual skill discovery, routing and code-generation prompts** — README.md:84, README.md:94 and README.md:104 ask the user to inspect three Claude Code responses. SKILL.md:29 and SKILL.md:385 identify reference documents for the latter prompts.

The checkout supplies expected answers and approximate token counts. It contains no recorded host session or scored run. The prompts were unrun.

## Findings and retained proof

### The troubleshooting instructions reject either supported single-location installation

A complete installation at the user's chosen scope places cloudflare-advisor/SKILL.md under that scope's .claude/skills directory.

For the checks at README.md:449 and README.md:452, the personal/project ls exit codes were (0, 2) for personal-only and (2, 0) for project-only. Both valid layouts fail the prose expectation at README.md:455. Installing both yielded (0, 0). Removing the entry file from a personal-only copy yielded (2, 2). README.md:460 also calls the directory cloudflare, inconsistent with the installation commands.

Expected behavior comes from README.md:27 and README.md:49 give the two installation paths. README.md:61 tells the reader to choose a scope. The skill is named cloudflare-advisor at SKILL.md:2.

Keep the selected-path file check at README.md:35. If the instructions are reused in maintained documentation, check the chosen scope and use the documented directory name. No change is proposed for the archived repository.

History comparison — known replay — November 26 cf-advisor-skill-01 identified the same two-path requirement. The November 23 catalogue records two README-only PRs. Open PR #2, verified at bd72956b881a308a85cc50e364bd6a94030a6538, adds a successor banner to README.md and leaves this diagnostic untouched. The November 29 ChatRoom hibernation candidate concerns a separate example.

Evidence classification — witnessed, rejected allowed change.

[README.md L449](https://github.com/adewale/cf-advisor-skill/blob/c5b1e314e9eaed3de22c795bcf1ac9bb46707e7f/README.md#L449) [README.md L452](https://github.com/adewale/cf-advisor-skill/blob/c5b1e314e9eaed3de22c795bcf1ac9bb46707e7f/README.md#L452) [README.md L27](https://github.com/adewale/cf-advisor-skill/blob/c5b1e314e9eaed3de22c795bcf1ac9bb46707e7f/README.md#L27) [README.md L49](https://github.com/adewale/cf-advisor-skill/blob/c5b1e314e9eaed3de22c795bcf1ac9bb46707e7f/README.md#L49) [README.md L61](https://github.com/adewale/cf-advisor-skill/blob/c5b1e314e9eaed3de22c795bcf1ac9bb46707e7f/README.md#L61) [README.md L455](https://github.com/adewale/cf-advisor-skill/blob/c5b1e314e9eaed3de22c795bcf1ac9bb46707e7f/README.md#L455) [README.md L460](https://github.com/adewale/cf-advisor-skill/blob/c5b1e314e9eaed3de22c795bcf1ac9bb46707e7f/README.md#L460) [SKILL.md L2](https://github.com/adewale/cf-advisor-skill/blob/c5b1e314e9eaed3de22c795bcf1ac9bb46707e7f/SKILL.md#L2)

### The ZIP recipe includes every tracked reference at its documented path

A fresh bundle for manual upload contains the top-level SKILL.md and the references/ directory with its contents.

The exact README.md:70 command exited 0. Reading back the archive verified 13 file entries, with every path and unpacked Git blob ID matching the pinned SKILL.md and 12 references. This includes the documentation index read at SKILL.md:24 and the chat reference named at SKILL.md:385.

Expected behavior comes from README.md:68 names the payload. SKILL.md:14 and SKILL.md:15 describe the entry and reference layers. The complete frozen Git tree supplies the expected member paths and contents independently of zip.

Retain the documented recipe. Its local verification covers a fresh package. Claude's import and response behavior require a host session.

History comparison — no finding — the November 23 catalogue records merged PR #1 introducing the ZIP instructions. The November 26 validation checked the 12 reference paths in the source tree. This review checked the actual archive produced by that command.

Evidence classification — retained, positive control.

[README.md L70](https://github.com/adewale/cf-advisor-skill/blob/c5b1e314e9eaed3de22c795bcf1ac9bb46707e7f/README.md#L70) [README.md L68](https://github.com/adewale/cf-advisor-skill/blob/c5b1e314e9eaed3de22c795bcf1ac9bb46707e7f/README.md#L68) [SKILL.md L385](https://github.com/adewale/cf-advisor-skill/blob/c5b1e314e9eaed3de22c795bcf1ac9bb46707e7f/SKILL.md#L385) [SKILL.md L14](https://github.com/adewale/cf-advisor-skill/blob/c5b1e314e9eaed3de22c795bcf1ac9bb46707e7f/SKILL.md#L14) [SKILL.md L15](https://github.com/adewale/cf-advisor-skill/blob/c5b1e314e9eaed3de22c795bcf1ac9bb46707e7f/SKILL.md#L15) [SKILL.md L24](https://github.com/adewale/cf-advisor-skill/blob/c5b1e314e9eaed3de22c795bcf1ac9bb46707e7f/SKILL.md#L24)

## Executed checks

**Baseline** — The README zip command exited 0. The read-back observer exited 0 after comparing all 13 file members with the frozen Git tree.

```text
From the audit root, python3 evidence/public/cf-advisor-skill/check-delivery.py archive
```

**Control** — Personal and project ls exited (0, 0) when both copies existed. Observer exit 0.

```text
From the audit root, python3 evidence/public/cf-advisor-skill/check-delivery.py both
```

**Allowed** — Personal/project ls exited (0, 2) and (2, 0) respectively. Only the selected location existed in each valid arrangement. Both observers exited 0 after recording the individual statuses.

```text
From the audit root, run python3 evidence/public/cf-advisor-skill/check-delivery.py personal-only and then python3 evidence/public/cf-advisor-skill/check-delivery.py project-only
```

**Fault** — Removing SKILL.md from a disposable personal installation made both ls commands exit 2. The missing-file diagnostic printed No such file or directory. Observer exit 0.

```text
From the audit root, python3 evidence/public/cf-advisor-skill/check-delivery.py missing-entry
```

## Invariant owner and independent checks

The installer chooses the personal or project directory. The troubleshooting text independently names both paths and the folder name. Using the chosen installation path for the check would remove that disagreement. The filesystem check still catches an incomplete copy. The README places bundle creation with zip and activation with Claude Code, which docs/why_skills.md:64 describes as a separate host operation.

## Limits

- The ZIP check covered a fresh local archive. No upload, skill activation, prompt response, token count or external Cloudflare documentation was verified. The index at references/cloudflare-docs.md:9 identifies the provider source.
- The standalone prompt expectations and Worker tutorial examples were inspected as documentation. The successor named by PR #2 was outside this repository's review.

## Tooling observation

For manual diagnostics, capture each command's exit separately from the reader's pass criterion. Both ls commands reported file presence accurately, while the sentence combining them rejected both supported single-scope installations.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [README.md](https://github.com/adewale/cf-advisor-skill/blob/c5b1e314e9eaed3de22c795bcf1ac9bb46707e7f/README.md) | `2065e645285acc1e8074ea48ae86fc99ed09ac78` |
| [SKILL.md](https://github.com/adewale/cf-advisor-skill/blob/c5b1e314e9eaed3de22c795bcf1ac9bb46707e7f/SKILL.md) | `c24ccbe9010f79f497d7bef9f67d04b27cf421e1` |
| [docs/why_skills.md](https://github.com/adewale/cf-advisor-skill/blob/c5b1e314e9eaed3de22c795bcf1ac9bb46707e7f/docs/why_skills.md) | `e075baa40947d354c040a317f32301631c7c4e96` |
| [references/cloudflare-docs.md](https://github.com/adewale/cf-advisor-skill/blob/c5b1e314e9eaed3de22c795bcf1ac9bb46707e7f/references/cloudflare-docs.md) | `a8fe4457f79d4e4a586843b626f55088f13aa135` |
| [references/development-lifecycle.md](https://github.com/adewale/cf-advisor-skill/blob/c5b1e314e9eaed3de22c795bcf1ac9bb46707e7f/references/development-lifecycle.md) | `0c043ae5ff502a5974e45fef25dcc7c75bb7e985` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [check-delivery.py](../evidence/cf-advisor-skill/check-delivery.py) | `2a0d4b39194df26b3ba4035fb744097057e28962f40bab4f76c41eedf3ac1df2` |
| [delivery-output.txt](../evidence/cf-advisor-skill/delivery-output.txt) | `57336427befc64e6bd517e3388a4571cb88a5c9b9dd1f1aea67ac250c111ef7c` |

The GitHub snapshot returned no check-run records for the frozen commit.

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#2 Mark the skill unmaintained and point to cfdoctor](https://github.com/adewale/cf-advisor-skill/pull/2) | 1 |
