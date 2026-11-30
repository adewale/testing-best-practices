"""Re-run the documented command with the already installed lockfile tools."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("dependencies", type=Path)
    parser.add_argument("node_bin", type=Path)
    parser.add_argument("case", choices=["baseline", "type-fault"])
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="fibonacci-build-") as temporary:
        trial = Path(temporary)
        for file in ["src/index.ts", "public/index.html", "package.json", "package-lock.json", "tsconfig.json", "wrangler.jsonc"]:
            (trial / file).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(args.source / file, trial / file)
        shutil.copytree(args.dependencies.resolve(), trial / "node_modules", symlinks=True)
        if args.case == "type-fault":
            worker = trial / "src/index.ts"
            original = worker.read_text()
            assert original.count("location: locationInfo,") == 1
            worker.write_text(original.replace("location: locationInfo,", ""))
        env = dict(os.environ)
        env.update({
            "PATH": str(args.node_bin.resolve()) + os.pathsep + env["PATH"],
            "WRANGLER_SEND_METRICS": "false", "WRANGLER_HIDE_BANNER": "true",
            "WRANGLER_LOG_PATH": str(trial / "logs"), "XDG_CONFIG_HOME": str(trial / "config"),
            "XDG_CACHE_HOME": str(trial / "cache"), "npm_config_cache": str(trial / "npmcache"),
            "npm_config_registry": "http://127.0.0.1:9", "npm_config_offline": "true",
            "HTTPS_PROXY": "http://127.0.0.1:9", "HTTP_PROXY": "http://127.0.0.1:9",
            "NO_PROXY": "localhost,127.0.0.1,::1", "CI": "true",
        })
        print(f"case={args.case}, generated types initially present={(trial/'worker-configuration.d.ts').exists()}", flush=True)
        subprocess.run(["node", "--version"], env=env, check=True)
        print("npm run check", flush=True)
        result = subprocess.run(["npm", "run", "check"], cwd=trial, env=env)
        print(f"exit={result.returncode}", flush=True)
        return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
