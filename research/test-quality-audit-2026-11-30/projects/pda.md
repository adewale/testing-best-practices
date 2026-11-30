# adewale/pda

PDA’s upgrade dry run can credit the proposed dependency pair with checks performed against the installed pair after a manifest write fails. It also recommends an incompatible release for some npm caret ranges with a zero major version. Both failures were observed through the current CLI using offline registry fixtures. Its existing tests do catch a regression that chooses the oldest compatible release.

Frozen default branch `main` at [`87f986a7501c`](https://github.com/adewale/pda/tree/87f986a7501cc6f6fba1974a25d0ed9dcb4324fb).

## Reviewed scope

The complete tree contains 2,052 blobs. There are 158 first-party files named *.test.ts, *.test.tsx, *.test.mjs or test_*.py under scripts/, test/ and interop/test/, plus two separately named Node runtime and hosted checks. Selected the recent pi upgrade’s planning/reporting owner, all five of its Node tests, both CI-scope tests and the monthly caller. The similarly named test/properties/upgrade.test.ts covers Poppy protocol and stored-session upgrades. Four archived third-party kit tests are outside the first-party count.

**Node tooling tests** — package.json:21 runs node --test scripts/*.test.mjs. CI/test runs npm run test:tooling before the dependency install on pull requests and main pushes (.github/workflows/ci.yml:42).

Latest main run 46393491522 was also the exact revision. Job 141761521872 and its tooling, typecheck and npm test steps succeeded on November 30. Locally, Node 24.22.3 passed all seven selected cases. The hosted step receipt is ci-steps.json.

**Advisory dependency trial** — package.json:31 invokes scripts/upgrade-dry-run.mjs. Dependencies/check runs it with --typecheck-only monthly and on manual dispatch, with continue-on-error (.github/workflows/deps.yml:44).

No exact-revision run of this workflow was found. The most recent main run, 41306993056 on November 1 at a1660aecd276448743fcf56dd222effc9c466dfe, passed its dependency check and predates the dry-run step. See previous-dependency-run.json. Local CLI probes exercised the preparation and reporting boundary.

## Findings and retained proof

### A failed manifest write can produce a passing trial report for the wrong versions

The trial’s install and typecheck results must refer to the advertised candidate. A completed informational report may exit zero and show a failed or skipped trial.

scripts/upgrade-dry-run.mjs:97 discards npm pkg set’s status. With an isolated worktree temporarily read-only, real npm returned EACCES (243). The subsequent install and typecheck doubles observed ~1.6.1 / 0.34.1. The CLI’s candidate row said 1.7.0 / 0.35.0 and both steps printed passed. The same doubles saw the candidate pair after a successful write. scripts/upgrade-report.test.mjs:101 supplies finished steps directly to the renderer, so its assertion at line 107 never observes the preparation failure.

Expected behavior comes from Decision 57 calls for installing and checking the proposed pair in a throwaway worktree (docs/decisions.md:785). The public command documents that contract and its advisory exit semantics at scripts/upgrade-dry-run.mjs:3 and scripts/upgrade-dry-run.mjs:17. package-lock.json:1245 and package-lock.json:4334 establish the installed versions.

Make preparation a recorded trial step. On failure, report its diagnostic and end the trial before install. Add an offline command-boundary regression and retain the existing report-format and typecheck-diagnostic assertions.

History comparison — related mechanism — The November 27 R05/E79 controls showed a full caller swallowing a rejected check. The dependency CLI likewise ignores a subordinate failure and reports success for the wrong prepared input. PDA’s three earlier repository repairs were for attachment export bytes, the unresolved-call cap and push-key renewal. None repaired the candidate manifest step. November 26 pda-01 through pda-05 cover interop routing, photo bytes, export cursors, wire spelling and waiver order. The November 29 PDA sections on device registration and failed card delivery concern different effects and owners.

Evidence classification — witnessed, product behavior.

[scripts/upgrade-report.test.mjs L101](https://github.com/adewale/pda/blob/87f986a7501cc6f6fba1974a25d0ed9dcb4324fb/scripts/upgrade-report.test.mjs#L101) [scripts/upgrade-dry-run.mjs L3](https://github.com/adewale/pda/blob/87f986a7501cc6f6fba1974a25d0ed9dcb4324fb/scripts/upgrade-dry-run.mjs#L3) [scripts/upgrade-dry-run.mjs L17](https://github.com/adewale/pda/blob/87f986a7501cc6f6fba1974a25d0ed9dcb4324fb/scripts/upgrade-dry-run.mjs#L17) [scripts/upgrade-dry-run.mjs L97](https://github.com/adewale/pda/blob/87f986a7501cc6f6fba1974a25d0ed9dcb4324fb/scripts/upgrade-dry-run.mjs#L97) [package-lock.json L1245](https://github.com/adewale/pda/blob/87f986a7501cc6f6fba1974a25d0ed9dcb4324fb/package-lock.json#L1245) [package-lock.json L4334](https://github.com/adewale/pda/blob/87f986a7501cc6f6fba1974a25d0ed9dcb4324fb/package-lock.json#L4334) [docs/decisions.md L785](https://github.com/adewale/pda/blob/87f986a7501cc6f6fba1974a25d0ed9dcb4324fb/docs/decisions.md#L785)

### A caret peer range with a zero major version can admit an incompatible candidate

A proposed agents release must accept the selected pi version under npm’s semantics for the supported peer range.

The zero-major branch at scripts/upgrade-report.ts:36 checks only the minor after the lower bound. The native row at scripts/upgrade-report.test.mjs:13 varies the minor within major zero. In a full --no-install CLI run, the fixture’s ^0.7.2 advertised 1.7.0 / 0.35.0 as compatible. npm rejects 1.7.0, and both implementations accept 0.7.3. The helper also accepted 0.0.4 against ^0.0.3, which npm rejects. A scratch repair produced no compatible release and agreed on all four accepted/rejected oracle rows.

Expected behavior comes from scripts/upgrade-dry-run.mjs:5 and scripts/upgrade-report.test.mjs:5 promise npm-compatible matching. The independent oracle is npm’s installed semver 7.8.5. The frozen current agents release actually declares ~1.6.1 at package-lock.json:4360. The caret cases are valid test metadata, without a claim that a published release declares them.

Use the leftmost nonzero component as the caret boundary, or reuse npm-compatible semver handling while preserving the pre-install tooling entry. Extend the current table with both rejected ranges and allowed neighbors, and verify one incompatible peer through the planner.

History comparison — unmatched in reviewed history — The November 27 PDA native controls compared reconstructed photo bytes, isolated one budget guard and verified post-renewal delivery. They did not exercise npm caret selection. November 26 pda-04 concerns wire-member names in normative quotations. None of pda-01 through pda-05, or the November 29 registration and card-delivery sections, examines npm peer selection.

Evidence classification — witnessed, product behavior.

[scripts/upgrade-report.test.mjs L5](https://github.com/adewale/pda/blob/87f986a7501cc6f6fba1974a25d0ed9dcb4324fb/scripts/upgrade-report.test.mjs#L5) [scripts/upgrade-report.test.mjs L13](https://github.com/adewale/pda/blob/87f986a7501cc6f6fba1974a25d0ed9dcb4324fb/scripts/upgrade-report.test.mjs#L13) [scripts/upgrade-dry-run.mjs L5](https://github.com/adewale/pda/blob/87f986a7501cc6f6fba1974a25d0ed9dcb4324fb/scripts/upgrade-dry-run.mjs#L5) [scripts/upgrade-report.ts L36](https://github.com/adewale/pda/blob/87f986a7501cc6f6fba1974a25d0ed9dcb4324fb/scripts/upgrade-report.ts#L36) [package-lock.json L4360](https://github.com/adewale/pda/blob/87f986a7501cc6f6fba1974a25d0ed9dcb4324fb/package-lock.json#L4360)

### Keep the newest-compatible-release assertions

Select the highest compatible stable agents version at or above the installed release.

The independent expected version at scripts/upgrade-report.test.mjs:27 rejected an oldest-first fault, returning 0.28.1 where 0.34.1 was expected. An equivalent implementation sorted descending and selected the first member. All five native tests passed that form.

Expected behavior comes from Decision 57 at docs/decisions.md:785 and the explicit peer table at scripts/upgrade-report.test.mjs:18.

Retain the hand-specified ranking cases when extending the peer-range coverage.

History comparison — no finding — The three earlier PDA larger-suite repairs did not select the dependency compatibility owner. The November 26 retained tests cover deletion recovery, archive digests and blocked waivers. This is a separate positive decision.

Evidence classification — retained, positive control.

[scripts/upgrade-report.test.mjs L18](https://github.com/adewale/pda/blob/87f986a7501cc6f6fba1974a25d0ed9dcb4324fb/scripts/upgrade-report.test.mjs#L18) [scripts/upgrade-report.test.mjs L27](https://github.com/adewale/pda/blob/87f986a7501cc6f6fba1974a25d0ed9dcb4324fb/scripts/upgrade-report.test.mjs#L27) [docs/decisions.md L785](https://github.com/adewale/pda/blob/87f986a7501cc6f6fba1974a25d0ed9dcb4324fb/docs/decisions.md#L785)

## Executed checks

**Baseline** — Exit 0. Seven passed, zero skipped.

```text
From sources/pda, node --test scripts/upgrade-report.test.mjs scripts/ci-scope.test.mjs
```

**Baseline** — Witness and CLI exited 0. Real git and npm pkg set created the candidate manifest. Both controlled follow-on commands observed ~1.7.0 / 0.35.0.

```text
From audit root, python3 evidence/public/pda/trial.py healthy
```

**Fault** — Witness exited 1, CLI 0. Real npm reported EACCES and exited 243. The report still credited both controlled downstream checks to the candidate despite their reading the installed pair.

```text
From audit root, python3 evidence/public/pda/trial.py read-only
```

**Control** — Witness and CLI exited 0 under the identical write failure. In the guarded scratch copy the report identified the failed preparation, exit 243. Neither follow-on command ran.

```text
From audit root, python3 evidence/public/pda/trial.py repaired
```

**Allowed** — Witness and CLI exited 0. --no-install recorded the intentional skip and called no trial commands.

```text
From audit root, python3 evidence/public/pda/trial.py skip
```

**Fault** — Witness exited 1, pinned CLI 0. The report recommended the npm-incompatible pair. Two disallowed ranges diverged from semver and two neighboring allowed cases matched.

```text
From audit root, python3 evidence/public/pda/trial.py caret
```

**Control** — Witness and CLI exited 0. The scratch range repair left the candidate without a compatible agents release and all four comparisons matched npm.

```text
From audit root, python3 evidence/public/pda/trial.py caret-repaired
```

**Fault** — Native Node suite exited 1. Four passed, one failed at the expected version assertion, 0.28.1 versus 0.34.1.

```text
From audit root, python3 evidence/public/pda/native-selection.py oldest
```

**Allowed** — Native Node suite exited 0. Descending sort with first-member selection passed all five cases.

```text
From audit root, python3 evidence/public/pda/native-selection.py descending
```

**Control** — Healthy preparation and the isolated failed-write repair together exited 0 (checked). The original failed-write CLI trace exited 1 with two invariant violations: preparation failed and the recorded manifest differed from the credited candidate. Dropping downstream telemetry from the healthy recording exited 3 (incomplete). The manifest was observed by an install/typecheck double; these controls make no claim about a real installation.

```text
From the audit root: python evidence/public/pda/state-check/replay.py. This invokes the pinned experimental check-state-map.py on a finite map and traces derived from the original CLI receipts.
```

## Invariant owner and independent checks

trial() owns the transition from a candidate plan to a prepared worktree (scripts/upgrade-dry-run.mjs:83). Create the executable trial only after its manifest write succeeds. Preserve separate receipts for install and typecheck because those commands can independently fail. agentsFor() owns pair selection (scripts/upgrade-report.ts:51). Construct the reported pair only from a peer accepted by the range matcher. npm’s independently specified ranges and the real subprocess outcomes still need boundary checks. A finite state-map check compared the printed candidate with the manifest recorded by the downstream command and the real preparation exit status. The original failure, healthy/repair controls and deliberately missing telemetry produced distinct verdicts.

## Proposed pull requests

### Create · Make the dependency dry run verify candidate compatibility and preparation

One tooling owner controls pair selection and the subsequent trial. Preserve the report’s advisory exit behavior. Acceptance requires that the two invalid caret combinations are rejected, adjacent valid versions still pass, and a failed manifest write is visible with no downstream trial credited. Keep the existing newest-release and renderer tests.

Open #85 rebases #74’s Google Gemini provider against pi 1.6.1. Their descriptions and changed paths were inspected at the frozen PR heads. Both change provider code and tests. Neither changes the upgrade planner, dry-run CLI or its test module. Closing read at 12:29 UTC: #85 had merged and main moved to 24f35623. The dry-run CLI, upgrade planner and planner test have identical Git blobs at that revision and at enrollment. The recorded native controls ran on the enrollment revision.

## Limits

- The local CLI witnesses used the pinned manifest and lock, actual Git worktrees, an actual npm manifest write and synthetic registry metadata. Install and typecheck were recording doubles. No package was installed and no claim is made about a published incompatible peer, a real build’s outcome or a production failure.
- Workers, durability, UI, interop, property, Python, hosted and provider-wire tiers were outside the local sample. The pinned hosted CI receipt confirms step status, without individual case results.

## Tooling observation

Checking the exact revision and the scheduled job’s individual historical steps distinguished a genuinely green tooling run from a successful older monthly run that never invoked the new dry run. A real npm metadata write plus recording downstream commands gave a bounded command-boundary witness without an install.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [CLAUDE.md](https://github.com/adewale/pda/blob/87f986a7501cc6f6fba1974a25d0ed9dcb4324fb/CLAUDE.md) | `24ea82e96a542a60b74f24f0ba90b7efb85d56a8` |
| [.github/workflows/ci.yml](https://github.com/adewale/pda/blob/87f986a7501cc6f6fba1974a25d0ed9dcb4324fb/.github/workflows/ci.yml) | `8a7efeefb253a6501194c7e9125a42f7cbf9ef42` |
| [.github/workflows/deps.yml](https://github.com/adewale/pda/blob/87f986a7501cc6f6fba1974a25d0ed9dcb4324fb/.github/workflows/deps.yml) | `4b1e3860a0450e5233f1d784cc30e5f4b903dc15` |
| [package.json](https://github.com/adewale/pda/blob/87f986a7501cc6f6fba1974a25d0ed9dcb4324fb/package.json) | `e7776245821421b5018c8c0beeba7951676c853c` |
| [package-lock.json](https://github.com/adewale/pda/blob/87f986a7501cc6f6fba1974a25d0ed9dcb4324fb/package-lock.json) | `6a72597ae5f7838f7a5d66aaf81ffc5e5099f2c2` |
| [docs/decisions.md](https://github.com/adewale/pda/blob/87f986a7501cc6f6fba1974a25d0ed9dcb4324fb/docs/decisions.md) | `824ebb2e1cc4704e82f95404e0282c3948536269` |
| [docs/pi-1.6-upgrade.md](https://github.com/adewale/pda/blob/87f986a7501cc6f6fba1974a25d0ed9dcb4324fb/docs/pi-1.6-upgrade.md) | `c5ac0b81faaf5792d0b676351696295357c01ae6` |
| [scripts/ci-scope.mjs](https://github.com/adewale/pda/blob/87f986a7501cc6f6fba1974a25d0ed9dcb4324fb/scripts/ci-scope.mjs) | `b73b5600d9835a0eeec9ba1a9c6dc100291c7453` |
| [scripts/ci-scope.test.mjs](https://github.com/adewale/pda/blob/87f986a7501cc6f6fba1974a25d0ed9dcb4324fb/scripts/ci-scope.test.mjs) | `0f11cbab6448ad6066dbac1ef12d0f5b1d892510` |
| [scripts/upgrade-dry-run.mjs](https://github.com/adewale/pda/blob/87f986a7501cc6f6fba1974a25d0ed9dcb4324fb/scripts/upgrade-dry-run.mjs) | `dd18758977ca5ee6f25d606b5f8d774d0b101575` |
| [scripts/upgrade-report.ts](https://github.com/adewale/pda/blob/87f986a7501cc6f6fba1974a25d0ed9dcb4324fb/scripts/upgrade-report.ts) | `efff7f4b9d4c34c9267b9f0f2c0d5046af910f93` |
| [scripts/upgrade-report.test.mjs](https://github.com/adewale/pda/blob/87f986a7501cc6f6fba1974a25d0ed9dcb4324fb/scripts/upgrade-report.test.mjs) | `5a787eb2f70abcd33ca2de23953f58b280c9d231` |
| [test/properties/upgrade.test.ts](https://github.com/adewale/pda/blob/87f986a7501cc6f6fba1974a25d0ed9dcb4324fb/test/properties/upgrade.test.ts) | `734ec023a610fed07ef707365dce1c724a29287f` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [caret-repaired.txt](../evidence/pda/caret-repaired.txt) | `1c014ac6eca8d37272142c9f03b2f4e02967bc1f1af1a6fa927fa6fde0579c66` |
| [caret.txt](../evidence/pda/caret.txt) | `b275d8139d86d9f00b94192d57f1febec134831ae8e63834d3f36888cbafb215` |
| [ci-steps.json](../evidence/pda/ci-steps.json) | `09b89d589009fa97e06eee1795e9c7c41c472339670f76881167041049ae9de1` |
| [closing-owner-check.json](../evidence/pda/closing-owner-check.json) | `e98885c4ac6610081de3fa3cd16d31d58681d7573b1ee47a3002fb432b776b6e` |
| [descending.txt](../evidence/pda/descending.txt) | `40a0159e7961438a41ab7fedf4474f49d4dd21e4cebb53815b603ffe72eb2157` |
| [healthy.txt](../evidence/pda/healthy.txt) | `e8a914fe5209425cde56443f8136932826b194c4e5371fa169cf4b71e9ebee66` |
| [native-selection.py](../evidence/pda/native-selection.py) | `68c5bb09ee591d6d2ad9405e4cdba27ff3bb47f08156fafc170eba6c95830d12` |
| [native.txt](../evidence/pda/native.txt) | `eec8d4205b8b0c1d98268b6c15c69c4512f11341c890339a458f9f87fea12bd6` |
| [npm-fixture.py](../evidence/pda/npm-fixture.py) | `0e701ffe30eb6907730fad6741f377fdd0a916ab7dfb7941f5063be22bfdaf5a` |
| [oldest.txt](../evidence/pda/oldest.txt) | `de9686ae1ec71cafc6403e2d082af97ce56649ae79afa60146ec77f19ff5ecf3` |
| [pr-74.json](../evidence/pda/pr-74.json) | `cb972e0b2fb59b3d71b373c8dd2ff7f08881bd35efea450a4c045e84c643c643` |
| [pr-85.json](../evidence/pda/pr-85.json) | `483f2e9d7f524fec0ead588f28e9ba037caef9335c529d23222ac41b7676ea9f` |
| [previous-dependency-run.json](../evidence/pda/previous-dependency-run.json) | `89292a356d1f441c36ee059a9faad161949126c6712e4f0a74848254f47fbdc1` |
| [read-only.txt](../evidence/pda/read-only.txt) | `de78ad44acbfc8129d1e8d2465af55d6e462de048fabde4d2c063414b3a08ded` |
| [repaired.txt](../evidence/pda/repaired.txt) | `7626f4006764414f8637c27ce6a100f09699ae6493b6d71164b100c4e0c9165b` |
| [skip.txt](../evidence/pda/skip.txt) | `cff793897f13822aedc699892fcc1223e84a9123f4e71cbd278e9e9f73b378eb` |
| [state-check/checker.blob](../evidence/pda/state-check/checker.blob) | `b4639a9a46fabd40ec68e93dae31bdf78ad9fffc22089ff8ce2f3e4666a29777` |
| [state-check/failed-preparation-verdict.json](../evidence/pda/state-check/failed-preparation-verdict.json) | `a436f7f770a6decc9f4739ecbdcf6130a7bb6bbb29cd78172b71783b3b72fa35` |
| [state-check/healthy-and-repaired-verdict.json](../evidence/pda/state-check/healthy-and-repaired-verdict.json) | `ce706841a02f0b3eb82aec5112f21a18716119bf4422cac34e2bf5f998f181d5` |
| [state-check/healthy.json](../evidence/pda/state-check/healthy.json) | `9e3dc0971971183649765846beecb5ed7109130ffc2c685b03595507577ab93e` |
| [state-check/map.json](../evidence/pda/state-check/map.json) | `8d68886c892f2b9f0e0d350f2d9a3890611651faa70dc048c7b8990f19f8f1be` |
| [state-check/missing-observation.json](../evidence/pda/state-check/missing-observation.json) | `fa3af554384620f75d55376afb8f2bbd00d2c49343fa6fc1549b46e045f19d5a` |
| [state-check/missing-telemetry-verdict.json](../evidence/pda/state-check/missing-telemetry-verdict.json) | `9a1e2812502e699c8796cd31bf71489f9ce7057cfed82f14713e38a438605ce7` |
| [state-check/read-only.json](../evidence/pda/state-check/read-only.json) | `9ca43dd39648416c6d714d0393f93588c9a18ca55c38e41d68c90dc86a5b3444` |
| [state-check/receipt.log](../evidence/pda/state-check/receipt.log) | `6f8eff46534bd2efda1f96f2021dcd31f097933eacc37fc65d6b10058a990451` |
| [state-check/repaired.json](../evidence/pda/state-check/repaired.json) | `f003d55b730dab90cabc52742165a54ba8bf37ff6fdec1f27d37635b9913923b` |
| [state-check/replay.py](../evidence/pda/state-check/replay.py) | `507db6f2cbf1d7bc396e7f3f0ac2fb3b78261b184ffebd3e758491ec8e64c7b8` |
| [trial.py](../evidence/pda/trial.py) | `b581c3bdc606d4a24389e69fcaba27f662c62ea1b62c5e8fbbfabe7f65763763` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [Action pinning](https://github.com/adewale/pda/actions/runs/46393491764) | push | success |
| [CI](https://github.com/adewale/pda/actions/runs/46393491522) | push | success |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#85 Add Google Gemini as a third own-key provider, on pi 1.6.1](https://github.com/adewale/pda/pull/85) | 29 |
| [#74 Add Google Gemini as a third own-key provider](https://github.com/adewale/pda/pull/74) | 23 |
