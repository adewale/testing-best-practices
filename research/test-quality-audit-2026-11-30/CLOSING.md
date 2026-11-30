# Changes after enrollment

A closing GitHub read at 2026-11-30 12:29:31 UTC checked the default branches and open pull requests for 61 enrolled repositories. The project reports and native controls continue to refer to the November 30 enrollment commits. A new PR head or default-branch head is a new verification target.

| Project | Default branch | Pull requests |
|---|---|---|
| [agentic-mermaid](projects/agentic-mermaid.md) | Same revision | Head changed [#635](https://github.com/adewale/agentic-mermaid/pull/635) |
| [pda](projects/pda.md) | [`87f986a7`](https://github.com/adewale/pda/tree/87f986a7501cc6f6fba1974a25d0ed9dcb4324fb) → [`24f35623`](https://github.com/adewale/pda/tree/24f356237b0a21fca5b2fa3dd7f5f2ee427020c6) | No longer open [#85](https://github.com/adewale/pda/pull/85) |
| [testing-best-practices](projects/testing-best-practices.md) | Same revision | Head changed [#41](https://github.com/adewale/testing-best-practices/pull/41) |

PDA PR #85 merged at 11:00:53 UTC. The dry-run CLI, upgrade planner and planner test at the closing default head match the three enrollment blobs. On the newer Mermaid PR #635 head, the Sankey parser, source-record helper and parser test still match frozen main. The #41 repair at its closing head passed the full local gate and all five hosted check records. [PDA owner check](evidence/pda/closing-owner-check.json) · [Mermaid owner check](evidence/agentic-mermaid/closing-owner-check.json) · [Tool repair receipts](https://github.com/adewale/testing-best-practices/blob/5e04320f5a371eea8412be541f7dfb559057dbf1/research/tool-repairs-2026-11-30/README.md)

[Machine-readable comparison](closing-snapshot.json) · [Frozen PR backlog](QUEUE.md)
