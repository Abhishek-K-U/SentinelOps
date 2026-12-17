import json
import threading
from datetime import datetime, timezone
from pathlib import Path


EVENT_LOG_FILE = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "security_events.jsonl"
)

_log_lock = threading.Lock()


def log_security_scan(scan_result, log_file=EVENT_LOG_FILE):
    """Save a completed security scan and its detections as JSON Lines."""

    timestamp = scan_result.get(
        "timestamp",
        datetime.now(timezone.utc).isoformat()
    )

    events = [{
        "event_type": "SCAN_COMPLETED",
        "timestamp": timestamp,
        "scan_status": scan_result.get("scan_status"),
        "scanned_processes": scan_result.get("scanned_processes", 0),
        "detection_count": scan_result.get("detection_count", 0)
    }]

    for detection in scan_result.get("detections", []):
        events.append({
            "event_type": "SECURITY_DETECTION",
            "timestamp": timestamp,
            "pid": detection.get("pid"),
            "process_name": detection.get("process_name", "Unknown"),
            "username": detection.get("username", "Unknown"),
            "executable_path": detection.get("executable_path"),
            "parent_pid": detection.get("parent_pid"),
            "parent_name": detection.get("parent_name", "Unknown"),
            "severity": detection.get("severity", "LOW"),
            "detection_type": detection.get("detection_type"),
            "reason": detection.get("reason"),
            "status": detection.get("status")
        })

    log_file = Path(log_file)
    log_file.parent.mkdir(parents=True, exist_ok=True)

    with _log_lock:
        with log_file.open("a", encoding="utf-8") as file:
            for event in events:
                file.write(json.dumps(event) + "\n")

    return len(events)


def get_security_events(limit=100, log_file=EVENT_LOG_FILE):
    """Return the latest security events."""

    log_file = Path(log_file)

    if not log_file.exists():
        return []

    events = []

    with _log_lock:
        with log_file.open("r", encoding="utf-8") as file:
            for line in file:
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError:
                    continue

    return events[-limit:][::-1]
