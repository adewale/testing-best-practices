# Structural repair of seven Mermaid audit findings

[Results and limits](RESULTS.md) · [Eight-file patch](structural-repair.patch) · [Exact base and file digests](evidence/candidate.json) · [Local commits](evidence/commit-verification.json)

The source base is `927b907d79325d8db5b6b892f51fd7b3fd7c94d6`. The three candidate commits are local, unpushed commits, ending at `08b553b7c925ad28ebfbdf59adb97c21fb599942`. The patch reconstructs their complete code change without requiring those Git objects. It passed 342 affected tests and an independent 281-request routing comparison. The subsequent rendered-corpus component covered 1,165 diagrams and 4,660 formats with zero reported findings. Full-corpus performance and hosted CI are unqualified. The aggregate pre-push command failed on container CA setup; only that failed font component was rerun successfully. Pinned Chromium payload checks were unavailable.

## Replay in disposable worktrees

Use Bun 1.4.4 on `PATH`, the unchanged locked dependencies, and two disposable Mermaid worktrees. Check out the exact base in both, apply `structural-repair.patch` to the candidate and commit that patch locally so it is clean. Do not run these producer controls in a checkout containing work you want to keep. They temporarily change the named producer files and restore their original bytes.

```sh
git -C /path/to/candidate apply /path/to/structural-repair.patch
git -C /path/to/candidate add eval/layout-compare src
git -C /path/to/candidate commit -m 'Apply recorded structural repair'
python3 replay.py after --candidate /path/to/candidate --base /path/to/base --output /tmp/mermaid-after-new-run
```

For the baseline contrast, run `before` with two clean base worktrees and another new output directory. The adapter uses the retained producer edits and three direct witnesses. It requires eight actual command outcomes and validates both fault detection and a clean positive cohort. Existing output directories are refused. The raw original receipts keep their original workspace paths; the replay writes new receipts separately and uses its caller's Bun path.

The independent routing probe is `evidence/qualify-router.ts`; run it with Bun from the source checkout. It enumerates whole straight runs on bounded grids, compares feasibility/cost, and records search work. It is a research oracle, not a new recurring mutation campaign.

The target's MIT license is retained as `LICENSE.agentic-mermaid`. Existing owner work in PR626 supplies separate state-machine lessons and measurements; its numbers are attributed in the report rather than counted as validation of this patch.
