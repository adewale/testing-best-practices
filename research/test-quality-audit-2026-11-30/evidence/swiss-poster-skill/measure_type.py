"""Replay the civic rendered-poster assertion on a direct or nested body text node."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from playwright.sync_api import sync_playwright


EVIDENCE = Path(__file__).resolve().parent
BODY = "Every station on the last line, one transfer, home before midnight."
TAG = '<p class="body" data-critical="body">'


def posters(base, small):
    assert base.count(TAG + BODY + "</p>") == 1
    return {
        "baseline": base,
        f"direct_{small}px": base.replace(TAG, TAG[:-1] + f' style="font-size:{small}px">'),
        f"wrapper_28px_text_{small}px": base.replace(BODY, f'<span style="font-size:{small}px">' + BODY + "</span>"),
        f"wrapper_{small}px_text_28px": base.replace(TAG + BODY, TAG[:-1] + f' style="font-size:{small}px"><span style="font-size:28px">' + BODY + "</span>"),
    }


def observe_text(fixture, browser):
    page = browser.new_page(viewport={"width": 840, "height": 1200})
    page.route("**/*", lambda route: route.abort())
    html = fixture.split("```html", 1)[1].split("```", 1)[0]
    page.set_content(html, wait_until="load")
    observed = page.locator('[data-critical="body"]').evaluate("""p => {
      const walker = document.createTreeWalker(p, NodeFilter.SHOW_TEXT);
      const runs = [];
      for (let text; (text = walker.nextNode());) {
        if (!text.textContent.trim()) continue;
        const range = document.createRange();
        range.selectNodeContents(text);
        const style = getComputedStyle(text.parentElement);
        runs.push({text: text.textContent, css_size: style.fontSize, color: style.color,
                   first_line_height: range.getClientRects()[0].height});
      }
      const wrapper = getComputedStyle(p);
      return {wrapper_css_size: wrapper.fontSize, wrapper_background: wrapper.backgroundColor, text_runs: runs};
    }""")
    page.close()
    return observed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("--native", action="store_true", help="Run just the unadapted CLI baseline.")
    parser.add_argument("--bold", action="store_true", help="Use the 700 body weight of the repository's native unit-test poster.")
    parser.add_argument("--panel", action="store_true", help="Give critical copy the solid dark field recommended by the skill.")
    parser.add_argument("--size", type=int, choices=[10, 12], default=10,
                        help="Use the unit-test 10px or 12px immediately below the 13px body floor.")
    args = parser.parse_args()
    src = args.source.resolve()
    fixture = (src / "evals/oracles/selftest/inputs/rendered-good.md").read_text()
    if args.bold:
        assert fixture.count(".body {") == 1
        fixture = fixture.replace(".body {", ".body { font-weight:700;")
    if args.panel:
        assert fixture.count(".body {") == 1
        fixture = fixture.replace(".body {", ".body { background:#111; color:white; padding:4px 8px;")
    variants = posters(fixture, args.size)
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    if args.native:
        env.pop("SWISS_POSTER_CHROME", None)
        variants = {"baseline": variants["baseline"]}
    else:
        env["SWISS_POSTER_CHROME"] = str(EVIDENCE / "capture_chrome.py")
    with tempfile.TemporaryDirectory(prefix="poster-font-size-") as tmp:
        tmp = Path(tmp)
        shutil.copy2(src / "evals/oracles/rendered_poster_oracle.py", tmp / "rendered_poster_oracle.py")
        with sync_playwright() as driver:
            browser = driver.chromium.launch(executable_path=shutil.which("chromium"))
            print("Independent browser version:", browser.version, flush=True)
            for name, content in variants.items():
                case = tmp / name
                case.mkdir()
                (case / "output.md").write_text(content)
                measurement = observe_text(content, browser)
                cmd = [sys.executable, str(tmp / "rendered_poster_oracle.py"), str(case), "840", "1200"]
                result = subprocess.run(cmd, env=env, cwd=tmp, text=True, capture_output=True, timeout=110)
                lines = result.stdout.splitlines()
                tagged = [s for s in lines if s.startswith(("- ", '{"score"', "OK ", "FAIL ", "UNAVAILABLE "))]
                print(json.dumps({"fixture": name, "observed_text": measurement, "exit": result.returncode,
                                  "oracle": tagged, "stderr": result.stderr.strip()}), flush=True)
            browser.close()


if __name__ == "__main__":
    main()
