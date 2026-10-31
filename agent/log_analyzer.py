import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

# SentinelOps project paths
BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = REPORT_DIR / "log_analysis.json"

# Sample logs for safe testing
SAMPLE_LOGS = [
    "Failed password for invalid user admin from 192.168.1.50 port 4521 ssh2",
    "Failed password for invalid user admin from 192.168.1.50 port 4522 ssh2",
    "Failed password for invalid user test from 192.168.1.50 port 4523 ssh2",
    "Failed password for abhi from 10.0.0.15 port 4524 ssh2",
    "Accepted password for abhi from 192.168.1.20 port 4525 ssh2",
]

# Extract IPv4 addresses from log entries
IP_PATTERN = re.compile(
    r"\b(?:\d{1,3}\.){3}\d{1,3}\b"
)


def analyze_logs(logs):
    failed_attempts = Counter()
    successful_logins = 0
    events = []

    for line in logs:
        ips = IP_PATTERN.findall(line)
        ip_address = ips[0] if ips else "unknown"

        if "Failed password" in line:
            failed_attempts[ip_address] += 1

        elif "Accepted password" in line:
            successful_logins += 1

    for ip_address, count in failed_attempts.items():

        if count >= 5:
            severity = "HIGH"
        elif count >= 3:
            severity = "MEDIUM"
        else:
            severity = "LOW"

        events.append({
            "source_ip": ip_address,
            "failed_attempts": count,
            "severity": severity,
            "event": "Repeated authentication failures"
        })

    return {
        "project": "SentinelOps",
        "module": "Linux Log Analyzer",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "total_log_entries": len(logs),
        "failed_login_attempts": sum(failed_attempts.values()),
        "successful_logins": successful_logins,
        "unique_failure_sources": len(failed_attempts),
        "alerts": events
    }


def main():
    print("=" * 45)
    print("       SENTINELOPS LOG ANALYZER")
    print("=" * 45)

    # Use sample logs so the program works without
    # requiring access to protected system logs.
    report = analyze_logs(SAMPLE_LOGS)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print(f"Log entries analyzed: {report['total_log_entries']}")
    print(f"Failed login attempts: {report['failed_login_attempts']}")
    print(f"Successful logins: {report['successful_logins']}")
    print(f"Alerts generated: {len(report['alerts'])}")
    print(f"Report saved to: {OUTPUT_FILE}")

    for alert in report["alerts"]:
        print(
            f"[{alert['severity']}] "
            f"{alert['source_ip']} - "
            f"{alert['failed_attempts']} failed attempts"
        )


if __name__ == "__main__":
    main()
