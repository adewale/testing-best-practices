"""Reproduce one named check against local frozen sources. Faults use unlinked copies."""
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile

evidence = Path(__file__).resolve().parent
source = evidence.parents[2] / "sources" / "aha"
mode = sys.argv[1]
env = os.environ.copy()
client = "clients/typescript/"
transport = client + "transports/stdio.ts"
test = client + "test/stdio.test.ts"
script = "scripts/verify.sh"


def temporary_copy(root, filename):
    dest = root / filename
    dest.parent.mkdir(exist_ok=True, parents=True)
    shutil.copyfile(source / filename, dest)
    return dest


def change(path, before, after):
    contents = path.read_text()
    assert contents.count(before) == 1, before
    path.write_text(contents.replace(before, after))


def execute(args, cwd):
    print("cwd", cwd, flush=True)
    print("$", shlex.join(map(str, args)), flush=True)
    run = subprocess.run(args, cwd=cwd, env=env, stdin=subprocess.DEVNULL, timeout=75)
    print("exit", run.returncode, flush=True)
    return run.returncode


with tempfile.TemporaryDirectory(prefix="aha-quality-") as temp:
    scratch = Path(temp)
    if mode == "client":
        result = execute(["node", "--experimental-strip-types", "--test", test], source)
    elif mode == "ts-tier":
        names = [script, transport, test, client + "aha-mcp.ts", client + "transports/http.ts",
                 client + "tsconfig.json", client + "package.json"]
        for filename in names:
            temporary_copy(scratch, filename)
        cached_typescript = Path(env.get("AHA_AUDIT_TYPESCRIPT",
            "/workspace/mermaid-structural-repair-2026-11-29/repo/bench-report/.trident/"
            "f080278e31e4202ca89d524e4ee9e4cf3cbff038/node_modules/typescript"))
        modules = scratch / client / "node_modules"
        shutil.copytree(cached_typescript, modules / "typescript")
        (modules / ".bin").mkdir()
        (modules / ".bin/tsc").symlink_to("../typescript/bin/tsc")
        env.update({"npm_config_cache": str(scratch / "npm-cache"), "npm_config_offline": "true"})
        result = execute(["bash", script, "ts"], scratch)
    elif mode == "python-reference":
        env.update({"AHA_REF_SERVER": "python3 scripts/mcp-conformance/reference_server.py"})
        result = execute(["node", "--experimental-strip-types", "--test", "--test-name-pattern",
                          "official Python SDK", client + "test/stdio.conformance.test.ts"], source)
    elif mode in {"stream-end", "stream-error", "stream-correction"}:
        location = source
        if mode == "stream-correction":
            location = scratch
            for name in (transport, client + "aha-mcp.ts", client + "package.json"):
                temporary_copy(scratch, name)
            change(scratch / transport, 'stdout.on("error", (err: Error) => rejectAll(err));',
                   'stdout.on("error", (err: Error) => rejectAll(new AhaMcpError(err.message, "transport_closed")));')
        event = "end" if mode == "stream-end" else "error"
        result = execute(["node", "--experimental-strip-types", evidence / "stdio-stream.mjs",
                          location, event], location)
    elif mode in {"go-baseline", "go-extra-package", "go-allowed"}:
        go = "/tmp/test-audit-toolchain/go/bin/go"
        gofiles = ["verify_mutation_test.go", "infrastructure_isolation_test.go"]
        for name in (script, "go.mod", *("internal/testquality/" + n for n in gofiles)):
            temporary_copy(scratch, name)
        if mode == "go-extra-package":
            change(scratch / script, '      continue\n    fi\n    # Adds diff.relative',
                   '      :\n    fi\n    # Adds diff.relative')
        elif mode == "go-allowed":
            change(scratch / script, 'git diff --quiet --merge-base', 'git diff --merge-base --quiet')
        # Keep any compiler writes local, even for the faulted scratch run.
        cache = scratch / "compiler-cache"
        seed_cache = Path("/tmp/test-audit-go-cache")
        if seed_cache.is_dir():
            shutil.copytree(seed_cache, cache)
        else:
            cache.mkdir()
        env.update({"GOCACHE": str(cache), "GOPATH": str(scratch / "gopath"),
                    "GOPROXY": "off", "GOTOOLCHAIN": "local", "GOWORK": "off"})
        result = execute([go, "test", "-count=1", "-v", "-run",
                          "^TestVerifyMutationDiffRunsInsideChangedPackagesOnly$", *gofiles],
                         scratch / "internal/testquality")
    else:
        raise SystemExit("unknown check " + mode)
sys.exit(result)
