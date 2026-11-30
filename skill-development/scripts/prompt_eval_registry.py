"""Read the prompt registry's submission and fixture declarations."""
from __future__ import annotations

import json
import re
from pathlib import Path, PureWindowsPath

from prompt_eval_outcomes import unavailable_codes

IGNORED_DIRECTORIES = {".git", ".hypothesis", ".mypy_cache", ".pytest_cache", ".ruff_cache",
                       ".venv", "__pycache__", "node_modules"}


def submission_files(ev: dict) -> dict[str, list[str]]:
    """Validate root-relative file globs before any candidate directory is opened."""
    spec = ev.get("submission_files")
    label = f"{ev.get('id')}: submission_files"
    if not isinstance(spec, dict) or spec.keys() != {"required", "optional"}:
        raise ValueError(f"{label} requires required and optional pattern lists")
    seen = set()
    for kind, patterns in spec.items():
        if not isinstance(patterns, list):
            raise TypeError(f"{label}.{kind} must be a list of file patterns")
        for pattern in patterns:
            if not isinstance(pattern, str):
                raise TypeError(f"{label}.{kind} patterns must be strings")
            parts = pattern.split("/")
            if (any(part in {"", ".", ".."} for part in parts) or "\\" in pattern
                    or PureWindowsPath(pattern).drive or not pattern.isprintable()
                    or parts[-1] == "**" or any("**" in part and part != "**" for part in parts)
                    or any(part in IGNORED_DIRECTORIES for part in parts[:-1])):
                raise ValueError(f"{label}: invalid relative file pattern {pattern!r}")
            if pattern in seen:
                raise ValueError(f"{label}: duplicate pattern {pattern!r}")
            seen.add(pattern)
    if not seen:
        raise ValueError(f"{label} needs at least one file pattern")
    return spec


def fixture_name(ev: dict) -> str | None:
    if "oracle_fixture" not in ev:
        raise ValueError(f"{ev.get('id')}: missing oracle_fixture declaration")
    name = ev["oracle_fixture"]
    if name is not None and (not isinstance(name, str) or not re.fullmatch(r"[\w-][\w.-]*", name)):
        raise ValueError(f"{ev.get('id')}: oracle_fixture must be a directory name or null for judge-only")
    return name


def oracle_command(fixture: Path, eval_id: str) -> tuple[Path, frozenset[int]]:
    manifest = json.loads((fixture / "manifest.json").read_text())
    if not isinstance(manifest, dict) or manifest.get("eval_id") != eval_id:
        raise ValueError(f"{fixture.name}/manifest.json must name eval {eval_id}")
    source = manifest.get("oracle")
    if not isinstance(source, str) or not source:
        raise ValueError(f"{fixture.name}/manifest.json must name an oracle script")
    oracle = (fixture / source).resolve()
    if not oracle.is_relative_to(fixture.resolve()) or not oracle.is_file():
        raise ValueError(f"missing oracle script inside {fixture.name}: {source}")
    return oracle, unavailable_codes(manifest.get("unavailable_exit_codes", []))


def calibration_samples(fixture: Path, manifest: dict) -> tuple[list[Path], list[Path]]:
    """Admit both sides of the calibration before claiming a fixture was checked."""
    seen = set()

    def samples(kind: str) -> list[Path]:
        single, plural = f"{kind}_sample", f"{kind}_samples"
        if (single in manifest) == (plural in manifest):
            raise ValueError(f"declare exactly one of {single} and {plural}")
        values = manifest[plural] if plural in manifest else [manifest[single]]
        if not isinstance(values, list) or not values:
            raise ValueError(f"{kind} controls require a nonempty sample list")
        paths = []
        for value in values:
            if not isinstance(value, str) or not value or Path(value).is_absolute():
                raise ValueError(f"{kind} sample must name a relative sample directory")
            path = (fixture / value).resolve()
            if path == fixture.resolve() or not path.is_relative_to(fixture.resolve()) or not path.is_dir():
                raise ValueError(f"missing or invalid {kind} sample directory: {value}")
            if path in seen:
                raise ValueError(f"duplicate sample directory: {value}")
            seen.add(path)
            paths.append(path)
        return paths

    return samples("good"), samples("bad")
