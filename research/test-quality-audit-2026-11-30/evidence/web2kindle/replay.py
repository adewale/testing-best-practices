"""Run the actual package check and the offline article probe in isolated scratch."""
import ctypes
import ctypes.util
import errno
import hashlib
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REV = "1ffc9e48b3620ec3ef7d50169842369fdeec61c8"


def deny_internet_sockets():
    """Apply an inherited IPv4/IPv6 socket filter before running either child."""
    class Compare(ctypes.Structure):
        _fields_ = [("arg", ctypes.c_uint), ("op", ctypes.c_int),
                    ("a", ctypes.c_uint64), ("b", ctypes.c_uint64)]

    lib = ctypes.CDLL(ctypes.util.find_library("seccomp"))
    lib.seccomp_init.argtypes = [ctypes.c_uint32]
    lib.seccomp_init.restype = ctypes.c_void_p
    lib.seccomp_syscall_resolve_name.argtypes = [ctypes.c_char_p]
    lib.seccomp_rule_add_array.argtypes = [
        ctypes.c_void_p, ctypes.c_uint32, ctypes.c_int, ctypes.c_uint, ctypes.POINTER(Compare)]
    lib.seccomp_load.argtypes = [ctypes.c_void_p]
    lib.seccomp_release.argtypes = [ctypes.c_void_p]
    ctx = lib.seccomp_init(0x7fff0000)
    assert ctx
    for family in (socket.AF_INET, socket.AF_INET6):
        assert lib.seccomp_rule_add_array(
            ctx, 0x50000 | errno.EACCES, lib.seccomp_syscall_resolve_name(b"socket"),
            1, ctypes.byref(Compare(0, 4, family, 0))) == 0
    assert lib.seccomp_load(ctx) == 0
    lib.seccomp_release(ctx)


def run(job, cmd, workspace, env):
    proc = subprocess.run(cmd, cwd=workspace, env=env, preexec_fn=deny_internet_sockets,
                          timeout=60, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    print(f"\n{job} | {' '.join(map(str, cmd))} | exit {proc.returncode}", flush=True)
    print(proc.stdout, flush=True)
    return proc.returncode, proc.stdout


def main(checkout, modules):
    tree = json.loads((ROOT / "trees/web2kindle.json").read_text())
    assert tree["sha"] == REV and not tree["truncated"]
    with tempfile.TemporaryDirectory(prefix="web2kindle-pdf-review-") as scratch:
        scratch = Path(scratch)
        work = scratch / "project"
        for item in tree["tree"]:
            if item["type"] != "blob":
                continue
            data = (checkout / item["path"]).read_bytes()
            digest = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
            assert digest == item["sha"], item["path"]
            dest = work / item["path"]
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        subprocess.run(["cp", "-a", "--reflink=auto", modules, work / "node_modules"], check=True)
        lock = json.loads((work / "package-lock.json").read_text())["packages"]
        used = ["typescript", "@cloudflare/puppeteer", "puppeteer-cmp-clicker", "wrangler"]
        versions = {}
        for name in used:
            installed = json.loads((work / "node_modules" / name / "package.json").read_text())["version"]
            assert installed == lock["node_modules/" + name]["version"], name
            versions[name] = installed
        print("All 31 Git blobs verified. Cached package versions: " + json.dumps(versions), flush=True)
        env = dict(os.environ, CI="1", NO_COLOR="1", WRANGLER_SEND_METRICS="false",
                   NO_UPDATE_NOTIFIER="1", XDG_CONFIG_HOME=str(scratch / "config"),
                   XDG_CACHE_HOME=str(scratch / "cache"), npm_config_offline="true",
                   npm_config_cache=str(scratch / "npm"))
        owner = work / "src/browser.ts"
        base = owner.read_text()
        original = "format: 'letter',"
        assert base.count(original) == 1
        cases = [
            ("baseline", original, 0),
            ("first-page-only fault", original + "\n\t\t\tpageRanges: '1',", 1),
            ("equivalent dimensions", "width: '8.5in',\n\t\t\theight: '11in',", 0),
        ]
        try:
            for label, replacement, expected in cases:
                owner.write_text(base.replace(original, replacement))
                build_exit, _ = run(label, ["npm", "run", "check"], work, env)
                assert build_exit == 0
                exit_code, output = run(label, ["node", HERE / "render.cjs"], work, env)
                assert exit_code == expected
                if expected:
                    assert "missing closing sentence from the rendered article" in output
            ttl = "expirationTtl: 60 * 60 * 24 * 7"
            assert base.count(ttl) == 1
            owner.write_text(base.replace(ttl, "expirationTtl: 'one week'"))
            exit_code, output = run("wrong KV option type", ["npm", "run", "check"], work, env)
            assert exit_code != 0 and "Type 'string' is not assignable to type 'number'" in output
        finally:
            owner.write_text(base)
            assert owner.read_bytes() == (checkout / "src/browser.ts").read_bytes()


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
