"""Compare two representations of body-text colour at the public static and browser checks."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from PIL import Image


EVIDENCE = Path(__file__).resolve().parent
SOURCE = EVIDENCE.parents[2] / "sources" / "slide-maker"
MODULES = Path("/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules")
CASES = {
    "opaque-charcoal": "#222222",
    "allowed-opaque-short": "#222f",
    "opaque-low-contrast": "#92908b",
    "translucent-low-contrast": "#00000066",
}
BG = "#f4f0e8"


def run(args, cwd, env):
    p = subprocess.run(args, cwd=cwd, env=env, text=True, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, timeout=45)
    return p.returncode, re.sub(r"\x1b\[[\d;]*m", "", p.stdout)


def static_control(directory, scratch, env):
    rc, output = run(["npm", "run", "lint", "--", str(directory)], scratch, env)
    return {"exit": rc, "excerpt": [line.strip() for line in output.splitlines()
                                    if "--deck-fg" in line or " FAIL " in line or " PASS " in line]}


def lum(rgb):
    channels = [c / 255 for c in rgb]
    linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
              for v in channels]
    return sum(v * w for v, w in zip(linear, (0.2126, 0.7152, 0.0722)))


def prepare_browser(scratch):
    for name in ("playwright", "playwright-core", "pngjs"):
        shutil.copytree(MODULES / name, scratch / "node_modules" / name)
    browsers = json.loads((MODULES / "playwright-core/browsers.json").read_text())["browsers"]
    rev = next(b["revision"] for b in browsers if b["name"] == "chromium-headless-shell")
    cache = scratch / "browsers"
    binary = (cache / f"chromium_headless_shell-{rev}" / "chrome-headless-shell-linux64"
              / "chrome-headless-shell")
    binary.parent.mkdir(parents=True)
    binary.write_text('#!/bin/sh\nexec /usr/bin/chromium --disable-background-networking '
                      '--disable-component-update --host-resolver-rules="MAP * ~NOTFOUND, '
                      'EXCLUDE localhost, EXCLUDE 127.0.0.1" "$@"\n')
    binary.chmod(0o700)
    return cache


def browser_control(case, color, scratch, env):
    page = scratch / "html" / case
    page.mkdir(parents=True)
    # First swatch is the same inherited foreground as the 16px body text.
    html = f"""<!doctype html><meta charset="utf-8">
<style>
html,body {{margin:0; background:{BG}; color:{color}}}
.swatch {{width:20px; height:20px; background:currentColor}}
p {{font:16px/1.5 sans-serif; margin:0}}
</style>
<main class="slidev-layout slidev-page-1">
<div class="swatch"></div><p>Body text</p><footer>1 / 1</footer></main>"""
    (page / "index.html").write_text(html)
    report = scratch / f"{case}.json"
    shots = scratch / "shots" / case
    rc, output = run(["node", "tools/render-gate.mjs", str(page), "--json", str(report),
                      "--shots", str(shots)], scratch, env)
    if not report.exists():
        raise RuntimeError(f"browser setup failed, exit {rc}\n{output}")
    viewport, = json.loads(report.read_text())["viewports"]
    with Image.open(shots / "desktop" / "slide-01.png") as screenshot:
        pic = screenshot.convert("RGB")
        fg, bg = pic.getpixel((5, 5)), pic.getpixel((40, 5))
    ratio = (lum(bg) + 0.05) / (lum(fg) + 0.05)
    return {
        "exit": rc, "slide_ids": [s["i"] for s in viewport["slides"]],
        "contrast_findings": viewport["contrastFails"], "overflow": viewport["overflowFails"],
        "flash": viewport["flashBangs"], "foreground_pixel": fg,
        "background_pixel": bg, "measured_WCAG_ratio": round(ratio, 3),
    }


def main():
    result = {
        "source_revision": "5bb2317cc2c7d928d107f74e414dffd7e43087cf",
        "browser_fixture": "One local 16px body-text paragraph, opaque parchment background, "
                           "visible Slidev-style route and counter, same-colour solid swatch. No Slidev build.",
        "cases": {},
    }
    with tempfile.TemporaryDirectory(prefix="slide-maker-alpha-") as tmp:
        scratch = Path(tmp)
        (scratch / "tools").mkdir()
        for name in ("deck-lint.mjs", "deck-lint.test.mjs", "render-gate.mjs", "slidev-nav.mjs"):
            shutil.copyfile(SOURCE / "tools" / name, scratch / "tools" / name)
        shutil.copyfile(SOURCE / "package.json", scratch / "package.json")
        demo = scratch / "examples/demo"
        shutil.copytree(SOURCE / "examples/demo", demo)
        cache = prepare_browser(scratch)
        env = {**os.environ, "PLAYWRIGHT_BROWSERS_PATH": str(cache),
               "XDG_CACHE_HOME": str(scratch / "cache"), "npm_config_offline": "true",
               "npm_config_cache": str(scratch / "npm"), "npm_config_update_notifier": "false"}
        result["versions"] = {cmd: run([cmd, "--version"], scratch, env)[1].strip()
                              for cmd in ("node", "npm", "chromium")}
        result["versions"].update({name: json.loads((MODULES / name / "package.json").read_text())["version"]
                                   for name in ("playwright", "playwright-core", "pngjs")})
        rc, output = run(["npm", "test"], scratch, env)
        result["unit"] = {"exit": rc, "excerpt": [l for l in output.splitlines()
                                                 if "WCAG" in l or any(w in l for w in ("tests ", "pass ", "fail "))]}
        result["original_demo"] = static_control(demo, scratch, env)
        for case, color in CASES.items():
            variant = scratch / "demo-variants" / case
            shutil.copytree(demo, variant)
            token = variant / "styles/tokens.css"
            data = token.read_text()
            assert data.count("--deck-fg: #2b2622;") == 1
            token.write_text(data.replace("--deck-fg: #2b2622;", f"--deck-fg: {color};"))
            result["cases"][case] = {"foreground": color,
                                     "static": static_control(variant, scratch, env),
                                     "browser": browser_control(case, color, scratch, env)}
    (EVIDENCE / "palette-results.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
