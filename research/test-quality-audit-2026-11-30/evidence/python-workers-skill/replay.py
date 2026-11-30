"""Replay the frozen Markdown checker on the Quick Start in four independent Git indexes."""
import hashlib
import json
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[3]
NAME = 'python-workers-skill'
SOURCE = ROOT / 'sources' / NAME
TREE = json.loads((ROOT / 'trees' / f'{NAME}.json').read_text())
assert TREE['sha'] == '4248d3ca8de186b010b8638264bd0b6aa4a08aa6' and not TREE['truncated']
BLOBS = {entry['path']: entry['sha'] for entry in TREE['tree'] if entry['type'] == 'blob'}
DOCS = sorted(name for name in BLOBS if name.endswith('.md'))
QUICK_START = 'skills/python-workers/references/python-workers/README.md'
CHECKER = 'scripts/check_code_blocks.py'
INSTALL_CHECKER = 'scripts/check_install_boundary.py'


def copy_inputs(directory):
    for path in [*DOCS, CHECKER, INSTALL_CHECKER, 'package.json', '.claude-plugin/marketplace.json']:
        data = (SOURCE / path).read_bytes()
        digest = hashlib.sha1(f'blob {len(data)}\0'.encode() + data).hexdigest()
        assert digest == BLOBS[path], path
        output = directory / path
        output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SOURCE / path, output)
    subprocess.run(['git', 'init', '--quiet'], cwd=directory, check=True)
    subprocess.run(['git', 'add', '--', *DOCS], cwd=directory, check=True)


def markdown_blocks(node, in_quote=False):
    if isinstance(node, list):
        for child in node:
            yield from markdown_blocks(child, in_quote)
    if isinstance(node, dict):
        tag = node.get('t')
        if tag == 'CodeBlock':
            attrs, code = node['c']
            yield in_quote, attrs[1], code
        else:
            yield from markdown_blocks(node.get('c'), in_quote or tag == 'BlockQuote')


def rendered_blocks(directory, path):
    document = subprocess.check_output(['pandoc', '--from=gfm', '--to=json', path], cwd=directory, text=True)
    return list(markdown_blocks(json.loads(document)['blocks']))


def run_native(directory, script):
    result = subprocess.run(['python3', script], cwd=directory, text=True, capture_output=True)
    print(f'$ python3 {script}\n{result.stdout}{result.stderr}exit {result.returncode}')
    return result.returncode


def run_case(case):
    with TemporaryDirectory(prefix='python-workers-doc-audit-') as scratch:
        directory = Path(scratch)
        copy_inputs(directory)
        sample = directory / QUICK_START
        source = sample.read_text()
        lines = source.splitlines(keepends=True)
        start, stop = 32, 40
        block = lines[start:stop]
        assert block[0] == '```python\n' and block[-1] == '```\n'
        method = '    async def fetch(self, request):\n'
        assert block.count(method) == 1
        broken = case.endswith('fault')
        quoted = case.startswith('quoted')
        if broken:
            block[block.index(method)] = method.replace(':', '')
        if quoted:
            block = ['> ' + line if line.strip() else '>\n' for line in block]
        if broken or quoted:
            sample.write_text(''.join(lines[:start] + block + lines[stop:]))

        print(f'\n=== {case} ===')
        print(f'$ pandoc --from=gfm --to=json {QUICK_START}')
        (in_quote, rendered_code), = [(q, code) for q, langs, code in rendered_blocks(directory, QUICK_START)
                                     if 'python' in langs and 'Hello from Python Worker!' in code]
        assert in_quote == quoted
        print(f'Quick Start: 1 Python CodeBlock, inside BlockQuote={in_quote}; Pandoc exit 0')
        try:
            compile(rendered_code, QUICK_START, 'exec')
        except SyntaxError as error:
            assert broken
            print(f'CPython compiling the rendered block: {error.msg} at snippet line {error.lineno}')
        else:
            assert not broken
            print('CPython compiling the rendered block: valid')
        if case == 'baseline':
            counts = Counter()
            quoted_blocks = 0
            for path in DOCS:
                for in_quote, languages, _ in rendered_blocks(directory, path):
                    counts[languages[0] if languages else '(untagged)'] += 1
                    quoted_blocks += in_quote
            print(f'Independent GFM baseline: {sum(counts.values())} code blocks; '
                  f'{counts["python"]} Python; {quoted_blocks} in blockquotes')
            assert run_native(directory, INSTALL_CHECKER) == 0
        actual = run_native(directory, CHECKER)
        if case == 'baseline':
            assert actual == 0


if __name__ == '__main__':
    print(subprocess.check_output(['python3', '--version'], text=True).strip())
    print(subprocess.check_output(['pandoc', '--version'], text=True).splitlines()[0])
    print(subprocess.check_output(['git', '--version'], text=True).strip())
    print(f'{len(DOCS)} tracked Markdown files in each temporary index')
    for name in sys.argv[1:] or ['baseline', 'unquoted-fault', 'quoted-allowed', 'quoted-fault']:
        if name not in {'baseline', 'unquoted-fault', 'quoted-allowed', 'quoted-fault'}:
            raise SystemExit(f'Unknown case {name}')
        run_case(name)
