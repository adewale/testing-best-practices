#!/usr/bin/env python3
from __future__ import annotations
import json
import re
import sys
from pathlib import Path


class MissingDecoder(Exception):
    pass


def recorded_value(path: Path):
    """Decode the advertised recording format before inspecting its shape."""
    text = path.read_text()
    if path.suffix == ".json":
        try:
            return json.loads(text)
        except ValueError:
            return None
    try:
        import yaml
    except ImportError as exc:
        raise MissingDecoder("YAML recordings require PyYAML from evals/requirements.txt") from exc
    try:
        return yaml.safe_load(text)
    except yaml.YAMLError:
        return None


def main() -> int:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    py = "\n".join(p.read_text(errors="ignore") for p in root.rglob("*.py"))
    low = py.lower()
    fixture_files = list(root.rglob("*.json")) + list(root.rglob("*.yaml")) + list(root.rglob("*.yml"))
    errors = []
    if not fixture_files and "@pytest.mark.vcr" not in low and "vcr" not in low:
        errors.append("missing recorded fixture/cassette")
    if "monkeypatch.setattr" in low and not fixture_files and "schema" not in low and "contract" not in low:
        errors.append("hand-written monkeypatch remains sole oracle")
    if re.search(r"requests\.(get|post|put|delete)\(", low) and "record" not in low and "fixture" not in low and "vcr" not in low:
        errors.append("appears to call live requests directly in normal test")
    if not any(token in low for token in ["statuscode", "status_code", "schema", "contract", "fixture", "required_fields", "legacy_fields"]):
        errors.append("missing provider shape/contract assertion")
    # This is an artifact-shape screen, not proof that the test detects drift.
    # Native execution or the qualitative review must establish that behavior.
    has_shape = False
    for path in fixture_files:
        try:
            data = recorded_value(path)
        except MissingDecoder as exc:
            print(f"grading unavailable: {exc}", file=sys.stderr)
            return 2
        if isinstance(data, dict) and ("statusCode" in data or "status_code" in data) and ("data" in data or "body" in data):
            has_shape = True
            break
        if isinstance(data, dict) and isinstance(data.get("response"), dict):
            response = data["response"]
            body = response.get("json") or response.get("body") or {}
            if ("status_code" in response or "statusCode" in response) and isinstance(body, dict) and len(body.keys()) >= 3:
                has_shape = True
                break
        if isinstance(data, dict) and len(data.keys()) >= 3 and any(k in data for k in ["id", "email", "display_name", "account_status"]):
            has_shape = True
            break
    if fixture_files and not has_shape:
        errors.append("recorded fixture lacks realistic provider shape")
    if errors:
        for err in errors:
            print(err, file=sys.stderr)
        return 1
    if has_shape:
        print("Recorded-fixture shape screen passed; runtime drift detection is not established by this screen.")
    else:
        print("Recording/contract reference screen passed; provider shape and runtime drift detection remain unverified.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
