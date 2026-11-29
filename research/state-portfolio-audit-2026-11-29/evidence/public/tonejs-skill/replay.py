"""Replay local witnesses against a checkout and the already cached, lockfile-pinned Tone archive."""
import argparse
import base64
import hashlib
import json
import os
import subprocess
import tarfile
import tempfile
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repo", "tone_archive", "playwright", "chromium"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    repo = args.repo.resolve()
    lock = json.loads((repo / "package-lock.json").read_text())["packages"]["node_modules/tone"]
    integrity = "sha512-" + base64.b64encode(hashlib.sha512(args.tone_archive.read_bytes()).digest()).decode()
    assert integrity == lock["integrity"]
    with tempfile.TemporaryDirectory(prefix="tone-state-") as name:
        work = Path(name)
        tone = work / "node_modules/tone"
        with tarfile.open(args.tone_archive) as archive:
            for member in ("package.json", "build/Tone.js", "build/esm/effect/Reverb.d.ts"):
                dest = tone / member
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(archive.extractfile("package/" + member).read())

        runner = Path(__file__).with_name("probe-rerun.cjs").resolve()
        ui = subprocess.run([
            "node", str(runner), str(repo), str(tone / "build/Tone.js"),
            str(args.playwright.resolve()), str(args.chromium.resolve()),
        ], capture_output=True, text=True, timeout=90)
        if ui.returncode:
            raise RuntimeError(ui.stderr + ui.stdout)

        cli = repo / "skills/tonejs/scripts/tonedoc.mjs"
        offline = work / "offline.cjs"
        offline.write_text("globalThis.fetch = async () => new Response(null, {status: 503});\n")
        env = {**os.environ, "XDG_CACHE_HOME": str(work / "empty-cache")}

        def lookup(version):
            proc = subprocess.run(["node", "--require", str(offline), str(cli), "Reverb", "--version", version],
                                  cwd=work, env=env, capture_output=True, text=True, timeout=10)
            result = {"requested": version, "localRelease": lock["version"], "exit": proc.returncode,
                      "declaredSameVersion": "same version, less structure" in proc.stderr,
                      "printedLocalDeclaration": str(tone / "build/esm/effect/Reverb.d.ts") in proc.stdout}
            assert proc.returncode == 0 and result["declaredSameVersion"] and result["printedLocalDeclaration"]
            return result

        # Run the literal probe command the workflow gives its implicit Linux shell.
        # Give real Playwright a missing browser executable as a controlled startup failure.
        workflow = (repo / ".github/workflows/check-tone-docs.yml").read_text().splitlines()
        pipeline = next(line.strip().removeprefix("run: ") for line in workflow if "run: node" in line and "run-probes.mjs" in line)
        missing = work / "missing-chromium"
        (work / "node_modules/playwright").symlink_to(args.playwright.resolve(), target_is_directory=True)
        env.update(GITHUB_WORKSPACE=str(repo), RUNNER_TEMP=str(work), CHROME_PATH=str(missing))
        def probe_command(args):
            proc = subprocess.run(args, cwd=work, env=env, capture_output=True, text=True, timeout=15)
            assert str(missing) in proc.stderr, (proc.returncode, proc.stderr)
            return proc.returncode
        script = work / "probe-step.sh"
        script.write_text(pipeline + "\n")
        direct = probe_command(["node", str(repo / "skills/tonejs/scripts/run-probes.mjs")])
        default = probe_command(["bash", "-e", str(script)])
        preserving = probe_command(["bash", "-eo", "pipefail", str(script)])
        assert (direct, default, preserving) == (2, 0, 2)
        print(json.dumps({"browser": json.loads(ui.stdout), "fallback": [lookup("15.5.57"), lookup(lock['version'])],
                          "workflow": {"probeExit": direct, "defaultShellExit": default, "pipefailExit": preserving}}, indent=2))


if __name__ == "__main__":
    main()
