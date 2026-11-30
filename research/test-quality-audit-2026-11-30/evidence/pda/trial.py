"""Run one offline case. Only the CLI and the successful/failed manifest write are real trial operations."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

here = Path(__file__).resolve().parent
source = here.parents[2] / "sources/pda"
mode = sys.argv[1]
if mode not in {"healthy", "read-only", "repaired", "skip", "caret", "caret-repaired"}:
    sys.exit("choose healthy, read-only, repaired, skip, caret, or caret-repaired")

with tempfile.TemporaryDirectory(prefix="pda-audit-") as directory:
    base = Path(directory)
    repo = base / "repo"
    (repo / "scripts").mkdir(parents=True)
    for name in ("package.json", "package-lock.json", "scripts/upgrade-report.ts", "scripts/upgrade-dry-run.mjs"):
        shutil.copyfile(source / name, repo / name)
    cli = repo / "scripts/upgrade-dry-run.mjs"
    if mode == "repaired":
        code = cli.read_text()
        original = '    run("npm", ["pkg", "set", ...specs], { cwd: dir });'
        guard = '    if (!step("prepare candidate manifest", "npm", ["pkg", "set", ...specs]).ok) return { steps, missing: [], typeErrors: 0 };'
        assert code.count(original) == 1
        cli.write_text(code.replace(original, guard))
    if mode == "caret-repaired":
        report = repo / "scripts/upgrade-report.ts"
        code = report.read_text()
        old = 'return base[0] > 0 ? v[0] === base[0] : v[1] === base[1];'
        fixed = 'return v[0] === base[0] && (base[0] > 0 || (v[1] === base[1] && (base[1] > 0 || v[2] === base[2])));'
        assert code.count(old) == 1
        report.write_text(code.replace(old, fixed))
    commands = base / "bin"
    commands.mkdir()
    fixture = commands / "npm"
    shutil.copyfile(here / "npm-fixture.py", fixture)
    fixture.chmod(0o755)
    real_npm = shutil.which("npm")
    events = base / "events.jsonl"
    env = {
        "PATH": str(commands) + os.pathsep + os.environ["PATH"],
        "TMPDIR": str(base),
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": os.devnull,
        "PDA_AUDIT_NPM": real_npm,
        "PDA_AUDIT_MODE": mode,
        "PDA_AUDIT_EVENTS": str(events),
        "npm_config_cache": str(base / "npm-cache"),
        "npm_config_offline": "true",
        "npm_config_update_notifier": "false",
    }
    for arguments in (["init", "-q"], ["add", "."], ["-c", "user.name=PDA audit", "-c", "user.email=pda-audit@example.invalid", "commit", "-qm", "Frozen fixture"]):
        subprocess.run(["git", *arguments], cwd=repo, env=env, check=True)
    flags = ["--no-install"] if mode == "skip" or mode.startswith("caret") else ["--typecheck-only"]
    result = subprocess.run(["node", str(cli), *flags], cwd=repo, env=env, capture_output=True, text=True, timeout=30)
    history = [json.loads(line) for line in events.read_text().splitlines()] if events.exists() else []
    print(json.dumps({"mode": mode, "cli_exit": result.returncode, "events": history,
                      "printed": [line for line in result.stdout.splitlines() if line.startswith(("| Installed", "| Candidate", "| npm ", "| prepare ", "Not run:"))],
                      "stderr": result.stderr.strip()}, indent=2))
    assert result.returncode == 0, result.stderr  # The public command promises a report, including on trial failure.
    if mode.startswith("caret"):
        semver = Path(real_npm).resolve().parents[1] / "node_modules/semver"
        # npm's own range engine supplies the expected answer independently of PDA.
        comparison = """
          import { createRequire } from 'node:module';
          const require = createRequire(import.meta.url);
          const npmSemver = require(process.argv[1]);
          const { satisfies } = await import('./scripts/upgrade-report.ts');
          const cases = [['1.7.0', '^0.7.2'], ['0.7.3', '^0.7.2'], ['0.0.4', '^0.0.3'], ['0.0.3', '^0.0.3']];
          console.log(JSON.stringify(cases.map(([v,r]) => ({v,r,npm:npmSemver.satisfies(v,r),pda:satisfies(v,r)}))));
        """
        oracle = subprocess.run(["node", "--input-type=module", "-e", comparison, str(semver)], cwd=repo, env=env, capture_output=True, text=True, check=True)
        answers = json.loads(oracle.stdout)
        print(json.dumps({"npm_semver":json.loads((semver/"package.json").read_text())["version"], "cases":answers}, indent=2))
        assert not answers[0]["npm"] and answers[1]["npm"]
        assert "| Candidate | 1.7.0 | none takes this pi yet |" in result.stdout, "reported a compatible agents release for an npm-incompatible peer"
        assert all(row["pda"] == row["npm"] for row in answers)
    elif mode == "skip":
        assert not history and "Not run: --no-install." in result.stdout
    elif mode == "healthy":
        assert history[0]["exit"] == 0 and history[1]["pi"] == "~1.7.0" and history[1]["agents"] == "0.35.0"
        assert "| npm run typecheck | passed |" in result.stdout
    else:
        assert history[0]["exit"] != 0 and history[0]["permission_denied"]
        # Independent condition: an unprepared candidate must never receive a passing trial.
        assert not any(event["step"].startswith("stub ") for event in history), "trial continued against the old manifest"
        assert "failed (exit" in result.stdout and "| npm run typecheck | passed |" not in result.stdout
