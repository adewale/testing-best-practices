"""Run the pinned poster oracle on small, local HTML documents using real Chromium."""

import importlib.util
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile


def document(hidden, reverse):
    first = '<p id="one" data-critical="body">Bring your ballot.</p>'
    second = '<p id="two" data-critical="body">Doors close at six.</p>'
    paragraphs = second + first if reverse else first + second
    color = "#fff" if hidden else "#111"
    return f"""<!doctype html><html lang="en"><head><style>
        html,body {{ margin:0; background:#fff; color:#111; font-family:sans-serif; }}
        h1,p {{ position:absolute; left:20px; margin:0; font-weight:700; }}
        h1 {{ top:10px; font-size:30px; }}
        #day {{ top:56px; font-size:22px; }}
        #one {{ top:102px; font-size:22px; color:{color}; }}
        #two {{ top:148px; font-size:22px; }}
        </style></head><body><h1 data-critical="title">Town vote</h1>
        <p id="day" data-critical="date">Sunday</p>{paragraphs}</body></html>"""


def main(repo):
    oracle_path = repo / "evals/oracles/rendered_poster_oracle.py"
    module_spec = importlib.util.spec_from_file_location("rendered_poster_oracle", oracle_path)
    oracle = importlib.util.module_from_spec(module_spec)
    module_spec.loader.exec_module(oracle)
    cases = [
        ("both_readable", False, False),
        ("invisible_first", True, False),
        ("same_layout_invisible_last_in_dom", True, True),
    ]
    results = []
    for label, hidden, reverse in cases:
        markup = document(hidden, reverse)
        with tempfile.TemporaryDirectory(prefix="swiss-poster-input-") as tmp:
            (Path(tmp) / "output.md").write_text(markup, encoding="utf-8")
            run = subprocess.run(
                [sys.executable, "-B", str(oracle_path), tmp, "600", "360"],
                text=True, capture_output=True, check=False,
            )
        if run.returncode not in (0, 1) or not run.stdout.startswith('{"score"'):
            raise RuntimeError(f"Oracle exited {run.returncode}: {run.stdout}\n{run.stderr}")
        result = {
            "case": label, "exit": run.returncode,
            "score": json.loads(run.stdout.splitlines()[0])["score"],
            "diagnostics": [line for line in run.stdout.splitlines() if line.startswith("- ")],
        }
        if label == "invisible_first":
            # A second capture exposes the per-element readings the successful CLI omits.
            capture = oracle.audit_render(markup, 600, 360)
            result["body_readings"] = [
                {"text": element["text"], "ink_ratio": pixels["inkRatio"]}
                for element, pixels in zip(capture["critical"], capture["pixel"]["critical"], strict=True)
                if element["role"] == "body"
            ]
            assert result["body_readings"][0]["ink_ratio"] == 0
            assert result["body_readings"][1]["ink_ratio"] > 0.006
        results.append(result)
    print(json.dumps(results, indent=2))
    assert [r["exit"] for r in results] == [0, 0, 1]
    assert [r["score"] for r in results] == [1, 1, 0]
    assert len(results[-1]["diagnostics"]) == 2


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    repo = Path(sys.argv[1]).resolve()
    if "--playwright" in sys.argv[2:]:
        with tempfile.TemporaryDirectory(prefix="swiss-local-capture-") as tmp:
            adapter = Path(__file__).resolve().with_name("capture_chrome.py")
            launcher = Path(tmp) / "capture"
            command = shlex.join([sys.executable, "-B", str(adapter)])
            launcher.write_text(f'#!/bin/sh\nexec {command} "$@"\n', encoding="utf-8")
            launcher.chmod(0o700)
            os.environ["SWISS_POSTER_CHROME"] = str(launcher)
            main(repo)
    else:
        main(repo)
