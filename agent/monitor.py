import os
import time
import socket
import platform
from datetime import datetime

import psutil


# SentinelOps monitoring configuration
REFRESH_INTERVAL = 5

CPU_WARNING = 80
MEMORY_WARNING = 80
DISK_WARNING = 85


def get_system_metrics():
    """Collect current system resource usage."""

    disk_path = os.path.abspath(os.sep)

    metrics = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "hostname": socket.gethostname(),
        "operating_system": platform.system(),
        "cpu_percent": psutil.cpu_percent(interval=1),
        "memory_percent": psutil.virtual_memory().percent,
        "disk_percent": psutil.disk_usage(disk_path).percent,
        "uptime_seconds": int(
            time.time() - psutil.boot_time()
        ),
    }

    return metrics


def check_warnings(metrics):
    """Generate warnings when resource usage is high."""

    warnings = []

    if metrics["cpu_percent"] >= CPU_WARNING:
        warnings.append("HIGH CPU USAGE")

    if metrics["memory_percent"] >= MEMORY_WARNING:
        warnings.append("HIGH MEMORY USAGE")

    if metrics["disk_percent"] >= DISK_WARNING:
        warnings.append("HIGH DISK USAGE")

    return warnings


def display_metrics(metrics):
    """Display metrics in the terminal."""

    print("\n" + "=" * 45)
    print("       SENTINELOPS MONITOR")
    print("=" * 45)

    print(f"Time:       {metrics['timestamp']}")
    print(f"Hostname:   {metrics['hostname']}")
    print(f"OS:         {metrics['operating_system']}")
    print(f"CPU Usage:  {metrics['cpu_percent']}%")
    print(f"RAM Usage:  {metrics['memory_percent']}%")
    print(f"Disk Usage: {metrics['disk_percent']}%")
    print(f"Uptime:     {metrics['uptime_seconds']} seconds")

    warnings = check_warnings(metrics)

    if warnings:
        print("\nWARNING:")
        for warning in warnings:
            print(f"  [!] {warning}")
    else:
        print("\nStatus: NORMAL")

    print("=" * 45)


def main():
    """Continuously monitor the system."""

    print("Starting SentinelOps monitoring agent...")
    print("Press Ctrl+C to stop.\n")

    try:
        while True:
            metrics = get_system_metrics()
            display_metrics(metrics)
            time.sleep(REFRESH_INTERVAL)

    except KeyboardInterrupt:
        print("\nSentinelOps monitoring stopped.")


if __name__ == "__main__":
    main()

