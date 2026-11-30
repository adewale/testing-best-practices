"""Run a bounded matchmaking audit against materialized, pinned blobs and existing dependencies."""

import argparse
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import tempfile


EVIDENCE = Path(__file__).resolve().parent
ROOT = EVIDENCE.parents[2]
SOURCE = ROOT / "sources/vaders"
DEPS = Path("/tmp/vaders-current-audit-deps/node_modules")
FILES = [
    "package.json", "scripts/write-build-info.mjs",
    "web/src/api/roomApi.ts", "web/src/api/roomApi.test.ts",
    "web/src/router.ts", "web/src/router.test.ts",
    "worker/vitest.config.ts", "worker/src/index.ts", "worker/src/Matchmaker.ts",
    "worker/src/Matchmaker.test.ts", "worker/src/GameRoom.ts", "worker/src/logger.ts",
    "worker/src/env.ts", "worker/src/game/reducer.ts", "worker/src/game/scaling.ts",
    "worker/src/mocks/cloudflare-workers.ts", "shared/types.ts", "shared/protocol.ts",
    "shared/state-defaults.ts",
]
PHASES = ["baseline", "unrelated-query", "wrong-path", "explicit-get", "query-repair"]


def replace_one(path, old, new):
    original = path.read_text()
    if original.count(old) != 1:
        raise ValueError(f"Expected one occurrence in {path}")
    path.write_text(original.replace(old, new))


def run_phase(phase):
    env = {**os.environ, "VITE_SERVER_URL": "http://game.example", "NO_COLOR": "1"}
    with tempfile.TemporaryDirectory(prefix="vaders-matchmaking-") as directory:
        scratch = Path(directory)
        for name in FILES:
            (scratch / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(SOURCE / name, scratch / name)
        # Preserve relative package command links but give every trial its own
        # copies of packages and writable Vite caches.
        for entry in DEPS.rglob("*"):
            if entry.is_symlink() and not entry.resolve().is_relative_to(DEPS):
                raise ValueError(f"External cache link: {entry}")
        shutil.copytree(DEPS, scratch / "node_modules", symlinks=True,
                        ignore=shutil.ignore_patterns(".vite", ".vite-temp"))
        shutil.copyfile(EVIDENCE / "http-roundtrip.test.ts", scratch / "http-roundtrip.test.ts")
        (scratch / "audit.config.mjs").write_text(
            "import { fileURLToPath } from 'node:url'\n"
            "export default { test: { environment: 'node' }, resolve: { alias: { "
            "'cloudflare:workers': fileURLToPath(new URL('./worker/src/mocks/cloudflare-workers.ts', import.meta.url)) "
            "} } }\n"
        )
        api = scratch / "web/src/api/roomApi.ts"
        if phase == "wrong-path":
            replace_one(api, "/matchmake`)", "/matchmake/lobby`)")
        if phase == "explicit-get":
            replace_one(api, "/matchmake`)", "/matchmake`, { method: 'GET' })")
        if phase == "query-repair":
            replace_one(scratch / "web/src/router.ts", "search.includes('matchmake=true')",
                        "new URLSearchParams(search).get('matchmake') === 'true'")

        def check(args, expected=0, here=scratch):
            print(f"\n[{phase}] cwd={here.relative_to(scratch)} {shlex.join(args)}", flush=True)
            completed = subprocess.run(args, cwd=here, env=env, stderr=subprocess.STDOUT, timeout=45)
            print(f"observed process exit {completed.returncode}, expected {expected}", flush=True)
            if completed.returncode != expected:
                raise SystemExit(2)

        native = ["node", "node_modules/vitest/vitest.mjs", "run", "--config", "audit.config.mjs"]
        if phase in {"baseline", "wrong-path", "explicit-get"}:
            check(["node", "scripts/write-build-info.mjs"])
            check([*native, "web/src/api/roomApi.test.ts"], expected=int(phase == "explicit-get"))
            check([*native, "http-roundtrip.test.ts", "--disableConsoleIntercept"],
                  expected=int(phase == "wrong-path"))
            old_check = """    expect(fetchCall[0]).toContain('/matchmake')
    // GET is the default method, so no explicit method should be set
    expect(fetchCall[1]).toBeUndefined()"""
            effective_request_check = """    const request = new Request(fetchCall[0], fetchCall[1])
    expect(request.url).toBe('http://game.example/matchmake')
    expect(request.method).toBe('GET')"""
            # game.example is the server URL explicitly configured for each trial.
            replace_one(scratch / "web/src/api/roomApi.test.ts", old_check, effective_request_check)
            print("Scratch assertion replacement: normalize Request and check the configured URL and GET",
                  flush=True)
            check([*native, "web/src/api/roomApi.test.ts"], expected=int(phase == "wrong-path"))
        if phase in {"baseline", "query-repair"}:
            check([*native, "web/src/router.test.ts", "-t", "parseRoute"])
            check(["node", str(EVIDENCE / "route-query.mjs"), "controls"])
        if phase == "baseline":
            check(["node", "../node_modules/vitest/vitest.mjs", "run", "src/Matchmaker.test.ts",
                   "-t", "GET /find"], here=scratch / "worker")
        if phase in {"unrelated-query", "query-repair"}:
            check(["node", str(EVIDENCE / "route-query.mjs"), "equivalent-ref"],
                  expected=int(phase == "unrelated-query"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=[*PHASES, "all"])
    selected = parser.parse_args().phase
    for phase in PHASES if selected == "all" else [selected]:
        run_phase(phase)
