"""Run the frozen OPML package and an independent decoder in isolated copies."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[2] / "sources" / "rogue_planet"
PACKAGES = ("go.mod", "pkg/timeprovider/timeprovider.go", "pkg/opml/opml.go", "pkg/opml/opml_test.go")
GO = os.environ.get("AUDIT_GO", "/tmp/test-audit-toolchain/go/bin/go")


def change(source, old, new):
    if source.count(old) != 1:
        raise RuntimeError(f"expected one occurrence of {old!r}")
    return source.replace(old, new)


def select_variant(path, variant):
    source = path.read_text()
    if variant == "drop-export":
        source = change(source, "\n\t\t\tHTMLUrl: feed.WebURL,", "")
    if variant == "drop-import":
        source = change(source, "\n\t\t\t\tWebURL:  outline.HTMLUrl,", "")
    if variant == "reorder":
        lines = source.splitlines(keepends=True)
        xml_index = next(i for i, line in enumerate(lines) if line.startswith("\tXMLUrl  string"))
        html_index = next(i for i, line in enumerate(lines) if line.startswith("\tHTMLUrl string"))
        lines[xml_index], lines[html_index] = lines[html_index], lines[xml_index]
        source = "".join(lines)
    if variant != "baseline":
        path.write_text(source)


def run(variant, source, logs, cache_seed):
    with tempfile.TemporaryDirectory(prefix="opml-wire-") as temp:
        work = Path(temp) / "repo"
        for rel in PACKAGES:
            (work / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / rel, work / rel)
        (work / "wirecheck").mkdir()
        shutil.copyfile(HERE / "website_wire_test.go", work / "wirecheck" / "website_wire_test.go")
        select_variant(work / "pkg/opml/opml.go", variant)
        cache = Path(temp) / "cache"
        if cache_seed:
            subprocess.run(["cp", "-R", "--reflink=auto", str(cache_seed), str(cache)], check=True)
        env = dict(os.environ, GOENV="off", GOWORK="off", GOTOOLCHAIN="local", GOPROXY="off", GOSUMDB="off",
                   GOPATH=str(Path(temp) / "gopath"), GOCACHE=str(cache), GOMAXPROCS="2")
        cases = [("stock", "./pkg/opml"), ("wire", "./wirecheck")]
        for name, package in cases:
            args = [GO, "test", "-mod=readonly", "-count=1", "-v", package]
            result = subprocess.run(args, cwd=work, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            receipt = f"variant={variant}, target={name}\n{' '.join(args)}\n{result.stdout}exit={result.returncode}\n"
            (logs / f"{variant}-{name}.log").write_text(receipt)
            print(f"{variant} {name} exit={result.returncode}", flush=True)
            expected = int((variant, name) in {("drop-export", "wire"), ("drop-import", "stock")})
            if result.returncode != expected:
                raise RuntimeError(f"unexpected status; see {variant}-{name}.log")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--logs", type=Path, default=Path.cwd())
    parser.add_argument("--cache-seed", type=Path, help="optional existing Go build cache, copied into each trial")
    parser.add_argument("--variant", choices=["baseline", "drop-export", "reorder", "drop-import"], action="append")
    opts = parser.parse_args()
    opts.logs.mkdir(parents=True, exist_ok=True)
    for variant in opts.variant or ["baseline", "drop-export", "reorder", "drop-import"]:
        run(variant, opts.source, opts.logs, opts.cache_seed)
