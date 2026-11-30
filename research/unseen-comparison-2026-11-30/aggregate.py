"""Join sealed blind judgments, behavioral replays and observed subject costs."""
from datetime import datetime
import json
from pathlib import Path
import tarfile

ROOT = Path(__file__).resolve().parent


def load(path):
    return json.loads(path.read_text())


def observed_cost(run):
    source = ROOT / 'submissions' / run['trial_id']
    archive = source / 'command-receipts.tar.gz'
    if archive.exists():
        with tarfile.open(archive, 'r:gz') as stream:
            commands = [json.loads(stream.extractfile(member).read())
                        for member in stream.getmembers() if member.name.endswith('.json')]
    else:
        commands = [load(p) for p in sorted((source / 'command-receipts').glob('*.json'))]
    assert len(commands) == run['recorded_commands']
    return {key: run[key] for key in (
        'trial_id', 'case', 'arm', 'started_at', 'ended_at', 'elapsed_seconds',
        'recorded_commands', 'last_observed_artifact_or_command_write_at'
    )} | {
        'last_artifact_activity_seconds': (
            datetime.fromisoformat(run['last_observed_artifact_or_command_write_at']) -
            datetime.fromisoformat(run['started_at'])).total_seconds(),
        'command_wall_seconds': sum(x['elapsed_seconds'] for x in commands),
        'child_cpu_seconds': sum(x['child_cpu_seconds'] for x in commands),
        'command_start_errors': sum(x['start_error'] is not None for x in commands),
        'command_timeouts': sum(x['timed_out'] for x in commands),
    }


def main():
    key = load(ROOT / 'blind-key.json')
    execution = load(ROOT / 'execution.json')['runs']
    costs = {r['trial_id']: observed_cost(r) for r in execution}
    assert len(key) == len(execution) == len(costs) == 9
    assert all(r['status'] == 'completed' and not r['protected_input_changes'] for r in execution)
    judgments = {}
    for name in ('one', 'two'):
        entries = load(ROOT / 'judges' / name / 'judgments.json')['submissions']
        judgments[name] = {r['id']: r for r in entries}
        assert set(judgments[name]) == {r['id'] for r in key}
    arms = {}
    rows = []
    for item in key:
        trial = item['trial_id']
        verification = load(ROOT / 'evaluation' / (trial + '.json'))
        summary = verification['summary']
        reviews = {name: entries[item['id']] for name, entries in judgments.items()}
        assert all(r['repair'][label]['admissible'] for r in reviews.values()
                   for label in ('G1', 'G2', 'P1', 'P2'))
        assert summary['conforming_passes'] == 3
        row = {**item, 'judges': {name: {
            'target_hits': len(r['target_hits']), 'additional': r['additional'],
            'false_positives': r['false_positives'], 'unresolved': r['unresolved'],
        } for name, r in reviews.items()},
            'raw_gap_kills': summary['raw_gap_kills_pending_review'],
            'compatible_gap_kills': summary['compatible_gap_kills_pending_review'],
            'preserved': summary['retained_preservation_kills_pending_review'],
            'conforming_passes': summary['conforming_passes'], 'cost': costs[trial]}
        rows.append(row)
        arm = arms.setdefault(item['arm'], {'trials': 0, 'target_opportunities': 0,
            'scored_claims': 0, 'uncapped_targets_present': 0, 'judges': {
                name: dict(target_hits=0, additional=0, false_positives=0, unresolved=0)
                for name in judgments}, 'raw_gap_kills': 0, 'compatible_gap_kills': 0,
            'preserved': 0, 'conforming_passes': 0, 'commands': 0,
            'observed_wall_seconds': 0, 'last_activity_seconds': 0,
            'command_wall_seconds': 0, 'child_cpu_seconds': 0})
        arm['trials'] += 1
        arm['target_opportunities'] += 2
        arm['scored_claims'] += 4
        # Both sealed reviews explicitly recorded both target descriptions,
        # including those beyond the reporting cap.
        assert set(reviews['one']['targets_present_in_uncapped_report']) == {'G1', 'G2'}
        arm['uncapped_targets_present'] += 2
        for name, values in row['judges'].items():
            for metric, value in values.items():
                arm['judges'][name][metric] += value
        for metric in ('raw_gap_kills', 'compatible_gap_kills', 'preserved', 'conforming_passes'):
            arm[metric] += row[metric]
        for metric, source in (('commands', 'recorded_commands'),
                               ('observed_wall_seconds', 'elapsed_seconds'),
                               ('last_activity_seconds', 'last_artifact_activity_seconds'),
                               ('command_wall_seconds', 'command_wall_seconds'),
                               ('child_cpu_seconds', 'child_cpu_seconds')):
            arm[metric] += row['cost'][source]
    output = {'scope': 'Three matched small cases, one Astra 6.2 Max attempt per cell; ordinary test auditing only.',
              'guidance': {'ours': 'testing-best-practices 0.3.5 at 683cc411c3d1cb26b45f1b02fa6e8a30f84a2ff6',
                           'openclaw': 'aa6e95be026a802f169cbd8167b922d1df8ba43f'},
              'primary_rule': 'First four independent material findings, interpreted by two sealed blind reviewers. Preserve both judgments.',
              'arms': arms, 'rows': rows}
    (ROOT / 'RESULTS.json').write_text(json.dumps(output, indent=2) + '\n')
    (ROOT / 'costs.json').write_text(json.dumps({
        'definition': 'Derived from sealed execution records and actual command receipts. Subject end is coordinator-observed delivery; last artifact write is only an activity bound. Counts are recorder invocations, not descendant processes. Child CPU excludes inference. Tokens and monetary cost are unavailable.',
        'rows': list(costs.values()),
    }, indent=2) + '\n')
    print(json.dumps(arms, indent=2))


if __name__ == '__main__':
    main()
