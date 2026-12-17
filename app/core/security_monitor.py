import ntpath
import platform
import posixpath
from datetime import datetime, timezone

import psutil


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

    import os
    return os.path.splitext(name.strip().lower())[0]


def is_suspicious_executable_path(executable_path, operating_system=None):
    """
    Check whether an executable is running from a temporary directory.

    A match is an investigation indicator, not proof of malicious activity.
    """
    if not executable_path:
        return False

    operating_system = operating_system or platform.system()

    if operating_system == "Windows":
        normalized_path = ntpath.normcase(
            ntpath.normpath(executable_path)
        )
        path_parts = normalized_path.replace("/", "\\").split("\\")

        return any(part in ("temp", "tmp") for part in path_parts)

    normalized_path = posixpath.normpath(executable_path)
    suspicious_directories = ("/tmp", "/var/tmp", "/dev/shm")

    return any(
        normalized_path == directory
        or normalized_path.startswith(directory + "/")
        for directory in suspicious_directories
    )


def scan_security_processes():
    """
    Scan running processes for watchlist names and suspicious paths.

    Parent-process information is included for investigation.
    This function does not terminate or modify any process.
    """
    detections = []
    process_records = []
    process_name_by_pid = {}

    # First collect process information so parent names can be resolved.
    for process in psutil.process_iter(
        ["pid", "name", "username", "exe", "ppid"]
    ):
        try:
            info = process.info
            process_records.append(info)

            pid = info.get("pid")
            process_name_by_pid[pid] = info.get("name") or "Unknown"

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess
        ):
            continue

    # Then inspect the collected processes.
    for info in process_records:
        process_name = info.get("name") or "Unknown"
        username = info.get("username") or "Unknown"
        executable_path = info.get("exe")
        parent_pid = info.get("ppid")
        parent_name = process_name_by_pid.get(parent_pid, "Unknown")

        normalized_name = normalize_process_name(process_name)

        process_context = {
            "pid": info.get("pid"),
            "process_name": process_name,
            "username": username,
            "executable_path": executable_path,
            "parent_pid": parent_pid,
            "parent_name": parent_name
        }

        # Detection 1: Process name watchlist.
        if normalized_name in PROCESS_WATCHLIST:
            watchlist_entry = PROCESS_WATCHLIST[normalized_name]

            detections.append({
                **process_context,
                "severity": watchlist_entry["severity"],
                "detection_type": "watchlist_process",
                "reason": watchlist_entry["reason"],
                "status": "REVIEW_REQUIRED"
            })

        # Detection 2: Executable running from a temporary directory.
        if is_suspicious_executable_path(executable_path):
            detections.append({
                **process_context,
                "severity": "MEDIUM",
                "detection_type": "suspicious_executable_path",
                "reason": (
                    "Executable is running from a temporary directory"
                ),
                "status": "REVIEW_REQUIRED"
            })

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "scan_status": "completed",
        "scanned_processes": len(process_records),
        "detection_count": len(detections),
        "detections": detections
    }
