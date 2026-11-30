# adewale/tonejs-skill

All 15 shipped probes passed on the locked Tone.js release in Chromium. Two local controls exposed faults in the tools that consume measurements. The weekly workflow discarded actual checker failures at its logging pipes. The consumer render CLI accepted a sample at +0.00212032 dBFS because it used the rounded display value to decide whether the signal clipped.

Frozen default branch `main` at [`8948e799bd66`](https://github.com/adewale/tonejs-skill/tree/8948e799bd661eae787c0dc9c5b23e34f160081e).

## Reviewed scope

The 21-blob tree contains one registry of 15 browser probes, a documentation checker, a consumer audio-render diagnostic and two workflows. I traced both compatibility commands from the workflow to their exits, sampled the tempo assertion, and exercised the render CLI’s full-scale threshold. Documentation lookup, the interactive probe page, device behavior and the separate action-pinning rule were outside the local trials.

**Release documentation and behavior probes** — The weekly, manual and path-filtered PR workflow runs check-skill.mjs --version <v> --sources and run-probes.mjs for npm latest and next. npm test runs the two tools directly. See .github/workflows/check-tone-docs.yml:8, .github/workflows/check-tone-docs.yml:44 and package.json:15.

The most recent main compatibility run in the frozen records was scheduled run 45236978711 on November 23 at this exact SHA. Jobs 137911180840 (15.1.22) and 137911181112 (15.5.73) succeeded. Both cached logs show the documentation success, /usr/bin/bash -e and 15/15. Locally, all 15 ran on 15.1.22. The offline documentation trial used a reduced fixture.

**Consumer patch render** — node skills/tonejs/scripts/render-check.mjs patch.js --duration 0.05 --channels 1 --json. This documented on-demand command runs Tone.Offline in Chromium. See skills/tonejs/references/testing.md:33 and skills/tonejs/scripts/render-check.mjs:32.

Neither the compatibility workflow nor npm test selects this command. Ten local invocations compared the original and a diagnostic scratch repair on five input amplitudes.

## Findings and retained proof

### The compatibility workflow reports success for failing documentation and browser checks

A failing check must reach the step outcome so drift can be reported, link promotion withheld, and the final job failed.

Both step commands pipe their output to tee at .github/workflows/check-tone-docs.yml:47 and .github/workflows/check-tone-docs.yml:53. The cached hosted logs confirm bash -e. In an isolated local replay a misspelled Gain member made the actual docs checker exit 1, and repeating 120 BPM in the second tempo fixture made the actual browser runner print FAIL and exit 1. Each literal workflow pipeline printed the error and exited 0. With pipefail each exited 1. The hosted run had healthy inputs.

Expected behavior comes from README.md:36 and skills/tonejs/references/sources.md:60 describe release handling. The workflow bases those decisions on steps.links.outcome and steps.probes.outcome at .github/workflows/check-tone-docs.yml:55, :70 and :94.

Preserve the producer exits across both logging pipes. Keep the split steps and their continue-on-error settings so both reports are available before the final decision. The unpiped --bump command separately rechecks the documentation.

History comparison — known replay — November 26 tonejs-skill-01 and November 29 “Probe execution and reporting” identify the same tee status loss. These trials exercise an assertion failure and an unresolved member. November 23 PRs #1 and #2 concern action pins.

Evidence classification — witnessed, gate selection, missed fault.

[.github/workflows/check-tone-docs.yml L55](https://github.com/adewale/tonejs-skill/blob/8948e799bd661eae787c0dc9c5b23e34f160081e/.github/workflows/check-tone-docs.yml#L55) [.github/workflows/check-tone-docs.yml L47](https://github.com/adewale/tonejs-skill/blob/8948e799bd661eae787c0dc9c5b23e34f160081e/.github/workflows/check-tone-docs.yml#L47) [.github/workflows/check-tone-docs.yml L53](https://github.com/adewale/tonejs-skill/blob/8948e799bd661eae787c0dc9c5b23e34f160081e/.github/workflows/check-tone-docs.yml#L53) [skills/tonejs/references/sources.md L60](https://github.com/adewale/tonejs-skill/blob/8948e799bd661eae787c0dc9c5b23e34f160081e/skills/tonejs/references/sources.md#L60) [README.md L36](https://github.com/adewale/tonejs-skill/blob/8948e799bd661eae787c0dc9c5b23e34f160081e/README.md#L36)

### Rounding dBFS before the hard limit lets a measurable overload pass

The render command exits 1 when the true peak exceeds 0 dBFS. Exactly full scale is permitted.

skills/tonejs/scripts/render-check.mjs:48 starts the estimate at the sample peak. At skills/tonejs/scripts/render-check.mjs:64 the tool rounds to two decimal places, then tests the rounded truePeakDb at skills/tonejs/scripts/render-check.mjs:69. The original real render printed 0 for both peaks and exited 0. Comparing the unrounded linear peak with 1 in a scratch copy changed this sample to exit 1. Exact full scale still exited 0, and silence and a 1.25-amplitude impulse still exited 1.

Expected behavior comes from skills/tonejs/references/testing.md:39 and skills/tonejs/references/testing.md:61 specify the exit rule. The single nonzero Float32 sample is exactly 1 + 1/4096 in linear units. Its amplitude alone establishes a lower bound of 20 log10(1 + 1/4096) = +0.00212032 dBFS on the true peak.

Decide clipping from the unrounded measured amplitude. Keep display precision separate and include the just-over, equal and clearly-over amplitudes as CLI regressions. Preserve the independent silence, non-finite and inter-sample checks.

History comparison — related mechanism — November 26 tonejs-skill-02 found the same consumer command missed an inter-sample peak because it skipped an interpolation interval. This input is already above full scale at an original sample. Rounding alone hides it. November 29 covered probe state and lookup fallback. Neither November 23 PR repaired the render metric.

Evidence classification — witnessed, product behavior, missed fault.

[skills/tonejs/scripts/render-check.mjs L48](https://github.com/adewale/tonejs-skill/blob/8948e799bd661eae787c0dc9c5b23e34f160081e/skills/tonejs/scripts/render-check.mjs#L48) [skills/tonejs/scripts/render-check.mjs L64](https://github.com/adewale/tonejs-skill/blob/8948e799bd661eae787c0dc9c5b23e34f160081e/skills/tonejs/scripts/render-check.mjs#L64) [skills/tonejs/scripts/render-check.mjs L69](https://github.com/adewale/tonejs-skill/blob/8948e799bd661eae787c0dc9c5b23e34f160081e/skills/tonejs/scripts/render-check.mjs#L69) [skills/tonejs/references/testing.md L39](https://github.com/adewale/tonejs-skill/blob/8948e799bd661eae787c0dc9c5b23e34f160081e/skills/tonejs/references/testing.md#L39) [skills/tonejs/references/testing.md L61](https://github.com/adewale/tonejs-skill/blob/8948e799bd661eae787c0dc9c5b23e34f160081e/skills/tonejs/references/testing.md#L61)

### The tempo probe distinguishes a changed tempo from an unchanged fixture

A quarter note lasts 0.5 s at 120 BPM and 1 s at 60 BPM with the transport stopped.

skills/tonejs/scripts/probes.js:31 changes the real transport tempo and resolves Tone.Time('4n'). Its two literal expectations at skills/tonejs/scripts/probes.js:35 passed on the pinned release. Repeating 120 BPM produced 0.5 s for both measurements and exactly this probe failed. The CLI preserved that failure at skills/tonejs/scripts/run-probes.mjs:44.

Expected behavior comes from skills/tonejs/references/timing.md:40 states the tempo dependency. A quarter note spans one beat, so its duration is 60 seconds divided by the BPM.

Retain the two-tempo real-browser probe, the JSON/text runner and its direct nonzero exit. The CI repair belongs in the shell that invokes the runner.

History comparison — no finding — November 26 tonejs-skill-01 also retained the direct probes. November 29’s manual-page rerun concerned the delay probe’s context restoration, a different condition.

Evidence classification — retained, positive control.

[skills/tonejs/scripts/run-probes.mjs L44](https://github.com/adewale/tonejs-skill/blob/8948e799bd661eae787c0dc9c5b23e34f160081e/skills/tonejs/scripts/run-probes.mjs#L44) [skills/tonejs/references/timing.md L40](https://github.com/adewale/tonejs-skill/blob/8948e799bd661eae787c0dc9c5b23e34f160081e/skills/tonejs/references/timing.md#L40) [skills/tonejs/scripts/probes.js L31](https://github.com/adewale/tonejs-skill/blob/8948e799bd661eae787c0dc9c5b23e34f160081e/skills/tonejs/scripts/probes.js#L31) [skills/tonejs/scripts/probes.js L35](https://github.com/adewale/tonejs-skill/blob/8948e799bd661eae787c0dc9c5b23e34f160081e/skills/tonejs/scripts/probes.js#L35)

## Executed checks

**Baseline** — Both hosted jobs succeeded with valid documentation and 15/15 probes. The reported hosted observations are November 23 results.

```text
Historical receipt for main run 45236978711, exact-SHA jobs 137911180840 and 137911181112. The excerpt records the hosted shell invocation and labels the locally injected faults separately.
```

**Baseline** — Actual run-probes.mjs exited 0 directly and under bash -e with tee. All 15 probes passed in both processes on lockfile-verified Tone 15.1.22.

```text
From the audit root run python3 evidence/public/tonejs-skill/replay.py probes (clean-direct and clean-workflow-pipeline).
```

**Fault** — With the second tempo mistakenly set to 120, the quarter note stayed at 0.5 s. Direct exit 1, exact workflow pipe exit 0, explicit Bash pipefail exit 1. Each printed 14/15.

```text
python3 evidence/public/tonejs-skill/replay.py probes (tempo-fixture-fault trials).
```

**Control** — Gain.gain passed. The misspelling gaain produced the missing-member diagnostic and exited 1 directly, 0 through the workflow pipe and 1 with pipefail. Rewording the link label passed with pipefail.

```text
python3 evidence/public/tonejs-skill/docs-gate.py (reduced local TypeDoc and Markdown corpus, offline release metadata).
```

**Fault** — The rendered amplitude 1.000244140625 exited 0 on the original, displaying 0 dBFS. The scratch raw-amplitude decision exited 1 on the same patch.

```text
python3 evidence/public/tonejs-skill/replay.py render (clean-slightly-over and raw-threshold-control-slightly-over).
```

**Allowed** — At amplitudes 0.5 and 1.0 both commands exited 0. At 1.25 (+1.94 dBFS displayed) and silence they both exited 1.

```text
python3 evidence/public/tonejs-skill/replay.py render (ordinary, full-scale, clearly-over and silence, original and scratch raw decision).
```

## Invariant owner and independent checks

The renderer creates each channel’s measurement and owns the exit decision. Compute the over-limit flag while the raw peak is available and reserve rounding for presentation. Keep the real audio boundary to verify what was rendered, including silence and non-finite samples. In CI, give the two producer processes authority over the outcome of their own logging steps.

## Proposed pull requests

### Create · Preserve checker exit codes in the Tone.js compatibility workflow

Enable pipefail for the two logged checker steps and keep aggregate reporting. A misspelled member or a failed tempo assertion must make its step fail while still writing the diagnostic. Valid checks must stay green.

Open PR #2, verified at 4e5f0545897084979b3a1042111b621821fa3ef3, changes only three action references in .github/workflows/check-tone-docs.yml. Its single-file patch leaves both checker commands intact. Coordinate on that file in a separate behavior change.

### Create · Use the unrounded peak for render-check’s full-scale verdict

The real CLI must accept a unit-amplitude impulse and reject the same impulse increased by 1/4096. Retain the November 26 inter-sample overload control for the same checker, plus independent silence and clear-overload behavior.

The only open PR, #2, updates three GitHub Action references. Its verified file list contains no render code or fixtures.

## Limits

- Local runs used Node 24.22.3, Chromium 156.0.8078.79 and cached Playwright 1.65.1. package-lock.json:42 pins Playwright 1.63.0. The Tone archive matched the integrity entry at package-lock.json:86.
- The documentation control uses a reduced TypeDoc fixture. The full upstream docs/source check and Tone 15.5.73 were observed only in saved exact-SHA hosted logs. No seeded fault ran on Actions or through issue creation or promotion.
- The impulse isolates the pass/fail boundary. It supplies no general accuracy measurement for the oversampling algorithm.

## Tooling observation

Two cases that display the same 0.00 dBFS can require opposite exit codes. Checker calibration should pair an allowed value at a threshold with a representable disallowed neighbor that rounds to the same text, then inspect the public process exit.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [.github/workflows/action-pinning.yml](https://github.com/adewale/tonejs-skill/blob/8948e799bd661eae787c0dc9c5b23e34f160081e/.github/workflows/action-pinning.yml) | `cf5e6ea0f87f6240c040b5f3bd8f4be39716095f` |
| [.github/workflows/check-tone-docs.yml](https://github.com/adewale/tonejs-skill/blob/8948e799bd661eae787c0dc9c5b23e34f160081e/.github/workflows/check-tone-docs.yml) | `c641048d58e43774b3ab8049ff49e7abbdd4c0e4` |
| [CONTRIBUTING.md](https://github.com/adewale/tonejs-skill/blob/8948e799bd661eae787c0dc9c5b23e34f160081e/CONTRIBUTING.md) | `187df3a97f00cec07f96202e6c9ceb30f3ef8018` |
| [README.md](https://github.com/adewale/tonejs-skill/blob/8948e799bd661eae787c0dc9c5b23e34f160081e/README.md) | `d64aaec6b596d5f9e0c3e1dfa20346f343b4d75a` |
| [package-lock.json](https://github.com/adewale/tonejs-skill/blob/8948e799bd661eae787c0dc9c5b23e34f160081e/package-lock.json) | `88ad0c6e757539f5e31cc0c18d15aca7bef6fae5` |
| [package.json](https://github.com/adewale/tonejs-skill/blob/8948e799bd661eae787c0dc9c5b23e34f160081e/package.json) | `2f68e1462e51e030bc489e36833d0b0db1ecbc01` |
| [skills/tonejs/SKILL.md](https://github.com/adewale/tonejs-skill/blob/8948e799bd661eae787c0dc9c5b23e34f160081e/skills/tonejs/SKILL.md) | `d0aedb3d7a81423a80f729e3b1cba4a9596888b5` |
| [skills/tonejs/references/sources.md](https://github.com/adewale/tonejs-skill/blob/8948e799bd661eae787c0dc9c5b23e34f160081e/skills/tonejs/references/sources.md) | `decde11710f36aaa663ddf3f9ff294f02284aec5` |
| [skills/tonejs/references/testing.md](https://github.com/adewale/tonejs-skill/blob/8948e799bd661eae787c0dc9c5b23e34f160081e/skills/tonejs/references/testing.md) | `07d668b5104ce65140effb080be9e4833e479777` |
| [skills/tonejs/references/timing.md](https://github.com/adewale/tonejs-skill/blob/8948e799bd661eae787c0dc9c5b23e34f160081e/skills/tonejs/references/timing.md) | `e8b362614db77c31382d055704aaa21549049782` |
| [skills/tonejs/scripts/browser.mjs](https://github.com/adewale/tonejs-skill/blob/8948e799bd661eae787c0dc9c5b23e34f160081e/skills/tonejs/scripts/browser.mjs) | `9f5b976cca50e4304c810c4d2d515c3aa28b0822` |
| [skills/tonejs/scripts/probes.html](https://github.com/adewale/tonejs-skill/blob/8948e799bd661eae787c0dc9c5b23e34f160081e/skills/tonejs/scripts/probes.html) | `94d1b35052edb8be1fd9a4467463fa1d7fb53cc4` |
| [skills/tonejs/scripts/probes.js](https://github.com/adewale/tonejs-skill/blob/8948e799bd661eae787c0dc9c5b23e34f160081e/skills/tonejs/scripts/probes.js) | `1d4371af6ccc4cadcb5def10c39962f227b0ec5f` |
| [skills/tonejs/scripts/render-check.mjs](https://github.com/adewale/tonejs-skill/blob/8948e799bd661eae787c0dc9c5b23e34f160081e/skills/tonejs/scripts/render-check.mjs) | `ebc83307e5a80e927730022f3b289509e2be40b1` |
| [skills/tonejs/scripts/run-probes.mjs](https://github.com/adewale/tonejs-skill/blob/8948e799bd661eae787c0dc9c5b23e34f160081e/skills/tonejs/scripts/run-probes.mjs) | `ec1ffda66c3bbd2061e4c54a1de87a320e4366d6` |
| [tools/check-skill.mjs](https://github.com/adewale/tonejs-skill/blob/8948e799bd661eae787c0dc9c5b23e34f160081e/tools/check-skill.mjs) | `948e5a6916e5b3e9bdcae8b6ac68339af47860a1` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [docs-gate.json](../evidence/tonejs-skill/docs-gate.json) | `a9d9d21908223729d34a071f2d5f6d1e8cbc3c01bac8ea903f384e886d30a90a` |
| [docs-gate.py](../evidence/tonejs-skill/docs-gate.py) | `371c3552a0436427dde496082ef5268a160c231152e90a2e235996f84b0b8d8c` |
| [hosted.json](../evidence/tonejs-skill/hosted.json) | `e9c290b18d7729637cfce524865c59022a2cf62e088cdf7917a9f5ff6386af0a` |
| [probes.json](../evidence/tonejs-skill/probes.json) | `d962c0b8b649e61f50ec2b331a7d9f3ab474f8b6441851da7315e372309f2114` |
| [render.json](../evidence/tonejs-skill/render.json) | `acf57599e8ab1ff2c37a38f4c8e657bbf120c437c8f808c91c9ff757890c2e70` |
| [replay.py](../evidence/tonejs-skill/replay.py) | `12f7f770a0e798209865d60197bb6d760a44aa49719ac771a2219b065aa60472` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in / for actions/checkout, actions/setup-node, peter-evans/create-pull-request - Update #1732407114](https://github.com/adewale/tonejs-skill/actions/runs/45804086887) | dynamic | success |
| [github_actions in /. - Update #1732406987](https://github.com/adewale/tonejs-skill/actions/runs/45804079600) | dynamic | success |
| [Check skill against Tone.js](https://github.com/adewale/tonejs-skill/actions/runs/45236978711) | schedule | success |
| [github_actions in / for actions/checkout, actions/setup-node, peter-evans/create-pull-request - Update #1716305298](https://github.com/adewale/tonejs-skill/actions/runs/44508432661) | dynamic | success |
| [github_actions in /. - Update #1716305153](https://github.com/adewale/tonejs-skill/actions/runs/44508429135) | dynamic | success |
| [Check skill against Tone.js](https://github.com/adewale/tonejs-skill/actions/runs/43901566952) | schedule | success |
| [github_actions in / for actions/checkout, actions/setup-node, peter-evans/create-pull-request - Update #1698148036](https://github.com/adewale/tonejs-skill/actions/runs/43202978368) | dynamic | success |
| [github_actions in /. - Update #1698147895](https://github.com/adewale/tonejs-skill/actions/runs/43202973290) | dynamic | success |
| [Check skill against Tone.js](https://github.com/adewale/tonejs-skill/actions/runs/42655244879) | schedule | success |
| [github_actions in /. - Update #1683224430](https://github.com/adewale/tonejs-skill/actions/runs/42038055716) | dynamic | success |
| [github_actions in /. - Update #1683224211](https://github.com/adewale/tonejs-skill/actions/runs/42038045966) | dynamic | success |
| [Action pinning](https://github.com/adewale/tonejs-skill/actions/runs/42038034719) | push | success |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#2 Bump the github-actions group with 3 updates](https://github.com/adewale/tonejs-skill/pull/2) | 1 |
