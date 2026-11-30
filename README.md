# testing-best-practices

[![skills.sh](https://skills.sh/b/adewale/testing-best-practices)](https://skills.sh/adewale/testing-best-practices)

An agent skill that enforces testing best practices when writing, reviewing, or improving tests. Built from 25 research documents covering real-world testing patterns across 16 GitHub accounts, three engineering organizations, books, and long-form testing literature; grounded in practitioner work from Kent Beck (TDD) to TigerBeetle (deterministic simulation), Jane Street (expect tests), Ward Cunningham (Fit/customer examples), Salvatore Sanfilippo / antirez (Redis-style differential fuzzing and testability seams), and an analysis of the Google Testing Blog's feed-enumerated 404-post archive (test sizes, flake data, mutation testing at scale, the test-double canon; raw batch artifacts were not retained).

![A typographic ledger of the sixteen testing techniques this skill teaches, organised into three tiers — Always (Unit, Smoke, Regression); When triggered (Property-based, End-to-end, Doc/Code sync, Contract, VCR cassette, Characterization, Differential, Golden file, Pirate/Conformance); With caution (Visual/Screenshot, Mutation, Performance, Fuzz). A top strip frames the red-green-refactor rhythm: a test that fails first, the smallest code that passes, clean up while green.](research/diagrams/skill-ledger.png)

## What it does

When an agent uses this skill, it produces higher-quality tests than it would on its own. Specifically:

- **Property-based tests reach meaningful behavior** with input domains and independent semantic oracles matched to the claim
- **Fuzzing is used proportionally**: targets, seed replay, active discovery, and long campaigns are treated as different evidence and cost decisions
- **Assertions get stronger**: meaningful behavior/state/error checks replace `toBeDefined()`, truthy/not-empty checks, and logs
- **Error-handling paths are exercised** with injected downstream failures instead of only invalid-input tests
- **Concurrency contracts are pinned** with contention-driving tests and race-detector guidance rather than observational `t.Log` output
- **Better oracles appear**: shadow models, differential checks, statistical/recall thresholds, whole-state digest roundtrips, customer-readable examples, and pre-mask assertions when the risk boundary calls for them
- **Assessments become structured** with severity-prioritized findings (P0/P1/P2/P3) instead of ad-hoc lists
- **Anti-patterns get detected**: skipped/focused tests, logging-instead-of-asserting, mock-everything "integration" tests, weak assertions, sleeps, live-network tests, blind snapshot updates, and fault-masking assertions
- **Language-appropriate patterns** are used: table-driven tests in Go, `#[test]` modules in Rust, Vitest + fast-check in TypeScript, pytest + Hypothesis in Python

## Install

```bash
npx skills add adewale/testing-best-practices
```

Record the skill version you applied (for example in your repo's testing doc) so guidance the skill later retracts can be traced; see the "Retracted guidance" list in `CHANGELOG.md`.

Skills appear on skills.sh automatically after users install the repo with the skills CLI. Install counts and leaderboard rankings come from anonymous CLI telemetry; opt out with `DISABLE_TELEMETRY=1`. The repo page customization in `skills.sh.json` is picked up after the repository is seen by telemetry and the cache refreshes.

## Agent compatibility

The installable skill directory is `testing-best-practices`. It uses the Agent Skills `SKILL.md` format and is configured for Codex, OpenCode, Pi, Gemini CLI, and Claude Code.

| Agent/client | Install or use |
|---|---|
| Codex | `cp -R testing-best-practices ~/.codex/skills/testing-best-practices` |
| OpenCode | `cp -R testing-best-practices ~/.config/opencode/skills/testing-best-practices` or use `.opencode/skills/testing-best-practices` in a project |
| Pi | `pi install https://github.com/adewale/testing-best-practices` or `pi --skill testing-best-practices` |
| Gemini CLI | `gemini skills install https://github.com/adewale/testing-best-practices --path testing-best-practices` or copy to `.gemini/skills/testing-best-practices` |
| Claude Code | `npx skills add adewale/testing-best-practices` or copy to `.claude/skills/testing-best-practices` |

## Use

After installation, ask your coding agent to use the skill when tests are being written, reviewed, or repaired:

```text
Use testing-best-practices to review these tests for false confidence, mock drift, flaky timing, weak assertions, and missing error paths.
```

The skill routes itself by task mode (write, assess, upgrade, detect), detects the repository language/framework, then loads only the relevant reference files.

For an existing suite, use the [test-audit workflow and reusable task brief](testing-best-practices/references/test-audit.md). It provides candidate searches, retain/repair/consolidate/delete decisions, a contract-preservation ledger, and old-versus-new fault checks before removing coverage. Search signals start an investigation; they do not authorize deletion.

The [PR evidence catalogue](research/test-quality-pr-audit-2026-11-23/catalogue.md) records the owner's historical test-quality work, including unmerged and overlapping attempts. The [synthesis](research/TEST_QUALITY_PR_SYNTHESIS_2026-11.md) connects those findings and OpenClaw's Test Audit skill to the workflow.

A [historical campaign decision replay](research/campaign-replay-2026-11-26/README.md) tested nine scenarios across no-skill, pre-PR and PR #41 arms. All three passed 9/9; this screen found no incremental benefit from the new guidance and does not establish reliable campaign prevention.

The [larger four-arm follow-up](research/campaign-replay-2026-11-27/RESULTS.md) compared no guidance, earlier PR41, a revised candidate and OpenClaw. Its historical screen scored 7/9, 9/9, 8/9 and 9/9; the candidate missed a public rejection path. Nine reports delivered larger-suite repairs in Mermaid, Keyboardia and PDA, with native fault and permitted-change controls. Interruptions and a failed judge remain recorded. The subsequent E79 repair has deterministic controls; the historical screen was not rerun for it.

A [fresh head-to-head audit of Agentic Mermaid](research/mermaid-skill-comparison-2026-11-27/README.md) then applied current skill 0.3.3 and OpenClaw independently to the full source with native Bun. Each found three distinct test gaps; a CI setup defect and a separate CLI/help mismatch were recorded separately. Parent native controls reproduced the material contrasts. The findings are complementary; one audit per skill does not establish superiority.

A [frozen comparison on newly authored test gaps](research/unseen-comparison-2026-11-30/RESULTS.md) used nine independent Astra 6.2 Max attempts across 0.3.5, OpenClaw and no guidance. Every arm repaired 6/6 target gaps, retained 6/6 sampled protections and passed 9/9 conforming executions. The capped finding scores were 5/6, 5–6/6 and 6/6 respectively, with zero false positives among 12 scored claims per arm. Commands totaled 238, 179 and 114; token and monetary cost were unavailable. Both blind reviews, their counting disagreement, permitted-change controls and all raw submissions are retained. These small cases show no repair advantage for our skill.

The subsequent [0.3.6 tooling repairs](research/tool-repairs-2026-11-30/README.md) make the persistence grader execute submitted tests and accept equivalent codecs, decode JSON/YAML recordings before inspecting their shape, and narrow the static API screen's claim. The entry now routes to detailed principles rather than loading them all. The frozen study evaluated 0.3.5; native calibration of these repairs does not establish model uplift for 0.3.6.

The [November 30 project audit](research/test-quality-audit-2026-11-30/README.md) reviews bounded owners in every one of the 61 eligible public projects, with per-project findings, native evidence and a [PR queue](research/test-quality-audit-2026-11-30/QUEUE.md). It separates current product behavior, missed faults, rejected permitted changes and useful existing checks, and reconciles earlier findings and open PRs. Owner-only reports remain outside this repository.

The [state and ownership follow-up](research/state-machine-audit/VERIFICATION.md) adds an explicit transition audit and optional finite state-map checker. Paired process controls verify the repaired runner's treatment of complete, rejected and unavailable evidence. The [two-year portfolio review](research/state-portfolio-audit-2026-11-29/reports/public/PORTFOLIO.md) applies this approach to bounded paths in each enrolled public repository; private reports remain outside this repository. It separates witnessed behavior, candidates and prior-audit overlaps. The [Mermaid repair packet](research/mermaid-structural-repair-2026-11-29/README.md) includes the seven-finding patch, native controls and performance limitations.

## How it works

The skill operates in four modes:

| Mode | When | What it does |
|------|------|-------------|
| **Write** | Writing new tests | Red-Green-Refactor TDD, property-based tests, boundary values, error-path coverage, concurrency contracts, validation loop |
| **Assess** | Reviewing existing tests | Structured quality audit including execution reachability, generator/oracle fidelity, lifecycle depth, and suite shape |
| **Upgrade** | Improving weak tests | Prioritized fixes for flaky, weak, or sabotaged tests |
| **Detect** | Finding hidden problems | Unconditional skips, print-not-assert, ordering dependencies, tests that fake coverage |

Language-specific guidance loads on demand based on the project's language. Advanced pattern references load only when their trigger condition matches (e.g., `references/characterization-testing.md` loads only when refactoring legacy code). This keeps token usage efficient.

## What's covered

### Core principles (always loaded, ~4,700 estimated tokens)

- Red-Green-Refactor TDD, with honest red-vs-green evidence reporting
- Test quality over quantity (Kent Beck's Test Desiderata, assertion strength, coverage as a map rather than proof)
- Real behavior over mocks, with a preference hierarchy from real local objects to fakes, stubs, and only then framework mocks
- Property-based testing with deliberate input layers, independent oracles, and replayable failures
- Coverage-guided fuzzing for risk-justified hostile-input boundaries, with targets separated from campaigns and seed replay separated from active discovery
- Error-handling path testing via injected downstream failures, timeouts, partial responses, and I/O errors
- Concurrency contract testing under contention and race detectors/thread sanitizers
- E2E, integration, contract, documentation-code sync, and external-boundary testing at the smallest useful tier
- Characterization testing for legacy refactors
- Differential, shadow-model, statistical-oracle, pirate/conformance, golden/snapshot, VCR/recorded-fixture, exhaustive, and mutation-style testing when the risk boundary calls for them
- Test data builders, customer-readable examples, fixtures, and logging fakes that keep test intent visible
- Correctness by construction: put each internal invariant under one owning type, schema or transition; use property tests to search for violations and model-gap tests to challenge the representation
- Implicit state-machine audits: map states, transition authority, ownership and asynchronous interleavings; distinguish code witnesses, bounded model results and design opportunities
- Gate integrity: whether each check runs and can fail (dead, always-green, and unreachable gated tiers), vacuous passes, and testing custom checkers from both sides
- Validation loop before reporting done, including checks for weak assertions, skips, sleeps, live network, mock drift, fault masking, and unverified TDD claims

### Reference files (loaded on demand)

**Language-specific** (one loaded per project):

| File | Content |
|------|---------|
| `references/python.md` | pytest, Hypothesis collection/input domains/replay, VCR cassettes, async testing, CLI testing |
| `references/typescript.md` | Vitest, fast-check collection/replay/command semantics, Playwright, mock contract tests, API clients |
| `references/go.md` | Table-driven tests, Rapid versus native fuzzing, seed replay versus active discovery, `t.TempDir()`, `httptest`, build tags, `testdata/`, `t.Helper()` |
| `references/rust.md` | `#[test]`, proptest, exhaustigen, cargo-mutants, CLI binary tests |

**Always available**:

| File | Content |
|------|---------|
| `references/antipatterns.md` | 14 anti-patterns with detection signals, severity levels, and fixes |
| `references/test-types.md` | Decision guide with Step Zero (types-vs-tests), trust-boundary lens, and 3-tier hierarchy |

**Topic-specific** (loaded only when the trigger matches):

| File | Trigger |
|------|---------|
| `references/property-based-testing.md` | Writing or reviewing properties, generators, stateful models, or replay behavior |
| `references/fuzzing.md` | Designing or operating a risk-justified coverage-guided target or campaign |
| `references/characterization-testing.md` | Refactoring legacy code |
| `references/differential-testing.md` | Reimplementing algorithms, multi-language SDKs, shadow models, approximate/probabilistic outputs |
| `references/golden-file-testing.md` | Transformation pipelines, snapshot tests, promote workflow, save/load or migration roundtrips |
| `references/deterministic-time.md` | Code depends on time, timers, scheduling, flaky time tests, or background work reachable only by sleeps |
| `references/vcr-cassettes.md` | Code calling external APIs |
| `references/doc-sync-testing.md` | CLI commands, plugin hooks, or verification claims in docs and agent instructions |
| `references/gate-integrity.md` | CI/hooks/test-config changes, gated or scheduled tiers, "is this check running and can it fail?", deploy verification |
| `references/test-audit.md` | Auditing and repairing existing tests, deciding what to retain/consolidate/delete, and proving retained contracts survive |
| `references/test-audit-patterns.md` | Larger-suite sampling, failure/recovery witnesses, meaningful coverage denominators and layer-retirement preservation |
| `references/checker-calibration.md` | Custom grader controls, real command routing, failed/provisional results and compatible evaluation measurements |
| `references/mutation-testing.md` | Focused mutation diagnostics, survivor triage, and recurring-lane safety |
| `references/combinatorial-testing.md` | Large interacting-factor matrices and cost-aware covering portfolios |
| `references/exhaustive-testing.md` | Small state spaces (booleans, enums) |
| `references/mathematical-properties.md` | Domain objects with arithmetic |
| `references/test-data-builders.md` | Need factories, fixtures, assertion helpers, or customer-readable examples |
| `references/correctness-by-construction.md` | Repeated internal guards, "should never happen" tests, duplicated status, borrowed mutable data, or a representation that permits invalid states |
| `references/state-machine-audit.md` | Implicit lifecycles, races, stale completions, lost updates, and deciding whether a structural change would replace repeated defensive checks |

For an explicitly requested state audit, start with: “Find implicit state machines in this codebase. Map their states and transitions, and flag any invalid states, races, or lost updates.” Ordinary test assessments use this workflow only when a selected defect or test involves state ownership. Read the implementation and contract, then replay a bounded witness through its real owner. The reference explains when [everystate](https://github.com/mattzcarey/everystate) can help explore interleavings and compare recorded traces. The [experimental hand-written graph checker](research/state-machine-audit/STATE-MAP.md) remains a research aid and is excluded from the installed skill.

## Eval and validation status

The project now uses layered evals rather than a single public prompt table:

| Layer | Current state |
|------|---------------|
| Development eval suite | 82 cases in `skill-development/evals/evals.json`: 39 write, 19 upgrade, 22 assess, 2 detect |
| Hidden probes | 18 hard/adversarial probes tracked by eval-health metadata |
| Shared benchmark | 48 cases and 10 materializable ablations in `evals/shared-benchmark.json`, validated by the `skill-benchmark` CLI |
| Fixture oracles | 59 fixture oracles; each good sample passes and every bad sample fails. Executable controls cover timing, retry recovery, real SQLite, public-verdict propagation and mutation sensitivity; E78 also requires that two equivalent mutants survive |
| Ablation study | 44 sub-agent runs (Sonnet+Opus × base/current/new arms), all cells pass; results in `skill-development/evals/scorecard.md` |
| Mutation mini-repos | 3 seeded mutants killed across JavaScript, Python, and Go |
| Best-practices audit | Regression guard: all 110 checks pass, including adversarial-probe coverage for new technique sections. A pass means no known regression, not a quality score |
| Local gate | `python3 skill-development/scripts/check-all.py` passes. `score-skill-version.py` is a static regression rubric (all checks pass); it no longer discriminates between versions, so read it as a guard, not a grade |
| Archived | The 12-case public prompt set from 2026-05 is in `evals/archive/`; no gate reads it |

Run the full local non-LLM gate with:

```bash
python3 -m pip install -r skill-development/evals/requirements.txt
python3 skill-development/scripts/check-all.py
```

Eval definitions, rubrics, schema, scorecards, and health tracking live under `skill-development/evals/`; historical iteration outputs live under `testing-best-practices-workspace/`.

## Research corpus

Built from analysis of testing patterns across 16 GitHub accounts and three engineering organizations, backed by 27 Markdown research files:

- [kentbeck](https://github.com/kentbeck) -- Test Desiderata (12 properties of good tests), TCR, MoneyPython; books: TDD: By Example (red/green/refactor, test list, green-bar strategies, testing patterns), XP Explained (test-what-might-break, 100% rule, ten-minute build), Tidy First? (behavior vs. structure changes)
- [npryce](https://github.com/npryce) (GOOS co-author) -- factcheck, snodge, make-it-easy, worktorule; GOOS book: walking skeleton, double feedback loop, listen-to-your-tests, mock roles not objects, allow queries / expect commands
- [graydon](https://github.com/graydon) (Rust creator) -- exhaustigen-rs, proptest-arbitrary-interop
- [karpathy](https://github.com/karpathy) -- differential testing against PyTorch/tiktoken
- [kepano](https://github.com/kepano) -- fixture-based golden file testing (defuddle)
- [maryrosecook](https://github.com/maryrosecook) -- gitlet test suite, file tree builders
- [simonw](https://github.com/simonw) (datasette, sqlite-utils, llm) -- documentation-as-tests, VCR cassettes
- [bradfitz](https://github.com/bradfitz) (Go team) -- protocol-faithful fake servers
- [joewalnes](https://github.com/joewalnes) -- minimalist testing frameworks
- [ivanmoore](https://github.com/ivanmoore) -- TDD katas, mock object exercises
- [adewale](https://github.com/adewale) -- property-based testing, mock fidelity, test quality audits; the 2026-09 portfolio verification audit (`research/PORTFOLIO_VERIFICATION_AUDIT_2026-09.md`) re-checks those repos and adds gate liveness/integrity, vacuous-pass, and agent-era coupling lessons; `research/IMPLEMENTATION_LOCK_IN_2026-09.md` measures how hashes, pins and byte-exact oracles lock in implementations across those repos, with a literature review and the changes this skill needs
- [chrischabot](https://github.com/chrischabot) -- 5-tier test architecture, API scenario tests
- [tirsen](https://github.com/tirsen) -- retry patterns
- [antirez](https://github.com/antirez) (Redis creator) -- differential fuzzing vs. a reference oracle, digest roundtrips, `DEBUG` as a testability surface, recall testing for approximate algorithms, agent-as-QA
- [danluu](https://github.com/danluu) -- random/coverage-guided generation thesis, "world's dumbest fuzzer" (Fuzz.jl: seed/try-catch-log/denylist harness mechanics), differential testing (csv), fault injection (fs-errors), solver-backed generation (kodkod-clj, secvisor-formal-verification)
- [WardCunningham](https://github.com/WardCunningham) (wiki/Fit/CRC inventor) -- Fit customer-readable example tables, CHECKS validation patterns, domain DSLs in test suites (wiki-client), characterization harnesses (sudokuku), test-investment-tracks-lifetime, "preserve and protect [the test suite] as if it were code" (EPISODES)
- [tigerbeetle](https://github.com/tigerbeetle) -- deterministic simulation, state-machine invariants, fault injection, testability by design
- [janestreet](https://github.com/janestreet) -- expect tests, library-level simulation, `Time_source`, Bonsai testing
- [Google Testing Blog](https://testing.googleblog.com/) -- analysis of the feed-enumerated 404-post archive (2007–2026; see the retained metadata receipt and artifact limitation): enforceable small/medium/large test sizes, feedback-loop-over-realism (70/20/10 pyramid → SMURF), fleet-scale flakiness data (size beats tool choice), fidelity-ranked test doubles with owner-maintained fakes and contract suites, DAMP test style, changelist coverage bands, mutation testing with arid-mutant suppression, TotT/incentive-driven testing culture

Research documents are in `research/`: practitioner/account/org lesson notes plus methodology and cross-cutting literature, antipattern, decision-tree, novel-testing, and correctness-by-construction notes. The research process itself is captured in `research/METHODOLOGY.md` — a minimum checklist (GitHub history including actual test files and commit authorship, books, long-form writing, talks/interviews, pre-GitHub tools, post-mortems and criticism), explicitly framed as a floor rather than a ceiling.

## Project structure

```
testing-best-practices/             # The installable skill (ships to agents)
  SKILL.md                          # Core instructions (~240 lines)
  references/                       # Loaded on demand
    python.md                       # Language: Python / pytest / Hypothesis
    typescript.md                   # Language: TypeScript/JavaScript / Vitest/Jest/fast-check/Playwright
    go.md                           # Language: Go
    rust.md                         # Language: Rust
    antipatterns.md                 # Always: detection signals + fixes
    test-types.md                   # Always: decision guide and test-tier hierarchy
    characterization-testing.md     # Topic: legacy code
    correctness-by-construction.md  # Topic: types/schemas/contracts vs tests
    state-machine-audit.md          # Topic: states, transitions, interleavings and code witnesses
    deterministic-time.md           # Topic: clock injection, time virtualization, async/background seams
    differential-testing.md         # Topic: reference implementations, ports, SDKs, shadow/statistical oracles
    doc-sync-testing.md             # Topic: documentation drift
    gate-integrity.md               # Topic: dead/always-green gates, gated tiers, vacuous passes, deploy truth
    exhaustive-testing.md           # Topic: small state spaces
    fuzzing.md                      # Topic: coverage-guided targets, corpora, replay, campaign tiers
    golden-file-testing.md          # Topic: transformation pipelines, snapshot tests, digest roundtrips
    mathematical-properties.md      # Topic: algebraic laws
    mutation-testing.md             # Topic: focused mutation diagnostics and recurring-lane safety
    combinatorial-testing.md        # Topic: cost-aware covering portfolios and registry enrollment
    property-based-testing.md       # Topic: generators, independent oracles, collection, replay
    test-data-builders.md           # Topic: factories, fixtures, and customer-readable examples
    vcr-cassettes.md                # Topic: external APIs and recorded fixtures

research/                           # Source material (does not ship)
  METHODOLOGY.md                    # How we research a practitioner (a floor, not a ceiling)
  LESSONS_FROM_*.md                 # One file per practitioner/account/org (incl. LESSONS_FROM_GOOGLE_TESTING_BLOG.md)
  PORTFOLIO_VERIFICATION_AUDIT_2026-09.md  # Cross-repo audit of adewale's verification mechanisms; skill-change backlog
  DESIGN_FOR_TESTABILITY_LITERATURE.md
  COMBINATORIAL_TEST_PORTFOLIOS.md
  ANTIPATTERNS.md
  CORRECTNESS_BY_CONSTRUCTION.md
  DECISION_TREE.md
  NOVEL_TESTING_TYPES.md

evals/                              # Public/shared prompt eval assets
  shared-benchmark.json             # 48 shared benchmark cases
  shared-harness.md                 # Shared harness contract
  archive/                          # Retired 2026-05 public prompt evals and their files (no gate reads them)
  fixtures/                         # Runnable prompt fixtures
  oracles/                          # Shared fixture oracle helpers

skill-development/                  # Development-only evals and quality gates
  evals/                            # 82 rubric evals, schema, scorecard, health plan, fixture oracles
  scripts/check-all.py              # Runs all local non-LLM gates
  scripts/                          # Static audit, oracle runners, mini-repos, prompt-eval runner, scoring tools

skills.sh.json                      # skills.sh presentation metadata
skills-lock.json                    # skills CLI lockfile
testing-best-practices-workspace/   # Historical eval results by iteration
```

## Development

Install `skill-development/evals/requirements.txt` before running the development gates. Registry shape comes from the published JSON Schema, evaluated by `jsonschema`; fixture ownership and suite coverage add semantic checks. The prompt runner and experimental state-map checker remain stdlib-only. The installed skill contains Markdown guidance.

Run all local checks before proposing skill changes:

```bash
python3 skill-development/scripts/check-all.py
```

That command runs the static audit, eval-shape checks, pinned Skill Eval Harness manifest/ablation validation, fixture oracle self-tests, mutation-backed mini-repos, eval-health report, best-practices audit, and skill version scoring. Generated prompt runs and caches should stay out of the installable skill directory.

## Scope and limitations

- This is an **agent skill**, not a standalone test runner, assertion library, or framework.
- It works generically with any language, but detailed on-demand references currently cover Python, TypeScript/JavaScript, Go, and Rust.
- The local gate is non-LLM and deterministic; prompt-output quality still needs periodic review with hidden/rotating evals as model behavior changes.

## License

MIT
