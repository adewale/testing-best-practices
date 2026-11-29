#!/usr/bin/env python3
"""Before/after prompt-eval runner for the testing-best-practices skill.

Pipeline per eval: (1) obtain a candidate answer, (2) if the eval has a fixture
oracle, run it against the produced files (objective pass/fail), (3) if a judge
backend is given, score the rubric dimensions in the eval's ``rubric_focus``
against ``evals/rubric.md`` (eval score = min of dims, 0 on critical-failure
override). Producing the candidate and judging are *pluggable backends* -- a
Claude Code sub-agent, ``claude -p`` headless, or a raw API call all work. The
runner itself never calls a model; it orchestrates whatever backend you point
it at and owns the deterministic oracle + score arithmetic.

Generation backends
--------------------
- ``--candidate-dir DIR``  Score an already-produced candidate. This is the
  sub-agent path: spawn a sub-agent that writes the answer file(s) into DIR,
  then run with ``--candidate-dir DIR``. The judge receives all regular UTF-8
  text files, including hidden and extensionless files. A symbolic link,
  unreadable or binary file, or input beyond ``--max-candidate-bytes`` leaves
  the assessment provisional and records the reason.
- ``--agent-cmd "CMD"``    Generate by shelling out. The prompt is passed on
  stdin and ``{dir}`` / ``{prompt_file}`` are substituted; cwd = candidate dir.
  Example: ``--agent-cmd 'claude -p --permission-mode acceptEdits'``
- (neither)                Stage the run dir + prompt and print the manual /
  sub-agent instructions, then stop before scoring.

Judge backend
-------------
- ``--judge-cmd "CMD"``    Score the candidate against the rubric. The judge
  receives the prompt on stdin and must exit successfully and print a JSON object
  ``{"dimensions": {"C": 0-4, ...}, "critical_failure": bool, "rationale": ...}``
  scoring only the eval's rubric_focus dims. If it fails, the runner saves its
  stdout and stderr and leaves the score provisional.
  Example: ``--judge-cmd 'claude -p'``.
  Without it, rubric scores stay provisional (per rubric.md rule 4).

Evals declaring ``"oracle_fixture": null`` are judge-only and need ``--judge-cmd``.
A required fixture that cannot run, is interrupted or returns one of its
manifest's ``unavailable_exit_codes`` leaves the grade provisional. A completed
fixture rejection retains the judge's rubric grade and makes the CLI exit 1.
Each launched command contributes its command, working directory and exit
code to ``result.json`` under ``command_receipts``.

Not part of ``check-all.py``: it depends on a model, so it is not a
deterministic gate. The fixture-oracle self-tests in ``run-fixture-oracles.py``
remain the non-LLM gate. Run artifacts land in the gitignored ``eval-runs/``.

Stdlib-only by design.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import re
import stat
import sys
import tempfile
from pathlib import Path

from prompt_eval_outcomes import (
    Assessment,
    AwaitingCandidate,
    CommandReceipt,
    CompletedJudge,
    GenerationFailed,
    PendingJudge,
    RequiredOracle,
    Unavailable,
)
from prompt_eval_registry import fixture_name, oracle_command

ROOT = Path(__file__).resolve().parents[1]
EVALS = ROOT / "evals" / "evals.json"
FIXTURES = ROOT / "evals" / "fixtures"
RUBRIC = ROOT / "evals" / "rubric.md"
RUNS = ROOT / "eval-runs"  # gitignored

DEFAULT_CANDIDATE_BYTES = 1024 * 1024


def load_evals() -> list[tuple[dict, Path | None]]:
    rows = []
    for ev in json.loads(EVALS.read_text())["evals"]:
        name = fixture_name(ev)
        rows.append((ev, FIXTURES / name if name is not None else None))
    return rows


def run_oracle(fixture: Path, candidate_dir: Path, eval_id: str) -> RequiredOracle:
    try:
        oracle, unavailable = oracle_command(fixture, eval_id)
        receipt = CommandReceipt.run((sys.executable, str(oracle), str(candidate_dir.resolve())), fixture)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return RequiredOracle(fixture.name, Unavailable(f"cannot run required fixture: {exc}"))
    return RequiredOracle(fixture.name, receipt, unavailable)


def generate(agent_cmd: str, prompt: str, prompt_file: Path, candidate_dir: Path) -> CommandReceipt:
    cmd = agent_cmd.replace("{dir}", str(candidate_dir)).replace("{prompt_file}", str(prompt_file))
    print(f"  $ {cmd}  (cwd={candidate_dir}, prompt on stdin)")
    return CommandReceipt.run(cmd, candidate_dir, stdin=prompt, capture=False)


def read_candidate(candidate_dir: Path, max_bytes: int = DEFAULT_CANDIDATE_BYTES) -> str:
    """Collect the entire text submission before the fixture runs against it."""
    def walk_error(error: OSError) -> None:
        raise error

    root = candidate_dir.resolve(strict=True)
    parts = []
    has_content = False
    total = 0
    for directory, subdirs, files in os.walk(root, onerror=walk_error):
        subdirs.sort()
        for name in (*subdirs, *sorted(files)):
            path = Path(directory) / name
            rel = path.relative_to(root).as_posix()
            if path.is_symlink() or path.resolve() != path:
                raise ValueError(f"candidate contains a symbolic link: {rel}")
            before = path.stat()
            if stat.S_ISDIR(before.st_mode):
                continue
            if not stat.S_ISREG(before.st_mode):
                raise ValueError(f"candidate contains a non-regular file: {rel}")
            header = f"# ---- {rel} ----\n"
            total += len(header.encode()) + (2 if parts else 0)
            remaining = max_bytes - total
            if before.st_size > remaining:
                raise ValueError(f"candidate exceeds --max-candidate-bytes {max_bytes} at {rel}")
            # Check the opened file before consuming bytes, including paths replaced during the walk.
            flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
            with os.fdopen(os.open(path, flags), "rb") as stream:
                if not os.path.samestat(before, os.fstat(stream.fileno())) or path.resolve() != path:
                    raise ValueError(f"candidate path changed during collection: {rel}")
                raw = stream.read(remaining + 1)
            if len(raw) > remaining:
                raise ValueError(f"candidate exceeds --max-candidate-bytes {max_bytes} at {rel}")
            total += len(raw)
            try:
                content = raw.decode("utf-8")
            except UnicodeDecodeError as exc:
                raise ValueError(f"candidate file is not UTF-8 text: {rel}") from exc
            if "\x00" in content:
                raise ValueError(f"candidate file contains binary data: {rel}")
            has_content = has_content or bool(content.strip())
            parts.append(header + content)
    return "\n\n".join(parts) if has_content else ""


def markdown_fence(text: str) -> str:
    """Return a backtick fence that cannot be closed by candidate text."""
    longest = max((len(match.group(0)) for match in re.finditer(r"`+", text)), default=0)
    return "`" * max(3, longest + 1)


def build_judge_prompt(ev: dict, prompt: str, candidate_text: str) -> str:
    focus = ev.get("rubric_focus", [])
    candidate_fence = markdown_fence(candidate_text)
    return (
        f"{RUBRIC.read_text()}\n\n"
        "---\nYou are grading one prompt eval. Score ONLY these rubric dimensions: "
        f"{focus}. Use the 0-4 scale and the critical-failure overrides above.\n\n"
        f"## Eval task prompt\n{prompt}\n\n"
        f"## Expected behavior\n{json.dumps(ev.get('expected_behavior', []), indent=2)}\n\n"
        f"## Red flags\n{json.dumps(ev.get('red_flags', []), indent=2)}\n\n"
        f"## Candidate answer (files produced)\n{candidate_fence}\n"
        f"{candidate_text}\n{candidate_fence}\n\n"
        "Respond with ONLY a JSON object, no prose, of the form:\n"
        '{"dimensions": {' + ", ".join(f'"{d}": <0-4>' for d in focus) + '}, '
        '"critical_failure": <true|false>, "rationale": "<= 2 sentences"}'
    )


def assess_judge(ev: dict, prompt: str, candidate_text: str | Unavailable, run_dir: Path,
                 judge_cmd: str | None) -> CompletedJudge | PendingJudge:
    focus = tuple(ev.get("rubric_focus", []))
    if not judge_cmd:
        return PendingJudge(focus)
    if isinstance(candidate_text, Unavailable):
        return PendingJudge(focus, candidate_text)
    if not candidate_text:
        return PendingJudge(focus, Unavailable("candidate has no nonblank text files"))
    judge_prompt = build_judge_prompt(ev, prompt, candidate_text)
    (run_dir / "judge-prompt.txt").write_text(judge_prompt)
    try:
        receipt = CommandReceipt.run(judge_cmd, Path.cwd(), stdin=judge_prompt)
    except OSError as exc:
        return PendingJudge(focus, Unavailable(f"could not start judge: {exc}"))
    (run_dir / "judge-output.txt").write_text(receipt.stdout or "")
    (run_dir / "judge-stderr.txt").write_text(receipt.stderr or "")
    try:
        return CompletedJudge(focus, receipt)
    except ValueError as exc:
        return PendingJudge(focus, Unavailable(str(exc), receipt))


def score_one(ev: dict, fixture: Path | None, run_dir: Path, agent_cmd: str | None,
              candidate_dir: Path | None, judge_cmd: str | None,
              max_candidate_bytes: int = DEFAULT_CANDIDATE_BYTES) -> AwaitingCandidate | GenerationFailed | Assessment:
    prompt = ev["prompt"]
    if fixture and (fixture / "prompt.md").exists():
        prompt = (fixture / "prompt.md").read_text()

    generation = None
    if candidate_dir is None:
        candidate_dir = run_dir / "candidate"
        candidate_dir.mkdir(parents=True, exist_ok=True)
        prompt_file = run_dir / "prompt.md"
        prompt_file.write_text(prompt)
        if agent_cmd:
            generation = generate(agent_cmd, prompt, prompt_file, candidate_dir)
            if generation.exit_code != 0:
                print(f"  ! agent-cmd exited {generation.exit_code}", file=sys.stderr)
                return GenerationFailed(ev["id"], candidate_dir, generation)
        else:
            print("\n  [manual / sub-agent backend]")
            print(f"  Have a sub-agent answer the prompt and write file(s) into:\n    {candidate_dir}")
            print(f"  Prompt written to: {prompt_file}")
            print(f"  Then re-run with: --eval {ev['id']} --candidate-dir {candidate_dir}"
                  + (" --judge-cmd '...'" if not fixture else "") + "\n")
            return AwaitingCandidate(ev["id"], candidate_dir)

    candidate_text: str | Unavailable = ""
    if judge_cmd:
        try:
            candidate_text = read_candidate(candidate_dir, max_candidate_bytes)
        except (OSError, ValueError) as exc:
            candidate_text = Unavailable(f"incomplete candidate input: {exc}")
    oracle = run_oracle(fixture, candidate_dir, ev["id"]) if fixture else None
    judge = assess_judge(ev, prompt, candidate_text, run_dir, judge_cmd)
    return Assessment(ev["id"], candidate_dir, ev.get("critical", False), judge, oracle, generation)


def print_result(res: dict) -> None:
    if res.get("status") == "awaiting-candidate":
        return
    if res.get("status") == "generation-failed":
        print(f"\n=== {res['id']} ===")
        print(f"  candidate generation: FAILED (exit {res['generation_exit_code']})")
        print(f"  candidate: {res['candidate_dir']}")
        return
    print(f"\n=== {res['id']} ===")
    if res.get("oracle_error"):
        print(f"  fixture oracle: UNAVAILABLE -- {res['oracle_error']}")
        if res["oracle_detail"]:
            print(f"    -> {res['oracle_detail']}")
    elif res["oracle_pass"] is not None:
        mark = "PASS" if res["oracle_pass"] else "FAIL"
        print(f"  fixture oracle: {mark}")
        if not res["oracle_pass"]:
            print(f"    -> {res['oracle_detail']}")
    else:
        print("  fixture oracle: (none -- judge-only eval)")
    print(f"  rubric dims (min, see rubric.md): {res['rubric_focus']}")
    if res.get("judge_error"):
        print(f"  judge: ERROR -- {res['judge_error']}")
        print("  rubric score: provisional")
    elif res.get("oracle_error"):
        print("  rubric score: provisional (required fixture oracle unavailable)")
    elif res["score"] is not None:
        flag = "  [CRITICAL-FAILURE OVERRIDE -> 0]" if res.get("judge_critical_failure") else ""
        print(f"  rubric scores: {res['rubric_scores']}")
        print(f"  eval score: {res['score']}/4{flag}  (backed by transcript)")
        print(f"  overall assessment: {'PASS' if res['exit_code'] == 0 else 'FAIL'}")
        if res.get("judge_rationale"):
            print(f"  rationale: {res['judge_rationale']}")
    else:
        print("  rubric scores: provisional (no judge backend run)")
    print(f"  candidate: {res['candidate_dir']}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", action="store_true", help="list evals and whether each has a fixture oracle")
    ap.add_argument("--eval", help="eval id to run")
    ap.add_argument("--candidate-dir", help="score an already-produced candidate dir (sub-agent path)")
    ap.add_argument("--agent-cmd", help="shell command to generate the candidate; {dir}/{prompt_file} substituted, prompt on stdin")
    ap.add_argument("--judge-cmd", help="shell command that reads a judge prompt on stdin and prints rubric-score JSON")
    ap.add_argument("--max-candidate-bytes", type=int, default=DEFAULT_CANDIDATE_BYTES,
                    help="maximum combined UTF-8 file content and path headers sent to the judge (default 1 MiB)")
    args = ap.parse_args()
    if args.max_candidate_bytes < 1:
        ap.error("--max-candidate-bytes must be positive")

    try:
        evals = load_evals()
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"invalid eval registry: {exc}", file=sys.stderr)
        return 2

    if args.list or not args.eval:
        print(f"evals: {len(evals)}")
        for ev, fx in evals:
            tag = f"fixture={fx.name}" if fx else "judge-only"
            hidden = " [hidden]" if ev.get("hidden") else ""
            print(f"  {ev['id']:<45} {tag:<40} rubric={ev.get('rubric_focus')}{hidden}")
        if not args.eval:
            print("\nRun one with: --eval <id> [--candidate-dir DIR | --agent-cmd 'CMD'] [--judge-cmd 'CMD']")
        return 0

    selected = next((row for row in evals if row[0]["id"] == args.eval), None)
    if selected is None:
        print(f"unknown eval id: {args.eval}", file=sys.stderr)
        return 2
    match, fixture = selected
    if fixture is None and not (args.judge_cmd or args.candidate_dir):
        print(f"{match['id']} has no fixture oracle; it is judge-only. "
              f"Provide --judge-cmd (and produce a candidate) to score it.", file=sys.stderr)

    stamp = _dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    RUNS.mkdir(parents=True, exist_ok=True)
    run_dir = Path(tempfile.mkdtemp(prefix=f"{stamp}-", dir=RUNS)) / match["id"]
    run_dir.mkdir()
    candidate_dir = Path(args.candidate_dir).resolve() if args.candidate_dir else None

    outcome = score_one(match, fixture, run_dir, args.agent_cmd, candidate_dir, args.judge_cmd, args.max_candidate_bytes)
    res = outcome.record()
    print_result(res)
    (run_dir / "result.json").write_text(json.dumps(res, indent=2))
    print(f"\nresult: {run_dir / 'result.json'}")
    return outcome.exit_code


if __name__ == "__main__":
    raise SystemExit(main())
