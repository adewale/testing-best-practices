"""Verify frozen study bytes; does not execute candidate tests or extract archives."""
import hashlib
import json
from pathlib import Path
import tarfile

ROOT = Path(__file__).resolve().parent


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def manifest(directory, name='SHA256SUMS'):
    for line in (directory / name).read_text().splitlines():
        expected, relative = line.split(maxsplit=1)
        path = directory / relative.strip().lstrip('*')
        assert path.is_relative_to(directory) and path.is_file()
        assert digest(path.read_bytes()) == expected, str(path)


def main():
    manifest(ROOT / 'core')
    for name in ('one', 'two'):
        manifest(ROOT / 'judges' / name)
    manifest(ROOT / 'judges/one', 'CLARIFICATION.SHA256SUMS')
    assert digest((ROOT / 'FREEZE.json').read_bytes()) == '484ad262a405002448d72d73340b29ebaf0fd8dcf8d3b7c231a3c3862dd12281'
    inputs = json.loads((ROOT / 'blind-input-hashes.json').read_text())
    for name, expected in inputs.items():
        assert digest((ROOT / 'blind-review' / name).read_bytes()) == expected, name
    guidance = json.loads((ROOT / 'guidance-manifest.json').read_text())
    for item in guidance['files']:
        path = ROOT / 'guidance' / item['arm'] / item['path']
        assert digest(path.read_bytes()) == item['sha256'], str(path)
    archives = json.loads((ROOT / 'command-archives.json').read_text())
    for run in json.loads((ROOT / 'execution.json').read_text())['runs']:
        target = ROOT / 'submissions' / run['trial_id']
        archive = target / 'command-receipts.tar.gz'
        assert digest(archive.read_bytes()) == archives[run['trial_id']]['sha256']
        with tarfile.open(archive, 'r:gz') as stream:
            members = {member.name: member for member in stream.getmembers()}
            assert all(member.isfile() for member in members.values())
            for name, expected in run['artifact_sha256'].items():
                raw = stream.extractfile(members[name]).read() if name.startswith('command-receipts/') else (target / name).read_bytes()
                assert digest(raw) == expected, (run['trial_id'], name)
    print('OK: frozen core, treatments, blind inputs, sealed judgments and nine submissions/command archives match their recorded hashes')


if __name__ == '__main__':
    main()
