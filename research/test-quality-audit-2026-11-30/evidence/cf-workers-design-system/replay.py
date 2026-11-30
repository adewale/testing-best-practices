"""Replay each variant on a temporary copy of the verified tree and cached dependencies."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


evidence = Path(__file__).resolve().parent
source = evidence.parents[2] / 'sources' / 'cf-workers-design-system'
parser = argparse.ArgumentParser()
parser.add_argument('dependency_directory', type=Path)
parser.add_argument('variant', choices=['clean', 'wrong-guide', 'extra-guide', 'wrong-alias'])
args = parser.parse_args()


def replace_once(path, old, new):
    text = path.read_text()
    if text.count(old) != 1:
        raise ValueError(f'Expected one fixture anchor in {path}')
    path.write_text(text.replace(old, new))


with tempfile.TemporaryDirectory(prefix='cfdesign-quality-') as temp:
    trial = Path(temp)
    site = trial / 'site'
    shutil.copytree(source, site)
    modules = site / 'node_modules'
    subprocess.run(['cp', '-a', '--reflink=auto', args.dependency_directory, modules], check=True)
    lock = json.loads((site / 'package-lock.json').read_text())['packages']
    versions = {}
    for name in ['wrangler', 'workerd', 'miniflare', 'ajv']:
        versions[name] = json.loads((modules / name / 'package.json').read_text())['version']
        assert versions[name] == lock['node_modules/' + name]['version']
    shutil.copy2(evidence / 'observe.mjs', site / 'observe.mjs')

    recipe = "fetch: ['/skill.md', '/tokens.json', '/components.md', '/prompting.md']"
    if args.variant == 'wrong-guide':
        replace_once(site / 'scripts/build-site.mjs', recipe, recipe.replace('/prompting.md', '/templates.md'))
    elif args.variant == 'extra-guide':
        replace_once(site / 'scripts/build-site.mjs', recipe, recipe.replace("'/prompting.md'", "'/prompting.md', '/templates.md'"))
    elif args.variant == 'wrong-alias':
        replace_once(site / '_redirects', '/prompting.md /docs/PROMPTING.md 200', '/prompting.md /docs/TEMPLATES.md 200')

    env = {name: os.environ[name] for name in ['PATH', 'HOME', 'LANG'] if name in os.environ}
    env.update(CI='1', CLOUDFLARE_CF_FETCH_ENABLED='false', WRANGLER_SEND_METRICS='false',
               NODE_OPTIONS='--dns-result-order=ipv4first', XDG_CONFIG_HOME=str(trial / 'config'),
               XDG_CACHE_HOME=str(trial / 'cache'), npm_config_cache=str(trial / 'npm'),
               NODE_COMPILE_CACHE=str(trial / 'node-cache'), NO_PROXY='*')
    commands = [['npm', 'run', 'build'], ['npm', 'test'], ['npm', 'run', 'validate:schemas'], ['node', 'observe.mjs']]
    print(f'Variant: {args.variant}. Node {subprocess.check_output(["node", "-v"], text=True).strip()}. Dependencies: {versions}', flush=True)
    observed = []
    for command in commands:
        result = subprocess.run(command, cwd=site, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=75)
        print(f'$ {" ".join(command)}: exit {result.returncode}', flush=True)
        lines = result.stdout.splitlines()
        if command == ['npm', 'test']:
            # Keep named cases, counts and the independent asset-identity diagnostic; omit the long full-doc diff.
            lines = [line for line in lines if any(needle in line for needle in ['✔', '✖', 'ℹ', 'does not serve', 'not ok', '# pass', '# fail', 'Error:'])]
        print('\n'.join(lines), flush=True)
        observed.append(result.returncode)
    if args.variant == 'wrong-alias':
        expected = [0, 1, 0, 1]
    elif args.variant == 'wrong-guide':
        expected = [0, 0, 0, 1]
    else:
        expected = [0, 0, 0, 0]
    raise SystemExit(0 if observed == expected else 1)
