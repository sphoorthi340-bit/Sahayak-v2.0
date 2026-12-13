from pathlib import Path
from unittest.mock import patch

from base_station.logger import EventLogger
from base_station.main import MAX_SERIAL_LINE_BYTES, lines_from_serial, run
from base_station.packet_parser import parse_event


SAMPLE = (
    "EVENT,t_ms=12345,node=3,type=REPORT,origin=5,seq=1042,"
    "prev=5,next=1,hop=1,ttl=7,rssi=-94,snr=7.1,queue=0,retry=0,"
    "state=FORWARDED,outcome=QUEUED"
)


def test_parse_event():
    event = parse_event(SAMPLE)
    assert event is not None
    assert event.node == 3
    assert event.origin == 5
    assert event.sequence == 1042
    assert event.rssi == -94
    assert event.snr == 7.1
    assert event.outcome == "QUEUED"


def test_non_event_is_ignored():
    assert parse_event("Sahayak v2.0 firmware booting") is None


def test_missing_numeric_values_are_not_guessed():
    event = parse_event("EVENT,type=STATUS,node=2,snr=bad")
    assert event is not None
    assert event.node == 2
    assert event.snr is None
    assert event.sequence is None


def test_logger_persists_event(tmp_path: Path):
    database = tmp_path / "events.sqlite"
    logger = EventLogger(database)
    event = parse_event(SAMPLE)
    assert event is not None
    logger.log(event, scenario_id="smoke-001", firmware_version="0.1.0")
    assert logger.count() == 1
    logger.close()

    reopened = EventLogger(database)
    assert reopened.count() == 1
    reopened.close()


def test_serial_receiver_logs_a_line_split_by_timeouts(tmp_path: Path):
    sample = (SAMPLE + "\r\n").encode()
    with patch("serial.Serial") as serial:
        connection = serial.return_value.__enter__.return_value
        connection.read_until.side_effect = [sample[:18], b"", sample[18:]]
        lines = lines_from_serial("fake", 115200)
        logger = EventLogger(tmp_path / "serial.sqlite")
        try:
            assert run([next(lines)], logger) == 1
            assert logger.count() == 1
        finally:
            lines.close()
            logger.close()


def test_serial_receiver_resumes_after_an_oversized_line():
    valid = b"EVENT,type=STATUS,node=2\n"
    with patch("serial.Serial") as serial:
        connection = serial.return_value.__enter__.return_value
        connection.read_until.side_effect = [
            b"x" * MAX_SERIAL_LINE_BYTES, b"remaining bytes\n", valid,
        ]
        lines = lines_from_serial("fake", 115200)
        try:
            assert next(lines) == valid.decode()
        finally:
            lines.close()
