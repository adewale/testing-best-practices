"""Exercise the repository's install checks in independent copies of the selected files."""

import hashlib
import json
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


SOURCE = Path(sys.argv[1]).resolve()
SKILL = 'skills/guardrails/SKILL.md'
FILES = (
    'package.json', '.claude-plugin/marketplace.json', 'scripts/check_install_boundary.py',
    'tests/test_install_boundary.py', SKILL, 'skills/guardrails/references/language-defaults.md',
    'skills/guardrails/references/tool-building.md',
    'skills/guardrails/assets/notation-templates/reproduction-script.sh',
)
CHECKER = ['python3', '-B', 'scripts/check_install_boundary.py']
TESTS = ['python3', '-B', '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_install_boundary.py', '-v']


def run(root, command):
    result = subprocess.run(command, cwd=root, capture_output=True, text=True, timeout=30)
    return {'command': command, 'exit': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr}


def observe(label, entry=SKILL, remove_document=False, run_suite=False):
    with tempfile.TemporaryDirectory(prefix='guardrails-package-entry-') as temporary:
        root = Path(temporary)
        for name in FILES:
            destination = root / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(SOURCE / name, destination)
        if entry != SKILL:
            manifest = root / 'package.json'
            content = manifest.read_bytes()
            old = f'"entry": "{SKILL}"'.encode()
            new = f'"entry": "{entry}"'.encode()
            if content.count(old) != 1:
                raise ValueError('Expected one entry declaration in the original manifest')
            manifest.write_bytes(content.replace(old, new))
        if remove_document:
            (root / SKILL).unlink()

        declared = json.loads((root / 'package.json').read_text())['skill']['entry']
        try:
            contents = (root / declared).read_bytes()
        except FileNotFoundError as error:
            document = {'entry': declared, 'read': type(error).__name__}
        else:
            oid = hashlib.sha1(f'blob {len(contents)}\0'.encode() + contents).hexdigest()
            document = {'entry': declared, 'read': 'ok', 'git_blob': oid}
        observation = {'case': label, 'declared_document': document, 'checker': run(root, CHECKER)}
        if run_suite:
            observation['focused_suite'] = run(root, TESTS)
        return observation


if __name__ == '__main__':
    observations = [
        observe('pinned', run_suite=True),
        observe('filename-typo', 'skills/guardrails/SKILLS.md', run_suite=True),
        observe('equivalent-dot-path', './' + SKILL),
        observe('missing-canonical-document', remove_document=True),
    ]
    print(json.dumps({'python': platform.python_version(), 'observations': observations}, indent=2))
