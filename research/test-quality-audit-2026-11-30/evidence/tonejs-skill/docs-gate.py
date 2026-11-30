"""Exercise the documentation step on a small local corpus using the workflow command."""

import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory


source = Path(__file__).resolve().parents[3] / "sources/tonejs-skill"
version = "15.1.22"
with TemporaryDirectory(prefix="tone-doc-gate-") as folder:
    root = Path(folder)
    skill = root / "skills/tonejs"
    (skill / "scripts").mkdir(parents=True)
    (skill / "references").mkdir()
    (root / "tools").mkdir()
    shutil.copyfile(source / "tools/check-skill.mjs", root / "tools/check-skill.mjs")
    (skill / "scripts/probes.js").write_text("window.TONE_PROBES = [];\n")
    valid = f"[Gain parameter](https://tonejs.github.io/docs/{version}/classes/Gain.html#gain)\n"
    (skill / "SKILL.md").write_text(valid)
    cache = root / "cache/tonedoc"
    cache.mkdir(parents=True)
    # Local TypeDoc-shaped fixture. The locked distribution's Gain.d.ts:34 declares this member.
    (cache / f"tone-{version}.json").write_text(json.dumps({
        "children": [{"name": "Gain", "kind": 128, "children": [{"name": "gain"}]}]
    }))
    preload = root / "offline-metadata.cjs"
    preload.write_text(
        "const routes = new Set([\n"
        "  'https://registry.npmjs.org/tone/latest',\n"
        "  'https://registry.npmjs.org/tone/15.1.22',\n"
        "  'https://raw.githubusercontent.com/Tonejs/Tone.js/15.1.22/package.json'\n"
        "]);\n"
        "globalThis.fetch = async (url) => {\n"
        "  if (!routes.has(String(url))) throw new Error('Unconfigured offline metadata fixture');\n"
        "  return Response.json({ version: '15.1.22' });\n"
        "};\n"
    )
    env = dict(os.environ, NODE_OPTIONS=f"--require={preload}", XDG_CACHE_HOME=str(root / "cache"), RUNNER_TEMP=str(root))
    direct = ["node", "tools/check-skill.mjs", "--version", version, "--sources"]
    pipeline = 'node tools/check-skill.mjs --version "15.1.22" --sources | tee "$RUNNER_TEMP/links.txt"'
    observations = []

    def run(label, cmd):
        result = subprocess.run(cmd, cwd=root, env=env, text=True, capture_output=True, timeout=10)
        observations.append({"trial": label, "command": cmd, "exit": result.returncode,
                             "stdout": result.stdout.strip(), "stderr": result.stderr.strip()})

    run("clean-reduced-doc-corpus", direct)
    (skill / "SKILL.md").write_text(valid.replace("#gain", "#gaain"))
    run("typo-direct", direct)
    run("typo-workflow-pipeline", ["bash", "-e", "-c", pipeline])
    run("typo-pipefail-control", ["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", pipeline])
    (skill / "SKILL.md").write_text(valid.replace("Gain parameter", "Level control"))
    run("link-label-change-pipefail-control", ["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", pipeline])
    print(json.dumps(observations, indent=2))
