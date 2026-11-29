"""Compare the released visual-evidence CLI with Pandoc's GFM rendering."""

import json
import subprocess
import sys
from pathlib import Path


CLI = Path(sys.argv[1]).resolve() / "skills/good-pr/scripts/check-visual-evidence.py"
IMAGE = "https://example.org/menu.png"


def observe(prose):
    body = f"## What changed\n\n{prose}\n\n## Screenshots\n\n![Menu after the edit]({IMAGE})\n"
    renderer = subprocess.run(
        ["pandoc", "--from=gfm", "--to=html5"], input=body, text=True,
        capture_output=True, check=True,
    )
    lint = subprocess.run(
        [sys.executable, "-B", str(CLI), "--kind", "ui", "--format", "json", "-"],
        input=body, text=True, capture_output=True, check=False,
    )
    assert not lint.stderr, lint.stderr
    html = renderer.stdout
    assert 'id="screenshots"' in html and html.count("<img ") == 1 and f'src="{IMAGE}"' in html
    return {"markdown": body, "rendered_html": html, "exit": lint.returncode, "lint": json.loads(lint.stdout)}


control = observe("Use the backtick key to open the menu.")
escaped = observe(r"Use the \` key to open the menu.")
assert control["exit"] == 0 and control["lint"]["media_count"] == 1
assert escaped["exit"] == 1 and escaped["lint"]["media_count"] == 0
assert {f["code"] for f in escaped["lint"]["findings"] if f["level"] == "error"} == {"visual-section", "visual-assets"}
print(json.dumps({"control": control, "escaped_backtick": escaped}, indent=2))
