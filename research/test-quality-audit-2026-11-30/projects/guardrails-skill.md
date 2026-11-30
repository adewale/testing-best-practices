# adewale/guardrails-skill

The published package names a readable skill document. A one-letter typo in that filename still passes the packaging checker and all seven of its tests. The existing check correctly reports a missing SKILL.md when the actual document is removed.

Frozen default branch `main` at [`c540848c1c7a`](https://github.com/adewale/guardrails-skill/tree/c540848c1c7a48543224b7d3a8a8826db79a715c).

## Reviewed scope

The frozen tree contains 37 tracked files, four Python test modules and three GitHub workflows. The sample follows package.json skill.entry, the four files under the installable skill directory, the install-boundary command and its seven tests. The observations concern the local package declaration and checker.

**Installable skill packaging** — python3 scripts/check_install_boundary.py on every pull request and push to main, in .github/workflows/install-boundary.yml:22.

GitHub recorded install-boundary job 127279368674 in push run 42037507490 as successful on the frozen SHA on 2026-11-05. The local Python 3.12.14 checker on the pinned packaging inputs exited 0 and reported skills/guardrails.

**Packaging regression tests** — CI uses python3 -m unittest discover -s tests -v at .github/workflows/install-boundary.yml:33. Local selection was python3 -B -m unittest discover -s tests -p test_install_boundary.py -v.

The same exact-SHA job succeeded. Local discovery ran all seven tests from tests/test_install_boundary.py on both the clean package and the package with the filename typo. Both runs exited 0.

## Findings and retained proof

### A typo in the declared skill filename passes the packaging checks

The file named by package.json skill.entry must be readable in the distributed skill directory.

scripts/check_install_boundary.py:40 discards the declared filename and keeps its parent. The next check looks for a fixed SKILL.md at scripts/check_install_boundary.py:85. Changing only the metadata basename from SKILL.md to SKILLS.md made a direct read of the declared file raise FileNotFoundError. The native checker still printed that skills/guardrails was clean, and all seven focused tests passed. tests/test_install_boundary.py:84 removes the actual document, which exercises a different failure. An equivalent ./ prefix opened the original Git blob and passed.

Expected behavior comes from CLAUDE.md:17 identifies package.json as installer metadata and explicitly calls out the skill entry. README.md:87 names SKILL.md as the document the agent reads. The shipped package.json:21 points to that file.

Check the declared file before using its parent for the existing directory scan. Add a focused case that leaves SKILL.md present and verifies that a missing named entry exits nonzero with its path. Accept path spellings that resolve to the same file.

History comparison — related mechanism. November 23 PR #10 added declaration-based directory scanning. PR #14 supplied the missing-file and packaging controls incorporated into merged PR #13. The November 26 retained_good_tests section covers missing SKILL.md and clean packaging. Its findings guardrails-skill-01 through -04 and the November 29 round-three grading sections concern other contracts. The earlier packaging controls remove a file or directory, while this specimen changes only the declared filename.

Evidence classification — witnessed, missed fault.

[scripts/check_install_boundary.py L40](https://github.com/adewale/guardrails-skill/blob/c540848c1c7a48543224b7d3a8a8826db79a715c/scripts/check_install_boundary.py#L40) [scripts/check_install_boundary.py L85](https://github.com/adewale/guardrails-skill/blob/c540848c1c7a48543224b7d3a8a8826db79a715c/scripts/check_install_boundary.py#L85) [tests/test_install_boundary.py L84](https://github.com/adewale/guardrails-skill/blob/c540848c1c7a48543224b7d3a8a8826db79a715c/tests/test_install_boundary.py#L84) [package.json L21](https://github.com/adewale/guardrails-skill/blob/c540848c1c7a48543224b7d3a8a8826db79a715c/package.json#L21) [CLAUDE.md L17](https://github.com/adewale/guardrails-skill/blob/c540848c1c7a48543224b7d3a8a8826db79a715c/CLAUDE.md#L17) [README.md L87](https://github.com/adewale/guardrails-skill/blob/c540848c1c7a48543224b7d3a8a8826db79a715c/README.md#L87)

### The existing test names the missing document

A skill directory without SKILL.md must fail validation with a diagnostic identifying the missing document.

On the untouched package, the native checker exited 0 and the entry opened Git blob caf8435a408a3bb2f520f88ad7343b663fac905d. Removing that document in a separate copy made the checker exit 1 and print 'FAIL: skills/guardrails: missing SKILL.md'. The existing seven-test module passed on the clean control.

Expected behavior comes from README.md:87 identifies the installed document. tests/test_install_boundary.py:36 checks both exit status and diagnostic text, and tests/test_install_boundary.py:84 removes the canonical file while leaving its directory in place.

Retain test_missing_skill_md_fails and its process-level diagnostic check. It covers an incomplete shipped directory independently of a typo in installer metadata.

History comparison — no finding. November 23 PR #14 added this packaging test, which merged in PR #13. November 26 retained_good_tests also retained these real-process checks.

Evidence classification — retained, positive control.

[tests/test_install_boundary.py L84](https://github.com/adewale/guardrails-skill/blob/c540848c1c7a48543224b7d3a8a8826db79a715c/tests/test_install_boundary.py#L84) [tests/test_install_boundary.py L36](https://github.com/adewale/guardrails-skill/blob/c540848c1c7a48543224b7d3a8a8826db79a715c/tests/test_install_boundary.py#L36) [README.md L87](https://github.com/adewale/guardrails-skill/blob/c540848c1c7a48543224b7d3a8a8826db79a715c/README.md#L87)

## Executed checks

**Baseline** — The declared path opened blob caf8435a408a3bb2f520f88ad7343b663fac905d. The checker exited 0 and named skills/guardrails. The module ran seven tests and exited 0.

```text
From the audit root, python3 -B evidence/public/guardrails-skill/package_entry_replay.py sources/guardrails-skill, case pinned. In the isolated copy it runs python3 -B scripts/check_install_boundary.py and python3 -B -m unittest discover -s tests -p test_install_boundary.py -v.
```

**Fault** — Reading the declared path raised FileNotFoundError. The checker exited 0 and printed 'OK: installable skill boundary is clean: skills/guardrails'. The focused module ran seven tests and exited 0.

```text
The same package_entry_replay.py command, case filename-typo. Only package.json skill.entry changes to skills/guardrails/SKILLS.md. Both native commands run in this copy.
```

**Allowed** — The declared path opened the same Git blob as the clean control. The checker exited 0 and reported the same directory.

```text
The same package_entry_replay.py command, case equivalent-dot-path. Prefix the entry with ./ and run python3 -B scripts/check_install_boundary.py.
```

**Control** — The checker exited 1 and named the missing document in stderr: 'FAIL: skills/guardrails: missing SKILL.md'.

```text
The same package_entry_replay.py command, case missing-canonical-document. Remove the actual SKILL.md in an independent scratch copy and run python3 -B scripts/check_install_boundary.py.
```

## Invariant owner and independent checks

The publisher writes the entry path in package.json:21. scripts/check_install_boundary.py:38 can resolve and check that exact file once, then derive the directory from the validated path. Keep the independent directory checks for the prescribed SKILL.md and for unrelated repository material, including directories declared by Pi or a marketplace.

## Proposed pull requests

### Create · Validate the exact skill entry declared in package.json

Extend the current checker and its subprocess tests. A reader should be able to open the declared document. A stale basename should fail with the path, an equivalent ./ prefix should pass, and a missing canonical document should keep its own diagnostic.

The two frozen open PR heads and complete file lists were verified. #18 updates GitHub Actions versions in install-boundary.yml and ruff.yml. #15 changes the Ruff workflow triggers. Neither changes package discovery or the checker tests.

## Limits

- The local replay executed the packaging module and checker. Installer clients, plugin registration, live agents, and the eval harness were outside this sample. Actual installer handling of a stale skill.entry was unmeasured.

## Tooling observation

For a manifest file pointer, opening the exact declared file adds an independent expected result to a native directory check. Leaving the canonical sibling in place distinguished stale metadata from a missing package document.

## Evidence

The reviewer recorded the following files as opened. The Git tree and blob hashes independently identify those inputs.

| File at the frozen commit | Git blob |
|---|---|
| [CLAUDE.md](https://github.com/adewale/guardrails-skill/blob/c540848c1c7a48543224b7d3a8a8826db79a715c/CLAUDE.md) | `b564db63ccf7a92037e86fd9afb2d50fef807344` |
| [README.md](https://github.com/adewale/guardrails-skill/blob/c540848c1c7a48543224b7d3a8a8826db79a715c/README.md) | `2c1ee29f9b25e358dacb794c1adebe5ec73d3a2c` |
| [package.json](https://github.com/adewale/guardrails-skill/blob/c540848c1c7a48543224b7d3a8a8826db79a715c/package.json) | `a13fcdf3f1355142578b8b8c19797be7c19c3ee4` |
| [.claude-plugin/plugin.json](https://github.com/adewale/guardrails-skill/blob/c540848c1c7a48543224b7d3a8a8826db79a715c/.claude-plugin/plugin.json) | `175f53ccbf1d4a2e1ad146b7a753de29fe03138a` |
| [.claude-plugin/marketplace.json](https://github.com/adewale/guardrails-skill/blob/c540848c1c7a48543224b7d3a8a8826db79a715c/.claude-plugin/marketplace.json) | `82eec06653567cb8e54af8b379e268a5c3f9dbd5` |
| [skills.sh.json](https://github.com/adewale/guardrails-skill/blob/c540848c1c7a48543224b7d3a8a8826db79a715c/skills.sh.json) | `6fee5b973e3bf53120a17273feb01656f3f6ac94` |
| [scripts/check_plugin.py](https://github.com/adewale/guardrails-skill/blob/c540848c1c7a48543224b7d3a8a8826db79a715c/scripts/check_plugin.py) | `5579b74b54db228c7edd47b77fbad3501d2a72ed` |
| [tests/test_plugin_manifest.py](https://github.com/adewale/guardrails-skill/blob/c540848c1c7a48543224b7d3a8a8826db79a715c/tests/test_plugin_manifest.py) | `97c1b542a031d986704c0dab262394d4ef76f7ff` |
| [.github/workflows/install-boundary.yml](https://github.com/adewale/guardrails-skill/blob/c540848c1c7a48543224b7d3a8a8826db79a715c/.github/workflows/install-boundary.yml) | `be8d2b7b46bdddd96e9378c3cee2917083a50db1` |
| [.github/workflows/ruff.yml](https://github.com/adewale/guardrails-skill/blob/c540848c1c7a48543224b7d3a8a8826db79a715c/.github/workflows/ruff.yml) | `0528404cdd082c0e8608d6c761e52b51e941cd64` |
| [.github/workflows/action-pinning.yml](https://github.com/adewale/guardrails-skill/blob/c540848c1c7a48543224b7d3a8a8826db79a715c/.github/workflows/action-pinning.yml) | `cf5e6ea0f87f6240c040b5f3bd8f4be39716095f` |
| [scripts/check_install_boundary.py](https://github.com/adewale/guardrails-skill/blob/c540848c1c7a48543224b7d3a8a8826db79a715c/scripts/check_install_boundary.py) | `901e676db0b45e53355a664b6e50999ab6309ee2` |
| [scripts/check_skill_budget.py](https://github.com/adewale/guardrails-skill/blob/c540848c1c7a48543224b7d3a8a8826db79a715c/scripts/check_skill_budget.py) | `68b810c41e24313216e505fc40056ab49e12e02f` |
| [tests/test_install_boundary.py](https://github.com/adewale/guardrails-skill/blob/c540848c1c7a48543224b7d3a8a8826db79a715c/tests/test_install_boundary.py) | `bac7f1dcfcc41fa3d2a0bb09f68dca1e160c4b2d` |
| [skills/guardrails/SKILL.md](https://github.com/adewale/guardrails-skill/blob/c540848c1c7a48543224b7d3a8a8826db79a715c/skills/guardrails/SKILL.md) | `caf8435a408a3bb2f520f88ad7343b663fac905d` |
| [skills/guardrails/references/language-defaults.md](https://github.com/adewale/guardrails-skill/blob/c540848c1c7a48543224b7d3a8a8826db79a715c/skills/guardrails/references/language-defaults.md) | `eb871ac1385381bb6ae0c13739081fcdf4471aef` |
| [skills/guardrails/references/tool-building.md](https://github.com/adewale/guardrails-skill/blob/c540848c1c7a48543224b7d3a8a8826db79a715c/skills/guardrails/references/tool-building.md) | `aaa12b5d46039a5fb137a524d30a57e58e56f11e` |
| [skills/guardrails/assets/notation-templates/reproduction-script.sh](https://github.com/adewale/guardrails-skill/blob/c540848c1c7a48543224b7d3a8a8826db79a715c/skills/guardrails/assets/notation-templates/reproduction-script.sh) | `58be40e31ed53f43690021cf126a9d777f852a1a` |

Focused receipts and supporting files

| File | SHA-256 |
|---|---|
| [package_entry_receipt.json](../evidence/guardrails-skill/package_entry_receipt.json) | `3495e33f224ac44b3909f7f0e915f63e4098e50665db12409d68f1cf2d3ebde5` |
| [package_entry_replay.py](../evidence/guardrails-skill/package_entry_replay.py) | `5f3c9d5c16bfef5af96538c63e8c01144c77f06627c73649679e2edb4500d8e1` |

Frozen-head default-branch workflow receipts

| Workflow | Event | Recorded result |
|---|---|---|
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv - Update #1731574753](https://github.com/adewale/guardrails-skill/actions/runs/45741068291) | dynamic | success |
| [github_actions in /. - Update #1731574686](https://github.com/adewale/guardrails-skill/actions/runs/45741064624) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv - Update #1715576986](https://github.com/adewale/guardrails-skill/actions/runs/44442818316) | dynamic | success |
| [github_actions in /. - Update #1715576900](https://github.com/adewale/guardrails-skill/actions/runs/44442814945) | dynamic | success |
| [github_actions in / for actions/checkout, actions/setup-python, astral-sh/setup-uv - Update #1697263140](https://github.com/adewale/guardrails-skill/actions/runs/43140006373) | dynamic | success |
| [github_actions in /. - Update #1697263057](https://github.com/adewale/guardrails-skill/actions/runs/43140003762) | dynamic | success |
| [github_actions in /. - Update #1683220516](https://github.com/adewale/guardrails-skill/actions/runs/42037526502) | dynamic | success |
| [github_actions in /. - Update #1683220465](https://github.com/adewale/guardrails-skill/actions/runs/42037518953) | dynamic | success |
| [install-boundary](https://github.com/adewale/guardrails-skill/actions/runs/42037507490) | push | success |
| [Action pinning](https://github.com/adewale/guardrails-skill/actions/runs/42037507691) | push | success |
| [Ruff](https://github.com/adewale/guardrails-skill/actions/runs/42037507805) | push | success |

Earlier test-quality pull requests on cited source paths

| Historical PR | Shared files |
|---|---|
| [#10 Add install boundary CI and tighten install docs](https://github.com/adewale/guardrails-skill/pull/10) | `scripts/check_install_boundary.py` |
| [#13 Register the plugin hooks, gate the eval manifest, fix the round-3 oracle, and add the first unit tests](https://github.com/adewale/guardrails-skill/pull/13) | `tests/test_install_boundary.py` |
| [#14 Test audit: fix the round-3 eval oracle passing ALLOW, add oracle and install-boundary tests](https://github.com/adewale/guardrails-skill/pull/14) | `tests/test_install_boundary.py` |

Open pull requests at enrollment

| Pull request | Verified changed paths |
|---|---|
| [#18 Bump the github-actions group with 3 updates](https://github.com/adewale/guardrails-skill/pull/18) | 2 |
| [#15 Avoid duplicate CI runs on pull request branches](https://github.com/adewale/guardrails-skill/pull/15) | 1 |
