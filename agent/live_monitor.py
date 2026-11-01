import json
import time
import socket
import platform
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter

import psutil

from agent.monitor import get_system_metrics
from agent.alert_manager import sync_alerts


BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = BASE_DIR / "reports"
ALERT_FILE = REPORT_DIR / "live_monitor_alerts.json"

INTERVAL = 10

CPU_THRESHOLD = 90
MEMORY_THRESHOLD = 90
DISK_THRESHOLD = 95

WATCHLIST = {"mimikatz", "ncat", "netcat"}

# Track active alerts to avoid repeated notifications.
active_alerts = set()

# Authentication log tracking.
AUTH_LOG = Path("/var/log/auth.log")
auth_offset = AUTH_LOG.stat().st_size if AUTH_LOG.exists() else 0
failed_logins = Counter()


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def detect_system_alerts(metrics):
    alerts = []

    checks = [
        ("HIGH_CPU_USAGE", "cpu_percent", CPU_THRESHOLD),
        ("HIGH_MEMORY_USAGE", "memory_percent", MEMORY_THRESHOLD),
        ("HIGH_DISK_USAGE", "disk_percent", DISK_THRESHOLD),
    ]

    for alert_type, metric, threshold in checks:
        value = metrics[metric]

        if value >= threshold:
            alerts.append({
                "type": alert_type,
                "severity": "HIGH",
                "value": value,
                "threshold": threshold,
                "message": f"{metric} reached {value}%"
            })

    return alerts


def detect_suspicious_processes():
    alerts = []

    for process in psutil.process_iter(["pid", "name", "username"]):
        try:
            info = process.info
            name = (info["name"] or "").lower()

            if name in WATCHLIST:
                alerts.append({
                    "type": "SUSPICIOUS_PROCESS",
                    "severity": "MEDIUM",
                    "pid": info["pid"],
                    "process": name,
                    "username": info["username"],
                    "message": f"Process matched watchlist: {name}"
                })

        except (psutil.NoSuchProcess, psutil.AccessDenied,
                psutil.ZombieProcess):
            continue

    return alerts


def detect_failed_logins():
    global auth_offset

    alerts = []

    if not AUTH_LOG.exists():
        return alerts

    try:
        with AUTH_LOG.open("r", encoding="utf-8", errors="replace") as file:
            file.seek(auth_offset)

            for line in file:
                if "Failed password" not in line:
                    continue

                parts = line.split()

                try:
                    ip_index = parts.index("from") + 1
                    source_ip = parts[ip_index]
                    failed_logins[source_ip] += 1
                except (ValueError, IndexError):
                    continue

            auth_offset = file.tell()

    except (PermissionError, OSError):
        return alerts

    for source_ip, count in failed_logins.items():
        if count >= 5:
            alerts.append({
                "type": "REPEATED_FAILED_LOGINS",
                "severity": "HIGH",
                "source_ip": source_ip,
                "attempts": count,
                "threshold": 5,
                "message": f"{count} failed SSH login attempts from {source_ip}"
            })

    return alerts


def save_live_alerts(alerts):
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    report = {
        "project": "SentinelOps",
        "module": "Live Security Monitor",
        "timestamp": timestamp(),
        "alert_count": len(alerts),
        "alerts": alerts
    }

    with ALERT_FILE.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)


def monitor_cycle():
    metrics = get_system_metrics()

    detected = (
        detect_system_alerts(metrics)
        + detect_suspicious_processes()
        + detect_failed_logins()
    )

    current = set()
    new_alerts = []

    for alert in detected:
        # One active alert per event type and source.
        key = (
            alert["type"],
            alert.get("source_ip", ""),
            alert.get("pid", "")
        )

        current.add(key)

        if key not in active_alerts:
            alert["timestamp"] = timestamp()
            new_alerts.append(alert)

    # Allow future alerts when a condition disappears and returns.
    active_alerts.clear()
    active_alerts.update(current)

    save_live_alerts(new_alerts)

    print("\n" + "=" * 55)
    print("          SENTINELOPS LIVE SECURITY MONITOR")
    print("=" * 55)

    print(f"Time       : {metrics['timestamp']}")
    print(f"Hostname   : {socket.gethostname()}")
    print(f"OS         : {platform.system()}")
    print(f"CPU        : {metrics['cpu_percent']}%")
    print(f"Memory     : {metrics['memory_percent']}%")
    print(f"Disk       : {metrics['disk_percent']}%")
    print(f"New alerts : {len(new_alerts)}")

    if new_alerts:
        for alert in new_alerts:
            print(f"\n[{alert['severity']}] {alert['type']}")
            print(alert["message"])

        # Import newly generated alerts into dashboard history.
        sync_alerts()
    else:
        print("Status     : HEALTHY - No new alerts")

    print("=" * 55)


def main():
    print("Starting SentinelOps Live Security Monitor")
    print(f"Monitoring interval: {INTERVAL} seconds")
    print("Press Ctrl+C to stop.")

    try:
        while True:
            try:
                monitor_cycle()
            except Exception as error:
                print(f"[MONITOR ERROR] {error}")

            time.sleep(INTERVAL)

    except KeyboardInterrupt:
        print("\nLive monitoring stopped.")


if __name__ == "__main__":
    main()
