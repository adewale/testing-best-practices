"""Measure the opaque CTA button in the worked example. Apply Hallmark's prose separately."""

import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic, sleep
from urllib.request import urlopen

from playwright.sync_api import sync_playwright


PAGE = 'site/_tests/verbs/audit/input.html'
URL = 'http://127.0.0.1:4173/_tests/verbs/audit/input.html'
CASES = {
    'pinned': {},
    'large': {'fontSize': '14pt'},
    'smaller': {'fontSize': '18.5px'},
    'darker': {'color': '#555'},
    'small': {'fontSize': '17px'},
}


@contextmanager
def serve_fixture(source):
    with TemporaryDirectory(prefix='hallmark-contrast-') as directory:
        scratch = Path(directory)
        (scratch / PAGE).parent.mkdir(parents=True)
        for name in ['package.json', PAGE]:
            shutil.copyfile(source / name, scratch / name)
        fixture = (scratch / PAGE).read_bytes()
        command = ['npm', 'run', 'serve', '--', '--bind', '127.0.0.1']
        with subprocess.Popen(command, cwd=scratch, start_new_session=True,
                              env={**os.environ, 'NPM_CONFIG_UPDATE_NOTIFIER': 'false'},
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) as server:
            try:
                deadline = monotonic() + 8
                while True:
                    if server.poll() is not None:
                        raise RuntimeError('npm run serve exited during startup')
                    try:
                        with urlopen(URL, timeout=1) as response:
                            if response.read() != fixture:
                                raise ValueError('served example differs from the selected blob')
                        break
                    except OSError:
                        if monotonic() >= deadline:
                            raise
                        sleep(.05)
                yield fixture
            finally:
                if server.poll() is None:
                    os.killpg(server.pid, signal.SIGTERM)


def luminance(color):
    match = re.fullmatch(r'rgb\((\d+), (\d+), (\d+)\)', color)
    if not match:
        raise ValueError(f'Expected opaque sRGB in this example, got {color}')
    srgb = [int(channel) / 255 for channel in match.groups()]
    linear = [value / 12.92 if value <= .04045 else ((value + .055) / 1.055) ** 2.4
              for value in srgb]
    return sum(weight * value for weight, value in zip((.2126, .7152, .0722), linear))


def measure(page, changes):
    page.goto(URL)
    button = page.get_by_role('button', name='Start your free trial')
    button.scroll_into_view_if_needed()
    values = button.evaluate('''async (button, changes) => {
        Object.assign(button.style, changes);
        // The fixture transitions all properties for 300 ms. Observe the settled state.
        getComputedStyle(button).fontSize;
        await Promise.all(button.getAnimations().map(animation => animation.finished));
        const style = getComputedStyle(button);
        return {size: style.fontSize, weight: style.fontWeight, text: style.color,
                background: style.backgroundColor, backgroundImage: style.backgroundImage};
    }''', changes)
    if values['backgroundImage'] != 'none':
        raise ValueError('Expected the button itself to have an opaque, unlayered fill')
    low, high = sorted(luminance(values[key]) for key in ['text', 'background'])
    values['wcag_ratio'] = (high + .05) / (low + .05)
    return values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--case', choices=CASES)
    args = parser.parse_args()
    selection = [args.case] if args.case else CASES
    with serve_fixture(args.source) as fixture, sync_playwright() as p:
        browser = p.chromium.launch(executable_path='/usr/bin/chromium',
                                    args=['--disable-background-networking'])
        context = browser.new_context(viewport={'width': 1024, 'height': 768})
        context.route('**/*', lambda route: route.continue_() if route.request.url == URL else route.abort())
        page = context.new_page()
        results = {case: measure(page, CASES[case]) for case in selection}
        page.goto(URL)
        structure = page.locator('body').evaluate('''body => ({
            sections: [...body.querySelectorAll(':scope > section, :scope > footer')]
                .map(node => node.className || node.tagName.toLowerCase()),
            hero_alignment: getComputedStyle(body.querySelector('.hero')).textAlign,
            feature_columns: getComputedStyle(body.querySelector('.features')).gridTemplateColumns,
            feature_cards: body.querySelectorAll('.features > .feature-card').length
        })''')
        print(json.dumps({'browser': browser.version, 'fixture': PAGE,
                          'fixture_sha256': hashlib.sha256(fixture).hexdigest(),
                          'measurements': results, 'pinned_structure': structure}, indent=2))
        browser.close()


if __name__ == '__main__':
    main()
