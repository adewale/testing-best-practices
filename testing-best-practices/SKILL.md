---
name: testing-best-practices
description: >
  Enforce testing best practices when writing, reviewing, or improving tests.
  Covers TDD/red-green-refactor, property-based testing, real objects over
  mocks, correctness by construction, assertion quality, E2E/contract tests,
  flaky-test upgrades, mock-reality drift, mutation-style gap analysis, and
  sabotaged/skipped/weak tests. Use when writing tests, reviewing test quality,
  fixing flaky tests, improving coverage quality, or when the user mentions
  TDD, testing, coverage, mocks, invariants, types vs tests, defense in depth,
  implicit state machines, races, lost updates, fuzzing, or generative testing.
compatibility: Agent Skills clients including Codex, OpenCode, Pi, Gemini CLI, and Claude Code.
metadata:
  author: adewale
  version: "0.3.6"
---

# Testing Best Practices

This skill has four modes:

1. **Write** — add tests or test-first bug fixes/features.
2. **Assess** — review an existing suite for quality, not just coverage.
3. **Upgrade** — strengthen weak/flaky/over-mocked tests.
4. **Detect** — find skipped, sabotaged, fake-coverage, or gap-prone tests.

## First 90 seconds

Before writing, assessing, or changing tests:

1. **Detect language/framework** from repo files and adjacent tests.
2. **Read nearby tests** for naming, fixtures, builders, assertion style, and runner commands.
3. **Find the nearest validation command** before broad full-suite commands.
4. **Identify the risk boundary**: pure logic, internal component boundary, external API, UI/user journey, security boundary, hostile-input parser, or type/schema invariant.
5. **Classify the change and asset**: behavior change vs. structure/tidying, reusable library vs. throwaway probe, customer-facing rule vs. internal helper.
6. **Choose the smallest useful test tier** from `references/test-types.md`.
7. **Load only relevant references** from the matrix below.

If the language is unsupported by a dedicated reference, follow project conventions plus the generic principles here.

## Reference matrix

For Write mode or a substantive test rewrite, load the relevant sections of
`references/working-principles.md` for TDD, assertion design, mocks and validation.
For Assess/Detect, start with `references/test-audit.md`; load other references
when a selected contract or finding needs them. Do not read every reference or
start another campaign merely to complete this matrix.

Load by the selected question:
- Test type selection → `references/test-types.md`
- Anti-pattern detection → `references/antipatterns.md`

Language/framework references:
- Python / pytest / Hypothesis → `references/python.md`
- TypeScript/JavaScript / Vitest/Jest/fast-check/Playwright → `references/typescript.md`
- Go / testing / testing.F / Rapid → `references/go.md`
- Rust → `references/rust.md`

For property-based testing or coverage-guided fuzzing, also load the matching language reference: collection, discovery, and replay differ by engine. If the selected engine is not documented here, follow its project documentation rather than transferring another engine's behavior.

Topical references by trigger:
- Auditing, repairing, consolidating, or deleting existing tests → `references/test-audit.md`. Start with candidates; record contracts, expected-value provenance, decisions, and remaining proof before edits. Compare old and keeper tests against the same credible faults when moving contracts.
- Sampling a larger suite or choosing a failure/recovery witness → `references/test-audit-patterns.md`. Report inventory, selected strata, files actually read and unrun tiers; a sample cannot justify retiring an unexamined layer.
- Custom checkers, graders, evaluation scores, or claims of model/skill improvement → `references/checker-calibration.md`. Exercise the public scoring route, preserve process failures and compare compatible measurements.
- Writing/reviewing property tests, choosing a property, generator design, stateful/model-based testing, seeds and replay → `references/property-based-testing.md`
- Coverage-guided targets or campaigns for exposed/custom parsers, native or unsafe decoders, crash-prone boundaries, or security tooling whose crash disables a check → `references/fuzzing.md`
- Legacy/refactor safety → `references/characterization-testing.md`
- Reimplementation, port, multi-language SDK, custom data structure with no reference, or approximate/probabilistic/ANN/ranking output → `references/differential-testing.md`
- Complex outputs, snapshots, transformation pipelines, save/load or migration roundtrips → `references/golden-file-testing.md`
- Time, timers, schedules, sleeps, flaky time tests, background threads/async work tests can only reach by sleeping → `references/deterministic-time.md`
- External APIs, recorded real responses, mock drift → `references/vcr-cassettes.md`
- CLI/plugin/docs registry sync, or verification claims in docs and agent instructions → `references/doc-sync-testing.md`
- Mutation testing, mutation scores/survivors, recurring mutation lanes, or high coverage but escaping bugs → `references/mutation-testing.md`. For recurrence, no completed target-CI baseline or demonstrated fault-class bite means no schedule; never copy an absolute score floor.
- Finite state spaces or expensive cross-products → `references/exhaustive-testing.md`
- Large configuration/feature/runtime matrices, pairwise replacement, or interacting factors → `references/combinatorial-testing.md`. Preserve fixed regressions and exact registry enrollment; use named variable-strength groups and shadow evidence before deletion.
- Arithmetic/domain operators/laws → `references/mathematical-properties.md`
- Fixtures/builders/assertion helpers → `references/test-data-builders.md`
- Same invariant checked across layers, type-vs-test decisions, invalid states → `references/correctness-by-construction.md`
- Implicit state machines, split ownership, stale completions, or lost updates → `references/state-machine-audit.md`. Map transitions to code and test a reachable witness.
- CI/hooks/test-config changes, gated or scheduled tiers, "is this check running and can it fail?", deploy verification → `references/gate-integrity.md`

## Decision bar

- Name the observable contract, a credible regression and the missing proof before adding a test. Extend the existing owner when it covers that contract.
- Derive expectations independently of the SUT. Check the returned or persisted result the test is about; matching vocabulary or source strings is not proof.
- For checker calibration or suspected implementation locks, pair a credible fault with a permitted change. Pins add value when they fix the promised behavior, and constrain implementation when they fix what the change should permit.
- Assertion count is a heuristic, not a law. Judge the oracle, not a count, coverage percentage, deletion target or mutation quota.
- Give repeated internal invariants one enforcing owner when production changes are in scope. Keep independent ingress, security, real-engine and external-failure proof. For tests only, record a production redesign as a follow-up.
- Inspect a bounded state protocol only when a selected defect involves ownership, aliases, races, stale completion or recovery, or the user explicitly requests it.
- Report inventoried, read and executed scope separately. A sample cannot justify deleting an unexamined tier. Source search hits are candidates, not convictions.
- A lesson need not create a permanent guard. Prefer the existing native test and owner; a recurring lane needs a demonstrated risk and operating evidence.

## Validation loop and final report

Run the nearest native command. Exercise a relevant failing control and a valid
alternative when feasible; preserve existing independent guarantees. Report red
evidence separately from green evidence, and blocked validation as unavailable.
Use process status and the actual CI entry point; do not infer success from log
text, a skipped target or an empty collection.

Keep the final report concise: tests changed/assessed; behavior covered; commands
run and Results; exact-head CI status; scope and Gaps / risks; follow-ups. Do not
claim TDD, full-suite coverage, campaign prevention or skill improvement beyond
the observed evidence. Detailed mode workflows and examples remain in
`references/working-principles.md`.
