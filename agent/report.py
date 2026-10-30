import json
import platform
import socket
import time
from datetime import datetime, timezone
from pathlib import Path
import psutil


CPU_THRESHOLD = 80
RAM_THRESHOLD = 80
DISK_THRESHOLD = 85


def collect_metrics():
    """Collect current system metrics."""

    cpu = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage("/")

    uptime = int(time.time() - psutil.boot_time())

    return {
        "cpu_percent": cpu,
        "ram_percent": memory.percent,
        "disk_percent": disk.percent,
        "uptime_seconds": uptime
    }


def generate_alerts(metrics):
    """Generate alerts based on metric thresholds."""

    alerts = []

    if metrics["cpu_percent"] >= CPU_THRESHOLD:
        alerts.append({
            "type": "CPU_HIGH",
            "severity": "WARNING",
            "message": "CPU usage exceeded threshold"
        })

    if metrics["ram_percent"] >= RAM_THRESHOLD:
        alerts.append({
            "type": "RAM_HIGH",
            "severity": "WARNING",
            "message": "RAM usage exceeded threshold"
        })

    if metrics["disk_percent"] >= DISK_THRESHOLD:
        alerts.append({
            "type": "DISK_HIGH",
            "severity": "WARNING",
            "message": "Disk usage exceeded threshold"
        })

    return alerts


def generate_report():
    """Create a structured JSON monitoring report."""

    metrics = collect_metrics()
    alerts = generate_alerts(metrics)

    report = {
        "project": "SentinelOps",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "hostname": socket.gethostname(),
        "operating_system": platform.system(),
        "metrics": metrics,
        "alerts": alerts,
        "status": "WARNING" if alerts else "HEALTHY"
    }

    return report


if __name__ == "__main__":
    report = generate_report()

    output_dir = Path("reports")
    output_dir.mkdir(exist_ok=True)

    filename = datetime.now().strftime(
        "report_%Y%m%d_%H%M%S.json"
    )

    output_file = output_dir / filename

    with open(output_file, "w") as file:
        json.dump(report, file, indent=4)

    print(json.dumps(report, indent=4))
    print(f"\nReport saved: {output_file}")
