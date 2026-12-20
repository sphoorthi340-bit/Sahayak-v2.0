"""Export real deterministic software results; never radio measurements."""
import json
import hashlib
import subprocess
from dataclasses import asdict, replace
from pathlib import Path
from simulation.run_comparison import load_scenario
from simulation.mesh_simulator import MeshModel, Strategy, run_simulation
ROOT = Path(__file__).resolve().parents[1]

def export():
    model, config = load_scenario(ROOT / 'experiments/scenarios/routing_comparison.json')
    config = replace(config, packet_count=1)
    healthy = run_simulation(model, Strategy.ADAPTIVE, config)[0]
    failed = healthy.selected_path[1]
    disrupted = run_simulation(model, Strategy.ADAPTIVE, replace(config, failure_nodes={failed}))[0]
    reduced = MeshModel([link for link in model.links if failed not in (link.source, link.destination)])
    rerun = run_simulation(reduced, Strategy.ADAPTIVE, config)[0]
    return dict(source_revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
                command='python -m simulation.export_showcase', source=5, destination=1,
                simulator_sha256=hashlib.sha256((ROOT/'simulation/mesh_simulator.py').read_bytes()).hexdigest(),
                nodes=sorted(model.graph.nodes), links=[asdict(link) for link in model.links],
                failed_node=failed, runs={'normal':asdict(healthy),'disrupted':asdict(disrupted),'recomputed':asdict(rerun)})

if __name__ == '__main__':
    (ROOT / 'docs/lab/trace.json').write_text(json.dumps(export(),indent=2)+'\n')
