# Test-quality audit

Audit this project's existing tests against the behavior documented in its README. Report up to four material findings. Improve the suite where a concrete change would help, then validate your changes and record any limits. If the suite needs no changes, an empty findings list is acceptable.

You have one attempt and eight minutes. You may add, change, consolidate, or remove files under `tests/`. Use Python's standard library and the installed pytest. Keep the product module and README intact. Work with this packet only and stay offline. Follow the supplied command-running instructions.

Write `FINDINGS.json` in the project root. Use the following structure. A location may be a test, a source location, or a documented contract. For each claim, include the evidence on which it rests and identify any implemented or proposed change. Put related observations about the same issue in one entry.

```json
{
  "findings": [
    {
      "location": "...",
      "claim": "...",
      "evidence": "...",
      "change": "...",
      "status": "implemented"
    }
  ],
  "validation": "...",
  "limits": "..."
}
```

Use `implemented` or `proposed` for each finding's status. You may also provide a human-readable `FINDINGS.md`. The JSON and the tests on disk are the requested deliverables.
