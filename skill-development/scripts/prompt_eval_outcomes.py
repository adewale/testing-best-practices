"""Process evidence and the prompt runner's persisted evaluation outcomes."""
from __future__ import annotations

import json
import math
import re
import subprocess
from collections.abc import Collection
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from pathlib import Path


@dataclass(frozen=True)
class CommandReceipt:
    command: str | tuple[str, ...]
    cwd: str
    exit_code: int
    stdout: str | None
    stderr: str | None

    def __post_init__(self) -> None:
        if not isinstance(self.command, str):
            argv = tuple(self.command)
            if not argv or not all(isinstance(arg, str) for arg in argv):
                raise ValueError("command arguments must be strings")
            object.__setattr__(self, "command", argv)
        if type(self.exit_code) is not int:
            raise ValueError("command exit code must be an integer")
        if not isinstance(self.cwd, str) or not all(value is None or isinstance(value, str) for value in (self.stdout, self.stderr)):
            raise ValueError("command directory and captured output must be text")

    @classmethod
    def run(cls, command: str | tuple[str, ...], cwd: Path, *,
            stdin: str | None = None, capture: bool = True) -> CommandReceipt:
        cwd = cwd.resolve()
        proc = subprocess.run(command, shell=isinstance(command, str), cwd=cwd, input=stdin,
                              capture_output=capture, text=True)
        return cls(command, str(cwd), proc.returncode, proc.stdout, proc.stderr)

    def record(self) -> dict:
        return {"command": self.command, "cwd": self.cwd, "exit_code": self.exit_code}


@dataclass(frozen=True)
class Unavailable:
    reason: str
    receipt: CommandReceipt | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.reason, str) or not self.reason:
            raise ValueError("unavailable evidence requires a reason")
        if self.receipt is not None and not isinstance(self.receipt, CommandReceipt):
            raise TypeError("expected a command receipt")


def unavailable_codes(codes: Collection[int]) -> frozenset[int]:
    if not isinstance(codes, (list, tuple, set, frozenset)) or any(type(code) is not int or code == 0 for code in codes):
        raise ValueError("unavailable exit codes must be nonzero integers")
    return frozenset(codes)


def oracle_status(exit_code: int, unavailable: frozenset[int]) -> str:
    if exit_code < 0 or exit_code in unavailable:
        return "unavailable"
    return "passed" if exit_code == 0 else "failed"


@dataclass(frozen=True)
class RequiredOracle:
    fixture: str
    execution: CommandReceipt | Unavailable
    unavailable: frozenset[int] = frozenset()

    def __post_init__(self) -> None:
        if not isinstance(self.execution, (CommandReceipt, Unavailable)):
            raise TypeError("expected an oracle command receipt or unavailability reason")
        object.__setattr__(self, "unavailable", unavailable_codes(self.unavailable))

    @property
    def receipt(self) -> CommandReceipt | None:
        return self.execution if isinstance(self.execution, CommandReceipt) else self.execution.receipt

    @property
    def status(self) -> str:
        if isinstance(self.execution, Unavailable):
            return "unavailable"
        return oracle_status(self.execution.exit_code, self.unavailable)

    def record(self) -> dict:
        receipt = self.receipt
        status = self.status
        detail = ((receipt.stdout or "") + (receipt.stderr or "")).strip() if receipt else ""
        result = {
            "oracle_status": status,
            "oracle_pass": None if status == "unavailable" else status == "passed",
            "oracle_exit_code": receipt.exit_code if receipt else None,
            "oracle_detail": detail,
        }
        if isinstance(self.execution, Unavailable):
            result["oracle_error"] = self.execution.reason
        elif status == "unavailable":
            result["oracle_error"] = f"oracle runtime unavailable (exit {self.execution.exit_code})"
        return result


def parse_judge(stdout: str) -> dict:
    """Decode the complete object in a code fence or following ordinary log text."""
    def distinct_fields(pairs: list[tuple[str, object]]) -> dict:
        fields = dict(pairs)
        if len(fields) != len(pairs):
            raise ValueError("judge JSON has duplicate fields")
        return fields

    def finite_number(token: str) -> float:
        number = float(token)
        if not math.isfinite(number):
            raise ValueError(f"judge JSON contains the non-finite number {token}")
        try:
            original = Decimal(token)
        except InvalidOperation as exc:
            raise ValueError(f"judge JSON number is unsupported: {token}") from exc
        if original != Decimal(str(number)):
            raise ValueError(f"judge JSON score cannot preserve numeric precision: {token}")
        return number

    fence = re.search(r"(?m)^\s*```(?:json)?\s*(?=[{\[])", stdout)
    source = stdout[fence.end():] if fence else stdout
    decoder = json.JSONDecoder(object_pairs_hook=distinct_fields, parse_float=finite_number, parse_constant=finite_number)
    for opening in re.finditer(r"[{\[]", source):
        try:
            obj, end = decoder.raw_decode(source, opening.start())
        except json.JSONDecodeError:
            # Common log prefixes, e.g. "[INFO]", can precede a JSON response.
            if re.match(r"\[[A-Za-z][\w .:-]*\]", source[opening.start():]):
                continue
            break
        if isinstance(obj, dict):
            trailing = source[end:].strip()
            if trailing != ("```" if fence else ""):
                raise ValueError("judge response must contain one complete JSON grade and a closed fence when used")
            return obj
        break  # A response inside a malformed or non-object wrapper is not a grade.
    raise ValueError("could not parse judge JSON (see judge-output.txt)")


@dataclass(frozen=True)
class Rubric:
    focus: tuple[str, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "focus", tuple(self.focus))
        if not all(isinstance(dim, str) for dim in self.focus) or len(set(self.focus)) != len(self.focus):
            raise ValueError("rubric focus requires distinct dimension names")


@dataclass(frozen=True)
class PendingJudge(Rubric):
    failure: Unavailable | None = None  # None when no judge was requested.

    def __post_init__(self) -> None:
        super().__post_init__()
        if self.failure is not None and not isinstance(self.failure, Unavailable):
            raise TypeError("expected a judge failure reason")


@dataclass(frozen=True)
class CompletedJudge(Rubric):
    """Only a successful command with a valid rubric response can produce this value."""

    receipt: CommandReceipt
    dimensions: tuple[tuple[str, int | float], ...] = field(init=False)
    critical_failure: bool = field(init=False)
    rationale: str | None = field(init=False)

    def __post_init__(self) -> None:
        super().__post_init__()
        if not isinstance(self.receipt, CommandReceipt):
            raise TypeError("expected the judge's command receipt")
        if self.receipt.exit_code != 0:
            raise ValueError(f"judge-cmd exited {self.receipt.exit_code} (see judge-stderr.txt and judge-output.txt)")
        parsed = parse_judge(self.receipt.stdout or "")
        dims = parsed.get("dimensions")
        if not self.focus or not isinstance(dims, dict) or dims.keys() != set(self.focus):
            raise ValueError("judge response must score exactly the requested dimensions")
        if any(type(value) not in (int, float) or not 0 <= value <= 4 for value in dims.values()):
            raise ValueError("judge dimension scores must be numbers from 0 to 4")
        if type(parsed.get("critical_failure")) is not bool:
            raise ValueError("judge response must include a boolean critical_failure")
        rationale = parsed.get("rationale")
        if rationale is not None and not isinstance(rationale, str):
            raise ValueError("judge rationale must be text")
        object.__setattr__(self, "dimensions", tuple((dim, dims[dim]) for dim in self.focus))
        object.__setattr__(self, "critical_failure", parsed["critical_failure"])
        object.__setattr__(self, "rationale", rationale)

    @property
    def score(self) -> float:
        return 0.0 if self.critical_failure else float(min(value for _, value in self.dimensions))


@dataclass(frozen=True)
class AwaitingCandidate:
    eval_id: str
    candidate_dir: Path
    exit_code = 0

    def record(self) -> dict:
        return {"id": self.eval_id, "candidate_dir": str(self.candidate_dir),
                "status": "awaiting-candidate", "exit_code": self.exit_code, "command_receipts": {}}


@dataclass(frozen=True)
class GenerationFailed:
    eval_id: str
    candidate_dir: Path
    receipt: CommandReceipt
    exit_code = 1

    def __post_init__(self) -> None:
        if not isinstance(self.receipt, CommandReceipt):
            raise TypeError("expected the generator's command receipt")
        if self.receipt.exit_code == 0:
            raise ValueError("a successful generator cannot be a generation failure")

    def record(self) -> dict:
        return {
            "id": self.eval_id, "candidate_dir": str(self.candidate_dir), "status": "generation-failed",
            "exit_code": self.exit_code, "generation_exit_code": self.receipt.exit_code,
            "command_receipts": {"generation": self.receipt.record()},
        }


@dataclass(frozen=True)
class Assessment:
    eval_id: str
    candidate_dir: Path
    critical: bool
    judge: CompletedJudge | PendingJudge
    oracle: RequiredOracle | None  # None only for judge-only evals.
    generation: CommandReceipt | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.judge, (CompletedJudge, PendingJudge)):
            raise TypeError("expected a completed or pending judge")
        if self.oracle is not None and not isinstance(self.oracle, RequiredOracle):
            raise TypeError("expected a required oracle assessment")
        if self.generation is not None:
            if not isinstance(self.generation, CommandReceipt):
                raise TypeError("expected the generator's command receipt")
            if self.generation.exit_code != 0:
                raise ValueError("a failed generator cannot produce an assessment")

    @property
    def grade(self) -> CompletedJudge | None:
        if isinstance(self.judge, CompletedJudge) and (self.oracle is None or self.oracle.status in ("passed", "failed")):
            return self.judge
        return None

    @property
    def exit_code(self) -> int:
        if self.oracle and self.oracle.status != "passed":
            return 1
        if (grade := self.grade) is not None:
            return int(grade.score < 3)
        # An explicitly oracle-only check succeeds when its oracle passed.
        return 0 if self.oracle and isinstance(self.judge, PendingJudge) and self.judge.failure is None else 1

    def record(self) -> dict:
        grade = self.grade
        receipts = {}
        if self.generation:
            receipts["generation"] = self.generation.record()
        result = {
            "id": self.eval_id, "candidate_dir": str(self.candidate_dir), "critical": self.critical,
            "status": "graded" if grade else "provisional", "provisional": grade is None,
            "fixture": self.oracle.fixture if self.oracle else None, "oracle_pass": None,
            "exit_code": self.exit_code, "rubric_focus": list(self.judge.focus),
            "rubric_scores": dict(grade.dimensions) if grade else dict.fromkeys(self.judge.focus),
            "score": grade.score if grade else None, "command_receipts": receipts,
        }
        if self.oracle:
            result.update(self.oracle.record())
            if self.oracle.receipt:
                receipts["oracle"] = self.oracle.receipt.record()
        judge_receipt = None
        if isinstance(self.judge, CompletedJudge):
            judge_receipt = self.judge.receipt
        elif self.judge.failure:
            result["judge_error"] = self.judge.failure.reason
            judge_receipt = self.judge.failure.receipt
        if judge_receipt:
            result["judge_exit_code"] = judge_receipt.exit_code
            receipts["judge"] = judge_receipt.record()
        if grade:
            result.update(judge_rationale=grade.rationale, judge_critical_failure=grade.critical_failure)
        return result
