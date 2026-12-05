import os
from datetime import datetime, timezone

import psutil


# Process names that may require security investigation.
# A match is an indicator, not proof of malicious activity.
PROCESS_WATCHLIST = {
    "mimikatz": {
        "severity": "HIGH",
        "reason": "Known credential-dumping tool name"
    },
    "nc": {
        "severity": "MEDIUM",
        "reason": "Netcat utility may be used for network connections"
    },
    "ncat": {
        "severity": "MEDIUM",
        "reason": "Ncat utility may be used for network connections"
    },
    "netcat": {
        "severity": "MEDIUM",
        "reason": "Netcat utility may be used for network connections"
    }
}


def normalize_process_name(name):
    """Normalize a process name for cross-platform comparison."""
    if not name:
        return ""

    return os.path.splitext(name.strip().lower())[0]


def scan_security_processes():
    """
    Scan running processes against the security watchlist.

    This function only reports possible indicators.
    It does not terminate or modify any process.
    """
    detections = []
    scanned_processes = 0

    for process in psutil.process_iter(
        ["pid", "name", "username"]
    ):
        try:
            info = process.info
            scanned_processes += 1

            process_name = info.get("name") or "Unknown"
            normalized_name = normalize_process_name(process_name)

            if normalized_name in PROCESS_WATCHLIST:
                watchlist_entry = PROCESS_WATCHLIST[normalized_name]

                detections.append({
                    "pid": info.get("pid"),
                    "process_name": process_name,
                    "username": info.get("username") or "Unknown",
                    "severity": watchlist_entry["severity"],
                    "detection_type": "watchlist_process",
                    "reason": watchlist_entry["reason"],
                    "status": "REVIEW_REQUIRED"
                })

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess
        ):
            continue

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "scan_status": "completed",
        "scanned_processes": scanned_processes,
        "detection_count": len(detections),
        "detections": detections
    }
