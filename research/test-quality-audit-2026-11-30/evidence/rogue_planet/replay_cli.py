"""Replay the six command tests with isolated source, SQLite files, and offline Go caches."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

import replay


def copy_dir(source, destination):
    subprocess.run(["cp", "-R", "--reflink=auto", str(source), str(destination)], check=True)


def run(opts):
    with tempfile.TemporaryDirectory(prefix="opml-cli-") as temp:
        trial = Path(temp)
        work = trial / "repo"
        seed = trial / "private-baseline-cache"
        for variant in ["baseline", "trace", "drop-export", "preview", "isolated", "isolated-preview"]:
            work.mkdir()
            files = [opts.source / "go.mod", opts.source / "go.sum"]
            for group in ["cmd/rp", "pkg", "internal"]:
                for path in (opts.source / group).rglob("*.go"):
                    if group == "cmd/rp" or not path.name.endswith("_test.go"):
                        files.append(path)
            for path in files:
                target = work / path.relative_to(opts.source)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, target)
            test_path = work / "cmd/rp/opml_integration_test.go"
            if variant in ("trace", "isolated"):
                comment = "\t// List feeds from new database"
                test_path.write_text(replay.change(test_path.read_text(), comment,
                                     '\tt.Logf("import receipt: %s", importOpts.Output.(*bytes.Buffer).String())\n' + comment))
            if variant in ("isolated", "isolated-preview"):
                test_path.write_text(replay.change(test_path.read_text(), "\tdir2 := t.TempDir()",
                                     "\tdir2, cleanup2 := setupTestDir(t)\n\tdefer cleanup2()"))
            if variant in ("preview", "isolated-preview"):
                importer = work / "cmd/rp/cmd_import_opml.go"
                importer.write_text(replay.change(importer.read_text(), "if opts.DryRun {", "if len(feeds) > 0 {"))
            if variant == "drop-export":
                replay.select_variant(work / "pkg/opml/opml.go", variant)
            cache = trial / "cache"
            modcache = trial / "modules"
            copy_dir(opts.modcache, modcache)
            subprocess.run(["chmod", "-R", "u+w", str(modcache)], check=True)
            if seed.exists() or opts.cache_seed:
                copy_dir(seed if seed.exists() else opts.cache_seed, cache)
            env = dict(os.environ, GOPATH=str(trial / "gopath"), GOCACHE=str(cache), GOMODCACHE=str(modcache),
                       GOENV="off", GOWORK="off", GOTOOLCHAIN="local", GOPROXY="off", GOSUMDB="off",
                       GOMAXPROCS="2", CGO_ENABLED="1")
            selector = "^TestOPML" if variant in ("baseline", "drop-export", "preview") else "^TestOPMLRoundTrip$"
            args = [replay.GO, "test", "-mod=readonly", "-count=1", "-v", "-run", selector, "./cmd/rp"]
            result = subprocess.run(args, cwd=work, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            (opts.logs / f"cli-{variant}.log").write_text(f"variant={variant}\n{' '.join(args)}\n{result.stdout}exit={result.returncode}\n")
            print(f"cli {variant} exit={result.returncode}", flush=True)
            if result.returncode != int(variant in ("preview", "isolated-preview")):
                raise RuntimeError(f"unexpected status; see cli-{variant}.log")
            if variant == "baseline":
                cache.rename(seed)
            else:
                shutil.rmtree(cache)
            shutil.rmtree(work)
            shutil.rmtree(modcache)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=replay.SOURCE)
    parser.add_argument("--logs", type=Path, default=Path.cwd())
    parser.add_argument("--cache-seed", type=Path)
    parser.add_argument("--modcache", type=Path, required=True, help="existing populated Go module cache for the pinned go.sum")
    opts = parser.parse_args()
    opts.logs.mkdir(parents=True, exist_ok=True)
    run(opts)
