"""Exercise the pinned Rayner landing-page generator with a small, local export fixture."""

import argparse
import hashlib
import json
import re
import subprocess
from html import unescape
from pathlib import Path
from tempfile import TemporaryDirectory


FILES = {
    'tools/sync-rayner.mjs': 'bd2f3a7439bf420bd072a57d9086e7be10f261f2',
    'site/index.html': '813c01dbc893a6a855e81d70373e9208677cb7e3',
    'site/projects/rayner.html': '2a608e2a08b0c196334778eb9a9c6596011c2572',
    'site/projects/rayner/catalog.json': 'd35db4cec945316bff6e279a9a8c89f6de0d4061',
}


def copy_inputs(root, checkout):
    for path, expected in FILES.items():
        data = (checkout / path).read_bytes()
        actual = hashlib.sha1(f'blob {len(data)}\0'.encode() + data).hexdigest()
        if actual != expected:
            raise ValueError(f'Input differs from the audited Git blob: {path}')
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_bytes(data)


def run_sync(root):
    subprocess.run(['node', 'tools/sync-rayner.mjs'], cwd=root, check=True,
                   stdout=subprocess.DEVNULL)


def read_projections(page):
    html = page.read_text()
    panel = re.search(r'<dt>Requires</dt><dd>(.*?)</dd>', html).group(1)
    install = html.split('aria-labelledby="install">', 1)[1].split('</section>', 1)[0]
    paragraph = re.search(r'<p class="section-intro">(.*?)</p>', install, re.S).group(1)
    prefix, suffix, _ = paragraph.partition(' Diagrams are captured at build time with ')
    if not suffix:
        raise ValueError('Expected the diagram attribution after the installation requirements')
    return unescape(panel), unescape(prefix)


def observe(label, page, expected):
    panel, install = read_projections(page)
    ok = panel == install == expected
    print(f'{label} (sync exit 0): {"PASS" if ok else "FAIL"}')
    print(f'  catalog: {expected}\n  panel:   {panel}\n  install: {install}')
    return ok


def replay(root, mode):
    page = root / 'site/projects/rayner.html'
    catalog = root / 'site/projects/rayner/catalog.json'
    data = json.loads(catalog.read_text())
    current = data['facts']['requirements']
    if mode == 'pinned':
        run_sync(root)
        return observe('Checked-in page and catalog', page, current)

    # Recreate the legacy HTML accepted by the repository's own gallery test.
    html = page.read_text()
    body, markup = html.split('aria-labelledby="install">', 1)
    markup, count = re.subn(r'<p class="section-intro">.*?</p>',
                            '<p class="section-intro">You need Node 20.</p>',
                            markup, count=1, flags=re.S)
    assert count == 1
    page.write_text(body + 'aria-labelledby="install">' + markup)
    run_sync(root)
    if not observe('Legacy placeholder control', page, current):
        raise ValueError('Control failed to initialize both projections')
    if mode == 'control':
        return True

    # An upstream catalog change, with both exported copies kept consistent.
    new = 'Node 26 or later to write, check and build. Chromium for review.'
    data['facts']['requirements'] = data['product']['requirements'] = new
    catalog.write_text(json.dumps(data))
    run_sync(root)
    return observe('Next export after a consistent first build', page, new)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['control', 'pinned', 'change'])
    parser.add_argument('checkout', type=Path, nargs='?',
                        default=Path(__file__).resolve().parents[3] / 'sources/oshineye-dev')
    args = parser.parse_args()
    with TemporaryDirectory(prefix='oshineye-landing-') as temporary:
        root = Path(temporary)
        copy_inputs(root, args.checkout)
        raise SystemExit(0 if replay(root, args.mode) else 1)
