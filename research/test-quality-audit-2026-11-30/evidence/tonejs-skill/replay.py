"""Offline check of the pinned skill's two public commands. Run from any directory."""

import argparse
import base64
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
from tempfile import TemporaryDirectory


def replace_once(path, before, after):
    content = path.read_text()
    if content.count(before) != 1:
        raise ValueError(f"Expected exactly one occurrence of {before!r} in {path}")
    path.write_text(content.replace(before, after))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("which", choices=["probes", "render"])
    parser.add_argument("--source", type=Path, default=Path(__file__).resolve().parents[3] / "sources/tonejs-skill")
    parser.add_argument("--tone", type=Path, default=Path("/tmp/tonejs-audit-15.1.22.tgz"))
    parser.add_argument("--playwright-modules", type=Path, default=Path("/workspace/pr623-dual-audit-2026-11-28/ours-audit/runtime/node_modules"))
    parser.add_argument("--chrome", default="/usr/bin/chromium")
    args = parser.parse_args()
    packages = json.loads((args.source / "package-lock.json").read_text())["packages"]
    digest = base64.b64encode(hashlib.sha512(args.tone.read_bytes()).digest()).decode()
    assert packages["node_modules/tone"]["integrity"] == f"sha512-{digest}"
    with TemporaryDirectory(prefix="tone-skill-review-") as folder:
        root = Path(folder)
        scripts = root / "skills/tonejs/scripts"
        scripts.mkdir(parents=True)
        for filename in ["browser.mjs", "run-probes.mjs", "probes.js", "render-check.mjs"]:
            shutil.copyfile(args.source / "skills/tonejs/scripts" / filename, scripts / filename)
        modules = root / "node_modules"
        for name in ["playwright", "playwright-core"]:
            shutil.copytree(args.playwright_modules / name, modules / name)
        with tarfile.open(args.tone) as archive:
            for name in ["build/Tone.js", "package.json"]:
                dest = modules / "tone" / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(archive.extractfile(f"package/{name}").read())
        env = dict(os.environ, CHROME_PATH=args.chrome,
                   CHROME_ARGS="--disable-background-networking --proxy-server=127.0.0.1:9 --autoplay-policy=no-user-gesture-required",
                   GITHUB_WORKSPACE=str(root), RUNNER_TEMP=str(root))
        observations = []
        meta = {
            "tone": json.loads((modules / "tone/package.json").read_text())["version"],
            "tone_sha512_matches_lock": True,
            "playwright": json.loads((modules / "playwright/package.json").read_text())["version"],
            "node": subprocess.check_output(["node", "--version"], text=True).strip(),
            "chromium": subprocess.check_output([args.chrome, "--version"], text=True).strip(),
        }

        def record(label, cmd):
            proc = subprocess.run(cmd, cwd=root, env=env, text=True, capture_output=True, timeout=35)
            row = {"trial": label, "command": cmd, "exit": proc.returncode, "stdout": proc.stdout.strip(), "stderr": proc.stderr.strip()}
            observations.append(row)
            return row

        if args.which == "probes":
            probe = "skills/tonejs/scripts/run-probes.mjs"
            gate = 'node "$GITHUB_WORKSPACE/skills/tonejs/scripts/run-probes.mjs" | tee "$RUNNER_TEMP/probes.txt"'
            record("clean-direct", ["node", probe])
            record("clean-workflow-pipeline", ["bash", "-e", "-c", gate])
            replace_once(scripts / "probes.js", "tr.bpm.value = 60; const b", "tr.bpm.value = 120; const b")
            record("tempo-fixture-fault-direct", ["node", probe])
            record("tempo-fixture-fault-workflow-pipeline", ["bash", "-e", "-c", gate])
            record("tempo-fixture-fault-pipefail-control", ["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", gate])
        else:
            amplitudes = {"ordinary": 0.5, "full-scale": 1.0, "slightly-over": 1 + 1 / 4096, "clearly-over": 1.25, "silence": 0}
            for name, value in amplitudes.items():
                (root / f"{name}.js").write_text(
                    "const samples = new Float32Array(2048);\n"
                    f"samples[512] = {value!r};\n"
                    "new Tone.Player(Tone.ToneAudioBuffer.fromArray(samples)).toDestination().start(0);\n"
                )
            def render(prefix, name):
                row = record(prefix + name, ["node", "skills/tonejs/scripts/render-check.mjs", f"{name}.js", "--duration", "0.05", "--channels", "1", "--json"])
                value = amplitudes[name]
                row["input_sample"] = value
                row["sample_dBFS_lower_bound_on_true_peak"] = 20 * math.log10(value) if value else None
            for name in amplitudes:
                render("clean-", name)
            render_path = scripts / "render-check.mjs"
            replace_once(render_path, "truePeakDb: db(tp),", "truePeakDb: db(tp), overFullScale: tp > 1,")
            replace_once(render_path, "c.truePeakDb > 0", "c.overFullScale")
            for name in ["slightly-over", "full-scale", "ordinary", "clearly-over", "silence"]:
                render("raw-threshold-control-", name)
        print(json.dumps({"runtime": meta, "observations": observations}, indent=2))


if __name__ == "__main__":
    main()
