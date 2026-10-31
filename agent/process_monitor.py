import json
from datetime import datetime, timezone

import psutil


# Configurable thresholds
MEMORY_ALERT_PERCENT = 20.0
CPU_ALERT_PERCENT = 80.0


def collect_processes(limit=5):
    """Collect information about running processes."""

    processes = []

    for process in psutil.process_iter(
        ["pid", "name", "username", "memory_percent", "cpu_percent", "status"]
    ):
        try:
            info = process.info

            processes.append({
                "pid": info["pid"],
                "name": info["name"] or "Unknown",
                "username": info["username"],
                "memory_percent": round(
                    info["memory_percent"] or 0.0, 2
                ),
                "cpu_percent": round(
                    info["cpu_percent"] or 0.0, 2
                ),
                "status": info["status"],
            })

        except (psutil.NoSuchProcess, psutil.AccessDenied,
                psutil.ZombieProcess):
            # Processes can disappear while being inspected.
            continue

    # Highest memory consumption first.
    processes.sort(
        key=lambda process: process["memory_percent"],
        reverse=True,
    )

    return processes[:limit]


def detect_alerts(processes):
    """Generate alerts for processes exceeding thresholds."""

    alerts = []

    for process in processes:
        if process["memory_percent"] >= MEMORY_ALERT_PERCENT:
            alerts.append({
                "type": "HIGH_PROCESS_MEMORY",
                "pid": process["pid"],
                "process": process["name"],
                "value": process["memory_percent"],
                "threshold": MEMORY_ALERT_PERCENT,
                "message": (
                    f'{process["name"]} is using '
                    f'{process["memory_percent"]}% of system RAM.'
                ),
            })

        if process["cpu_percent"] >= CPU_ALERT_PERCENT:
            alerts.append({
                "type": "HIGH_PROCESS_CPU",
                "pid": process["pid"],
                "process": process["name"],
                "value": process["cpu_percent"],
                "threshold": CPU_ALERT_PERCENT,
                "message": (
                    f'{process["name"]} is reporting '
                    f'{process["cpu_percent"]}% CPU usage.'
                ),
            })

    return alerts


def generate_process_report():
    """Create a structured process-monitoring report."""

    processes = collect_processes(limit=5)
    alerts = detect_alerts(processes)

    return {
        "project": "SentinelOps",
        "module": "Process Monitor",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "process_count": len(psutil.pids()),
        "top_processes": processes,
        "alerts": alerts,
        "status": "WARNING" if alerts else "HEALTHY",
    }


if __name__ == "__main__":
    report = generate_process_report()
    print(json.dumps(report, indent=4))
