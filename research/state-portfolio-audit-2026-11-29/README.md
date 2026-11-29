# Public portfolio state audit

[Open the portfolio report](reports/public/PORTFOLIO.md) · [Machine-readable results](reports/public/portfolio.json) · [File hashes](EVIDENCE.json)

The report links each repository to its pinned revision, source citations, the actual local checks, and documented limitations. Extract the archive into a directory before opening the relative links. Run reproduction commands in a fresh, disposable extraction because some replayers save new observations beside themselves. Keep the supplied archive as the frozen receipt and use EVIDENCE.json to check its original entries.

The packet contains audit scripts, models, manifests, and observations. The source projects and runtime dependencies can be restored separately. From the extracted root, run `python evidence/public/fetch-snapshot.py NAME` for the complete pinned public source of a chosen project. The new checkout appears under `sources/NAME`. Each repository report names the runtime, fixtures and check boundaries. For command examples that record a temporary dependency path from the audit machine, substitute a local installation of the stated version. The audit-skill replay additionally takes a Git clone of adewale/skill-eval-harness containing commit abd8d7d57aae788658bc293abac1dab80dfb24ac (v0.6.0).

For Keyboardia, PDA and Tasche, `python evidence/public/materialize.py evidence/public/NAME --from-checkout sources/NAME` restores the smaller probe input set from Git-verified blobs. The two uncommitted testing-best-practices reviews have separate reconstruction instructions. [Restore the reviewed candidate and follow-up](evidence/public/testing-best-practices/candidate/versions/README.md)
