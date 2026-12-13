# Sahayak Base Station

The command-line base station receives machine-readable telemetry from the gateway ESP32 over USB serial and stores parsed events in SQLite.

## Install

Run these commands from the repository root.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r base_station/requirements.txt
```

## Run with a real serial port

```bash
python3 -m base_station.main --serial-port /dev/ttyUSB0 --baud 115200 --database experiments/raw_logs/sahayak.sqlite
```

The serial receiver waits for the newline that terminates each event, including
when a read times out midway through the line. It discards lines over 4,096 bytes
and resumes at the next line boundary.

## Run with saved or piped input

```bash
printf '%s\n' 'EVENT,t_ms=10,node=2,type=HELLO,origin=2,seq=1,prev=255,next=255,hop=0,ttl=8,rssi=0,snr=0,queue=0,retry=0,state=CONNECTED,outcome=FORWARDED' | python3 -m base_station.main --database /tmp/sahayak-demo.sqlite
```

## Current scope

The base station also includes replay, topology and risk analysis, priority triage, experiment metadata, and report generation. See [software validation](../docs/software_first_status.md) for deterministic scenarios and their evidence limits.
