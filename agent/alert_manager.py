
import json
import hashlib
import sys
from pathlib import Path
from datetime import datetime, timezone

BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = BASE_DIR / "reports"
DATA_DIR = BASE_DIR / "data"

HISTORY_FILE = DATA_DIR / "alerts_history.json"

SOURCES = [
    REPORT_DIR / "security_alerts.json",
    REPORT_DIR / "log_analysis.json",
    REPORT_DIR / "live_monitor_alerts.json"
]


def current_time():
    return datetime.now(timezone.utc).isoformat()


def load_json(path, default):
    if not path.exists():
        return default

    try:
        with open(path, "r") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        print(f"[WARNING] Could not read {path.name}")
        return default


def save_history(alerts):
    DATA_DIR.mkdir(exist_ok=True)

    with open(HISTORY_FILE, "w") as file:
        json.dump(alerts, file, indent=4)


def generate_id(alert):
    raw = json.dumps(alert, sort_keys=True, default=str)
    return hashlib.sha256(raw.encode()).hexdigest()[:10].upper()


def sync_alerts():
    history = load_json(HISTORY_FILE, [])
    existing_ids = {item["id"] for item in history}

    added = 0

    for source in SOURCES:
        report = load_json(source, {})

        if not report:
            continue

        alerts = report.get("alerts", [])

        if not isinstance(alerts, list):
            continue

        for alert in alerts:
            if not isinstance(alert, dict):
                continue

            alert_id = generate_id(alert)

            if alert_id in existing_ids:
                continue

            new_alert = {
                "id": alert_id,
                "created_at": current_time(),
                "status": "NEW",
                "source": source.name,
                "details": alert
            }

            history.append(new_alert)
            existing_ids.add(alert_id)
            added += 1

    save_history(history)

    print(f"\nAlerts imported: {added}")
    print(f"Total historical alerts: {len(history)}")


def display_dashboard():
    alerts = load_json(HISTORY_FILE, [])

    total = len(alerts)
    new = sum(a["status"] == "NEW" for a in alerts)
    investigating = sum(
        a["status"] == "INVESTIGATING" for a in alerts
    )
    resolved = sum(a["status"] == "RESOLVED" for a in alerts)

    print("\n" + "=" * 55)
    print("             SENTINELOPS ALERT CENTER")
    print("=" * 55)

    print(f"\nTotal Alerts       : {total}")
    print(f"New Alerts         : {new}")
    print(f"Investigating      : {investigating}")
    print(f"Resolved           : {resolved}")

    print("\n" + "-" * 55)
    print("ALERT HISTORY")
    print("-" * 55)

    if not alerts:
        print("No alerts available.")
        return

    for alert in alerts:
        details = alert.get("details", {})

        print(f"\nID     : {alert['id']}")
        print(f"Status : {alert['status']}")
        print(f"Source : {alert['source']}")
        print(f"Time   : {alert['created_at']}")
        print(f"Event  : {details}")


def update_status(alert_id, status):
    valid_statuses = ["NEW", "INVESTIGATING", "RESOLVED"]

    if status not in valid_statuses:
        print("Invalid status.")
        print("Use: NEW, INVESTIGATING, RESOLVED")
        return

    alerts = load_json(HISTORY_FILE, [])

    for alert in alerts:
        if alert["id"] == alert_id:
            alert["status"] = status
            alert["updated_at"] = current_time()

            save_history(alerts)

            print(f"Alert {alert_id} updated to {status}")
            return

    print("Alert ID not found.")


def main():
    if len(sys.argv) < 2:
        print("Usage:")
        print("python agent/alert_manager.py sync")
        print("python agent/alert_manager.py dashboard")
        print("python agent/alert_manager.py update ID STATUS")
        return

    command = sys.argv[1].lower()

    if command == "sync":
        sync_alerts()

    elif command == "dashboard":
        display_dashboard()

    elif command == "update" and len(sys.argv) == 4:
        update_status(sys.argv[2], sys.argv[3].upper())

    else:
        print("Invalid command.")


if __name__ == "__main__":
    main()
