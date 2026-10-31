import json
import os
import psutil

from datetime import datetime, timezone
from pathlib import Path


# SentinelOps project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Output directory for security alerts
OUTPUT_DIR = BASE_DIR / "reports"
ALERT_FILE = OUTPUT_DIR / "security_alerts.json"

# Detection thresholds
CPU_THRESHOLD = 80.0
MEMORY_THRESHOLD = 20.0

# Configurable watchlist.
# These names are indicators for investigation, not proof of malware.
WATCHLIST = {
    "mimikatz",
    "nc",
    "ncat",
    "netcat",
}


def detect_processes():
    alerts = []

    for process in psutil.process_iter(
        ["pid", "name", "username", "cpu_percent", "memory_percent"]
    ):
        try:
            info = process.info

            pid = info.get("pid")
            name = info.get("name") or "unknown"
            username = info.get("username") or "unknown"

            cpu = info.get("cpu_percent") or 0.0
            memory = info.get("memory_percent") or 0.0

            reasons = []
            severity = "LOW"

            # Rule 1: Process name matches the watchlist
            if name.lower() in WATCHLIST:
                reasons.append("Process name matches security watchlist")
                severity = "MEDIUM"

            # Rule 2: High CPU consumption
            if cpu >= CPU_THRESHOLD:
                reasons.append("Unusually high CPU consumption")
                severity = "HIGH"

            # Rule 3: High memory consumption
            if memory >= MEMORY_THRESHOLD:
                reasons.append("High memory consumption")
                if severity == "LOW":
                    severity = "MEDIUM"

            # Generate an alert only if a rule matches
            if reasons:
                alerts.append({
                    "timestamp": datetime.now(
                        timezone.utc
                    ).isoformat(),
                    "pid": pid,
                    "process_name": name,
                    "username": username,
                    "cpu_percent": round(cpu, 2),
                    "memory_percent": round(memory, 2),
                    "severity": severity,
                    "reasons": reasons,
                    "status": "NEEDS_INVESTIGATION",
                })

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess,
        ):
            # Processes can exit while being inspected.
            continue

    return alerts


def save_alerts(alerts):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    report = {
        "project": "SentinelOps",
        "module": "Security Event Detector",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "alert_count": len(alerts),
        "alerts": alerts,
    }

    with ALERT_FILE.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    return report


def main():
    alerts = detect_processes()
    report = save_alerts(alerts)

    print("=" * 45)
    print("       SENTINELOPS SECURITY DETECTOR")
    print("=" * 45)

    print(f"Alerts generated: {report['alert_count']}")
    print(f"Report saved to: {ALERT_FILE}")

    if not alerts:
        print("\nNo configured security indicators detected.")

    for alert in alerts:
        print("\n[SECURITY ALERT]")
        print(f"Severity : {alert['severity']}")
        print(f"Process  : {alert['process_name']}")
        print(f"PID      : {alert['pid']}")
        print(f"Username : {alert['username']}")
        print(f"CPU      : {alert['cpu_percent']}%")
        print(f"Memory   : {alert['memory_percent']}%")
        print(f"Reasons  : {', '.join(alert['reasons'])}")


if __name__ == "__main__":
    main()
