import json
from pathlib import Path
from simulation.export_showcase import export


def test_fixture_is_exact_deterministic_output_and_routes_exist():
    actual = json.loads(json.dumps(export()))
    saved = json.loads(Path('docs/lab/trace.json').read_text())
    actual.pop('source_revision');saved.pop('source_revision')
    assert actual == saved
    assert actual['nodes'] == [1,2,3,4,5]
    edges = {frozenset((link['source'],link['destination'])) for link in actual['links']}
    for run in actual['runs'].values():
        assert len(run['selected_path']) == len(set(run['selected_path']))
        assert all(frozenset(pair) in edges for pair in zip(run['selected_path'],run['selected_path'][1:]))
    assert actual['runs']['normal']['delivered']
    assert not actual['runs']['disrupted']['delivered']
    assert actual['failed_node'] not in actual['runs']['recomputed']['selected_path']
