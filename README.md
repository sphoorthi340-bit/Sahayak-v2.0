# Sahayak v2.0

[Explore the routing trace](https://sphoorthi340-bit.github.io/Tech-Portfolio-Website/demos/mesh/) · [How it works](https://sphoorthi340-bit.github.io/Tech-Portfolio-Website/projects/mesh/)

Repository owner: [S Shashank Sphoorthi](https://github.com/sphoorthi340-bit).

**Sahayak** is an adaptive, failure-aware LoRa mesh network for disaster-response communication in rural mountain and plains terrain.

The project uses ESP32 field nodes and 868 MHz-class LoRa radios to prototype infrastructure-independent emergency messaging through multi-hop forwarding. It includes firmware, a Python base station, and deterministic scenarios for comparing routing, failure recovery, and queue behavior.

## Interactive routing lab

Replay a deterministic software report, fail the selected relay, then explicitly recompute the topology. The lab uses the actual public Python runner; it does not claim measured RF recovery or physical acknowledgment events.

![Deterministic software route replay captured from the working build](docs/lab/walkthrough.gif)

Static fallback: ![Actual routing lab preview](docs/lab/preview-1440.png)

Run `python -m simulation.export_showcase` to regenerate `docs/lab/trace.json`, then `python -m http.server --directory docs/lab 3000`. The fixture includes the source base SHA and exact simulator hash. Five scenario nodes are visible; no hidden relays are added. Fifty Python checks include fixture equality, node identities, real link order and terminal outcomes. Existing forwarding tests cover duplicate handling separately from this simulator.

```mermaid
flowchart LR
  Scenario[Versioned public scenario] --> Runner[Python mesh simulator]
  Runner --> Fixture[Seeded link attempts and outcome]
  Fixture --> Replay[Browser replay and text log]
  Firmware[ESP32 LoRa firmware] -. separate physical validation .-> Radio[Hardware evidence required]
```

| Version / mode | Radio and board | Topology and evidence |
|---|---|---|
| Public firmware | ESP32, 868 MHz-class LoRa per public docs | See firmware and hardware notes; not a measured deployment |
| Routing lab | Software only; no radio | Five-node `routing_comparison.json`, seed 42; source revision/hash in fixture |
| Separately reported college build | 433.92 MHz; configuration not verified here | Not represented by this animation |

The score weights signal quality, hop count and queue load. Reliability and latency in this runner are assumptions. The failed-node run reports failure; the alternative path requires an explicit topology rerun. No automatic route recovery time is claimed. See [trace exporter](simulation/export_showcase.py), [runner](simulation/mesh_simulator.py) and [regression test](tests/simulation/test_showcase.py).

### Static deployment

The existing portfolio GitHub Pages site will distribute a copy of `docs/lab` under its demo catalogue; repository-level Pages configuration is unavailable to the current integration. Public repositories are eligible for free Pages; no paid services, secrets or keepalive traffic are used. The fixture is generated locally and checked before merge. Roll back by reverting this task's commit and republishing the portfolio artifact. Desktop and emulated-phone captures are included; no physical-phone validation is claimed.

## Current research direction

The core research direction is:

> Explainable multi-metric routing and proactive connectivity-risk assessment for a real ESP32–LoRa mesh under controlled traffic and node-failure conditions.

The proposed routing score combines signal quality, hop count, and queue load. The system will be compared against bounded flooding and RSSI-only routing using packet delivery ratio, latency, retries, route-recovery time, queue behavior, and energy measurements.

## Repository structure

```text
firmware/       ESP32 field-node firmware and shared protocol code
base_station/   Python gateway, parser, logger, topology, and analysis tools
experiments/    Reproducible scenarios and collected results
docs/           Protocol, pin map, test plan, and design decisions
hardware/       Hardware notes, wiring references, and node-build information
```

## Development status

The firmware implements neighbor discovery, multi-metric next-hop selection, bounded forwarding queues, duplicate suppression, and hop-by-hop acknowledgments. The base station can capture or replay structured telemetry, store events in SQLite, and compute experiment metrics. Controlled software runs cover failure-risk and priority handling. Field coverage, energy use, and route recovery on physical radios need measured validation.

## Initial node roles

| Node role | Example ID | Responsibility |
|---|---:|---|
| Base station | 1 | Receives reports, sends acknowledgments, and later runs topology/risk logic |
| Relay node | 2–3 | Forwards packets between field nodes and the base |
| Field node | 4–6 | Generates emergency reports and sends status messages |
| Human-relay node | 7 | Supports manual corroboration and operator acknowledgment |
| Spare/test node | 8 | Used for debugging and failure experiments |

## Important engineering rules

1. Every packet must contain an origin ID and sequence number.
2. Every forwarded packet must have a TTL and duplicate-suppression mechanism.
3. Every dropped packet must have a recorded reason.
4. Every route must expire after a defined time.
5. Every experiment must record firmware version and radio configuration.
6. Radio frequency, antenna, and power settings must be confirmed for the exact hardware before outdoor testing.
7. Do not call the system machine-learning-based unless a trained and evaluated model is actually implemented.
8. Do not call graph redundancy recomputation physical node-lifetime prediction; use proactive connectivity-risk assessment unless a forecasting model is added.

## Getting started

From the repository root, create a Python environment and run the software suite:

```sh
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install -r base_station/requirements.txt pytest
python -m pytest -q
```

To generate a routing comparison from a versioned scenario:

```sh
python -m simulation.run_comparison experiments/scenarios/routing_comparison.json \
  --output experiments/processed_results/routing_comparison.csv
```

See the [firmware build guide](firmware/README.md) for the PlatformIO build,
and the [base-station guide](base_station/README.md) for serial and replay commands.

Read these files first:

- [`docs/protocol.md`](docs/protocol.md)
- [`docs/neighbor_discovery.md`](docs/neighbor_discovery.md)
- [`docs/dynamic_routing.md`](docs/dynamic_routing.md)
- [`docs/reliability.md`](docs/reliability.md)
- [`docs/human_relay.md`](docs/human_relay.md)
- [`docs/priority_experiments.md`](docs/priority_experiments.md)
- [`docs/progress_and_hardware_report.md`](docs/progress_and_hardware_report.md)
- [`docs/pin_map.md`](docs/pin_map.md)
- [`docs/test_plan.md`](docs/test_plan.md)
- [`docs/decisions.md`](docs/decisions.md)
- [`hardware/README.md`](hardware/README.md)
- [`hardware/bom.md`](hardware/bom.md)
- [`hardware/bringup_checklist.md`](hardware/bringup_checklist.md)
- [`base_station/README.md`](base_station/README.md)
- `base_station/data_quality.py`
- `base_station/experiment_runner.py`
- `base_station/report_generator.py`
- `base_station/commands.py`
- [`docs/software_first_status.md`](docs/software_first_status.md)
- [`docs/software_only_plan.md`](docs/software_only_plan.md)
- [`tests/README.md`](tests/README.md)
- [`tests/hardware/two_node_pair_test.md`](tests/hardware/two_node_pair_test.md)
