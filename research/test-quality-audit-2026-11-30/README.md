# Public project test-quality audit, November 30, 2026

All **61 enrolled public projects** have a dedicated Astra 6.2 Max review.
Eligibility was creation, push or PR activity on or after January 1, 2025.
Forks and archived projects remained eligible. The source inventory froze at
10:23 UTC; a closing GitHub check finished at 12:29 UTC.

Each review selects bounded owners and records the files read, native commands,
faults, permitted changes, independent keepers and unavailable proof. This is
coverage of every enrolled project, not exhaustive coverage of every test.
The owner-only reports remain outside this repository.

- [Project-by-project summaries](INDEX.md)
- [Priorities, construction changes and independent checks](SYNTHESIS.md)
- [Proposed PRs and existing-PR reconciliation](QUEUE.md)
- [Source, execution and sampling method](METHOD.md)
- [Closing head and PR changes](CLOSING.md)
- [Earlier findings and unverified current status](PRIOR.md)
- [Historical campaign and larger-suite replay crosswalk](REPLAY-HISTORY.md)

The selected public owners yielded 41 witnessed product findings, including one
only on an open PR head, and 47 witnessed test gaps. Forty-one test-gap cases
have a recorded missed fault. Fifteen checks rejected a permitted change;
52 retain decisions have an observed positive control. These views overlap and
are not a count of newly discovered production bugs. Eighteen adverse decisions
are known replays, 34 concern related mechanisms and 36 are unmatched in the
reviewed history. Unmatched does not establish novelty.

The queue contains **58 proposed new PRs**, two pending extensions and five
deferred actions. The two additional E24/E47 extensions are already implemented
and verified in open PR #41. Each proposal names its owner, acceptance and
independent proof to retain; existing PR overlap is checked at frozen source
paths rather than inferred from a title.

The 470 original packet files were copied unchanged after source/blob/line,
evidence, link, scope and privacy validation. Their sorted compact JSON
path-to-SHA-256 ledger hashes to
`52f7bd9d49643219329c2b69f24556578a0a092568695b8e87f4bad4c2130f90`.
[Original packet seal](PACKET-SEAL.json) · [Public validation](PUBLIC-VALIDATION.json)
Those hashes identify historical evidence. They do not freeze future live
implementations. This README and the two export records supplement the original
sealed packet.

The audit used frozen skill **0.3.5**. Its findings informed the subsequent
[0.3.6 grader and routing repairs](../tool-repairs-2026-11-30/README.md).
The [separate frozen comparison](../unseen-comparison-2026-11-30/RESULTS.md)
compared 0.3.5, OpenClaw and no guidance; every arm repaired 6/6 target gaps.
Neither this purposive portfolio audit nor that small comparison establishes
model uplift for 0.3.6.
