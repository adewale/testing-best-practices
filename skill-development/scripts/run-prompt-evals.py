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
  then run with ``--candidate-dir DIR``. Each eval declares root-relative
  submission file globs. Every required glob must match, and all matches to
  required and optional globs go into the run's ``submission/`` directory.
  The fixture and the judge receive that same UTF-8 text submission.
  An unreadable, linked, binary, or oversized declared file leaves the
  assessment provisional.
- ``--agent-cmd "CMD"``    Generate by shelling out. The prompt is passed on
  stdin and ``{dir}`` / ``{prompt_file}`` are substituted; cwd = candidate dir.
  Example: ``--agent-cmd 'claude -p --permission-mode acceptEdits'``
- (neither)                Stage the run dir + prompt and print the manual /
  sub-agent instructions, then stop before scoring.

Judge backend
-------------
- ``--judge-cmd "CMD"``    Score the candidate against the rubric. The judge
  receives the prompt on stdin and writes one UTF-8 JSON object to the path
  in the PROMPT_EVAL_GRADE_FILE environment variable (the run's judge-grade.json):
  ``{"dimensions": {"C": 0-4, ...}, "critical_failure": bool, "rationale": ...}``
  scoring exactly the eval's rubric_focus dims. stdout and stderr are diagnostic
  logs. Only a successful process with a valid grade can produce a rubric score.
- ``--judge-stdout-cmd "CMD"`` adapts a backend that emits exactly one JSON
  object on stdout, e.g. ``--judge-stdout-cmd 'claude -p'``. This mode grades
  the complete judge-output.txt and accepts ordinary diagnostics on stderr.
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
import fnmatch
import glob
import json
import os
import re
import stat
import sys
import tempfile
from collections.abc import Iterator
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
from prompt_eval_registry import (
    IGNORED_DIRECTORIES,
    fixture_name,
    oracle_command,
    submission_files,
)

ROOT = Path(__file__).resolve().parents[1]
EVALS = ROOT / "evals" / "evals.json"
FIXTURES = ROOT / "evals" / "fixtures"
RUBRIC = ROOT / "evals" / "rubric.md"
RUNS = ROOT / "eval-runs"  # gitignored

DEFAULT_CANDIDATE_BYTES = 1024 * 1024


def load_evals() -> list[tuple[dict, Path | None]]:
    rows = []
    for ev in json.loads(EVALS.read_text())["evals"]:
        submission_files(ev)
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
    return CommandReceipt.run(cmd, candidate_dir, stdin=prompt, stdout=None, stderr=None)


def matching_paths(directory: Path, parts: list[str]) -> Iterator[Path]:
    """Expand one anchored glob without following directory links or hiding read errors."""
    if directory.resolve(strict=True) != directory:
        raise ValueError(f"symbolic link in submission path: {directory}")
    name, *rest = parts
    if name == "**":
        yield from matching_paths(directory, rest)  # ** also matches zero directories.
        for child in directory.iterdir():
            if child.name not in IGNORED_DIRECTORIES and stat.S_ISDIR(child.lstat().st_mode):
                yield from matching_paths(child, parts)
        return
    wildcard = glob.has_magic(name)
    paths = (p for p in directory.iterdir() if fnmatch.fnmatchcase(p.name, name)) if wildcard else (directory / name,)
    for path in paths:
        try:
            mode = path.lstat().st_mode
        except FileNotFoundError:
            if wildcard:
                raise  # The entry vanished during collection.
            continue
        if stat.S_ISDIR(mode):
            if rest and path.name not in IGNORED_DIRECTORIES:
                yield from matching_paths(path, rest)
            elif not rest and not wildcard:
                raise ValueError(f"declared submission file is a directory: {path}")
        elif not rest:
            yield path
        elif stat.S_ISLNK(mode):
            raise ValueError(f"symbolic link in submission path: {path}")


def read_text_file(path: Path, remaining: int | None = None) -> str:
    before = path.lstat()
    if stat.S_ISLNK(before.st_mode) or path.resolve() != path:
        raise ValueError(f"symbolic link in file path: {path}")
    if not stat.S_ISREG(before.st_mode):
        raise ValueError(f"expected a regular file: {path}")
    if remaining is not None and before.st_size > remaining:
        raise ValueError(f"submission exceeds --max-candidate-bytes at {path}")
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    with os.fdopen(os.open(path, flags), "rb") as stream:
        if not os.path.samestat(before, os.fstat(stream.fileno())) or path.resolve() != path:
            raise ValueError(f"file changed during collection: {path}")
        raw = stream.read() if remaining is None else stream.read(remaining + 1)
    if remaining is not None and len(raw) > remaining:
        raise ValueError(f"submission exceeds --max-candidate-bytes at {path}")
    try:
        content = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(f"file is not UTF-8 text: {path}") from exc
    if "\x00" in content:
        raise ValueError(f"file contains binary data: {path}")
    return content


def stage_submission(candidate_dir: Path, destination: Path, ev: dict,
                     max_bytes: int = DEFAULT_CANDIDATE_BYTES) -> str:
    """Save the admitted files once and frame that exact content for the rubric judge."""
    root = candidate_dir.resolve(strict=True)
    files = {}
    remaining = max_bytes
    for kind, patterns in submission_files(ev).items():
        for pattern in patterns:
            matched = False
            for path in matching_paths(root, pattern.split("/")):
                matched = True
                rel = path.relative_to(root).as_posix()
                if rel in files:
                    continue
                if not rel.isprintable() or "\\" in rel:
                    raise ValueError(f"unsupported submission filename: {rel!r}")
                header = f"# ---- {rel} ----\n"
                remaining -= len(header.encode()) + (2 if files else 0)
                content = read_text_file(path, remaining)
                remaining -= len(content.encode())
                files[rel] = content
            if kind == "required" and not matched:
                raise ValueError(f"missing required submission file matching {pattern!r}")
    if not any(content.strip() for content in files.values()):
        raise ValueError("candidate has no nonblank declared files")
    destination.mkdir()
    parts = []
    for rel, content in sorted(files.items()):
        path = destination / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content.encode("utf-8"))
        parts.append(f"# ---- {rel} ----\n{content}")
    return "\n\n".join(parts)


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
                 judge_cmd: str | None, grade_from_stdout: bool) -> CompletedJudge | PendingJudge:
    focus = tuple(ev.get("rubric_focus", []))
    if not judge_cmd:
        return PendingJudge(focus)
    if isinstance(candidate_text, Unavailable):
        return PendingJudge(focus, candidate_text)
    judge_prompt = build_judge_prompt(ev, prompt, candidate_text)
    grade_path = run_dir / "judge-grade.json"
    output_path = run_dir / "judge-output.txt"
    env = os.environ.copy()
    if grade_from_stdout:
        env.pop("PROMPT_EVAL_GRADE_FILE", None)
    else:
        env["PROMPT_EVAL_GRADE_FILE"] = str(grade_path.absolute())
    try:
        if os.path.lexists(grade_path):
            raise ValueError("judge-grade.json already exists before judge execution")
        with (run_dir / "judge-prompt.txt").open("x", encoding="utf-8") as prompt_file:
            prompt_file.write(judge_prompt)
        with output_path.open("xb") as stdout, (run_dir / "judge-stderr.txt").open("xb") as stderr:
            receipt = CommandReceipt.run(judge_cmd, Path.cwd(), stdin=judge_prompt, env=env, stdout=stdout, stderr=stderr)
    except (OSError, ValueError) as exc:
        return PendingJudge(focus, Unavailable(f"could not start judge: {exc}"))
    try:
        grade_json = ""
        if receipt.exit_code == 0:
            grade_json = read_text_file(output_path if grade_from_stdout else grade_path)
            if grade_from_stdout:
                with grade_path.open("x", encoding="utf-8", newline="") as grade_file:
                    grade_file.write(grade_json)
        return CompletedJudge(focus, receipt, grade_json)
    except OSError as exc:
        return PendingJudge(focus, Unavailable(f"could not read judge grade artifact: {exc}", receipt))
    except (TypeError, ValueError, RecursionError) as exc:
        return PendingJudge(focus, Unavailable(str(exc), receipt))


def score_one(ev: dict, fixture: Path | None, run_dir: Path, agent_cmd: str | None,
              candidate_dir: Path | None, judge_cmd: str | None,
              max_candidate_bytes: int = DEFAULT_CANDIDATE_BYTES, *, grade_from_stdout: bool = False
              ) -> AwaitingCandidate | GenerationFailed | Assessment:
    prompt = ev["prompt"]
    if fixture and (fixture / "prompt.md").exists():
        prompt = (fixture / "prompt.md").read_text()

    generation = None
    if candidate_dir is None:
        candidate_dir = run_dir / "candidate"
        candidate_dir.mkdir(parents=True, exist_ok=True)
        spec = submission_files(ev)
        generation_prompt = (
            f"{prompt.rstrip()}\n\nWrite the answer as UTF-8 files using these root-relative globs. "
            "Each required pattern needs a file. Optional patterns are included when present.\n"
            f"{json.dumps(spec, indent=2)}\n"
        )
        prompt_file = run_dir / "prompt.md"
        prompt_file.write_text(generation_prompt)
        if agent_cmd:
            generation = generate(agent_cmd, generation_prompt, prompt_file, candidate_dir)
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

    candidate_text: str | Unavailable
    submission = run_dir / "submission"
    oracle = None
    try:
        candidate_text = stage_submission(candidate_dir, submission, ev, max_candidate_bytes)
    except (OSError, ValueError, RuntimeError) as exc:
        candidate_text = Unavailable(f"incomplete candidate input: {exc}")
    if fixture:
        oracle = (RequiredOracle(fixture.name, candidate_text) if isinstance(candidate_text, Unavailable)
                  else run_oracle(fixture, submission, ev["id"]))
    judge = assess_judge(ev, prompt, candidate_text, run_dir, judge_cmd, grade_from_stdout)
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
    backend = ap.add_mutually_exclusive_group()
    backend.add_argument("--judge-cmd", help="shell command that writes one rubric grade to $PROMPT_EVAL_GRADE_FILE")
    backend.add_argument("--judge-stdout-cmd", help="adapt a command whose entire stdout is one JSON rubric grade")
    ap.add_argument("--max-candidate-bytes", type=int, default=DEFAULT_CANDIDATE_BYTES,
                    help="maximum combined UTF-8 file content and path headers in the admitted submission (default 1 MiB)")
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
    judge_cmd = args.judge_cmd or args.judge_stdout_cmd
    if fixture is None and not (judge_cmd or args.candidate_dir):
        print(f"{match['id']} has no fixture oracle; it is judge-only. "
              f"Provide --judge-cmd (and produce a candidate) to score it.", file=sys.stderr)

    stamp = _dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    RUNS.mkdir(parents=True, exist_ok=True)
    run_dir = Path(tempfile.mkdtemp(prefix=f"{stamp}-", dir=RUNS)) / match["id"]
    run_dir.mkdir()
    candidate_dir = Path(args.candidate_dir).absolute() if args.candidate_dir else None

    outcome = score_one(match, fixture, run_dir, args.agent_cmd, candidate_dir, judge_cmd, args.max_candidate_bytes,
                        grade_from_stdout=args.judge_stdout_cmd is not None)
    res = outcome.record()
    print_result(res)
    (run_dir / "result.json").write_text(json.dumps(res, indent=2))
    print(f"\nresult: {run_dir / 'result.json'}")
    return outcome.exit_code


if __name__ == "__main__":
    raise SystemExit(main())
