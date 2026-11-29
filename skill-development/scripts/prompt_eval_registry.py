"""Read the prompt registry's explicit judge-only or required-fixture declaration."""
from __future__ import annotations

import json
import re
from pathlib import Path

from prompt_eval_outcomes import unavailable_codes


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
