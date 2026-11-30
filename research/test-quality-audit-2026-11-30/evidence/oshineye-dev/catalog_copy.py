"""Exercise the site's own build step on copies of its four pinned input files."""

import argparse
from html.parser import HTMLParser
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


class RenderedCopy(HTMLParser):
    def __init__(self):
        super().__init__()
        self.meta = ''
        self.paragraphs = {}
        self.paragraph = None
        self.next_card = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = attrs.get('class', '').split()
        if tag == 'meta' and attrs.get('name') == 'description':
            self.meta = attrs.get('content', '')
        if tag == 'a' and 'repo-title' in classes:
            self.next_card = attrs.get('href') == '/projects/rayner'
        if tag == 'p' and 'project-lede' in classes:
            self.paragraph = 'lede'
        elif tag == 'p' and 'repo-desc' in classes and self.next_card:
            self.paragraph = 'card'
            self.next_card = False
        if self.paragraph is not None:
            self.paragraphs.setdefault(self.paragraph, '')

    def handle_data(self, data):
        if self.paragraph is not None:
            self.paragraphs[self.paragraph] += data

    def handle_endtag(self, tag):
        if tag == 'p':
            self.paragraph = None


def parse(file):
    parser = RenderedCopy()
    parser.feed(file.read_text())
    parser.close()
    return parser


def main(mode, bun=None):
    inputs = Path(__file__).resolve().parents[3] / 'sources/oshineye-dev'
    files = ['tools/sync-rayner.mjs', 'site/projects/rayner/catalog.json',
             'site/projects/rayner.html', 'site/index.html']
    with TemporaryDirectory() as scratch:
        root = Path(scratch)
        for name in files:
            dst = root / name
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(inputs / name, dst)
        if mode in ('fixture', 'count-mutant'):
            test = 'test/rayner-catalog.test.js'
            (root / 'test').mkdir()
            shutil.copyfile(inputs / test, root / test)
            if mode == 'count-mutant':
                script = root / files[0]
                part = ' || scenes.reduce((n, scene) => n + scene.scenarios, 0) !== totals.scenarios'
                text = script.read_text()
                assert text.count(part) == 1
                script.write_text(text.replace(part, ''))
            if bun is None:
                adapter = Path(__file__).with_name('bun_matchers.mjs').resolve()
                command = ['node', '--import', str(adapter), '--test', '--test-reporter=spec', test]
                runner = 'Node adapter'
            else:
                command = [str(bun.resolve()), 'test', test]
                runner = 'native Bun'
            env = {**os.environ, 'TZ': 'Pacific/Auckland', 'BUN_CONFIG_NO_INSTALL': '1',
                   'BUN_INSTALL_CACHE_DIR': str(root / '.bun-cache')}
            result = subprocess.run(command, cwd=root, timeout=30, env=env)
            print(f'{mode} {runner} test process exit {result.returncode}')
            return result.returncode
        catalog_file = root / files[1]
        catalog = json.loads(catalog_file.read_text())
        landing, index = [root / p for p in files[2:]]
        if mode == 'allowed':
            catalog['product']['summary'] = 'Compare train & bus fares.'
        elif mode == 'fare':
            catalog['product']['summary'] = 'Follow a $1.50 bus fare.'
        elif mode == 'count':
            catalog['totals']['scenarios'] += 1
        elif mode != 'baseline':
            raise SystemExit('Use baseline, allowed, fare or count')
        if mode != 'baseline':
            catalog_file.write_text(json.dumps(catalog))
        originals = [hashlib.sha256(p.read_bytes()).hexdigest() for p in (landing, index)]
        cli = subprocess.run(['node', 'tools/sync-rayner.mjs'], cwd=root, text=True,
                             capture_output=True, timeout=20)
        print(f'{mode} CLI exit {cli.returncode}: {cli.stdout.strip()}')
        if mode == 'count':
            diagnostic = 'Rayner catalog version or counts are inconsistent'
            unchanged = originals == [hashlib.sha256(p.read_bytes()).hexdigest() for p in (landing, index)]
            print(f'Count diagnostic present: {diagnostic in cli.stderr}. Both pages unchanged: {unchanged}.')
            return int(not (cli.returncode != 0 and diagnostic in cli.stderr and unchanged))
        if cli.returncode != 0:
            print(cli.stderr, file=sys.stderr)
            return 2
        published, home = parse(landing), parse(index)
        summary = catalog['product']['summary']
        full = summary + ' ' + catalog['product']['audience']
        comparisons = [('homepage card', home.paragraphs.get('card'), summary),
                       ('metadata', published.meta, full),
                       ('project lede', published.paragraphs.get('lede'), full)]
        for label, actual, expected in comparisons:
            print(f'{label} matches catalog: {actual == expected}')
            if actual != expected:
                print(f'  wanted: {expected!r}\n  got:    {actual!r}')
        return int(any(actual != expected for _, actual, expected in comparisons))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('fixture', 'count-mutant', 'baseline', 'allowed', 'fare', 'count'))
    parser.add_argument('--bun', type=Path, help='Run test modes with this native Bun executable')
    options = parser.parse_args()
    raise SystemExit(main(options.mode, options.bun))
