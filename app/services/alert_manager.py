from datetime import datetime, timezone
from uuid import uuid4


# Temporary storage. Alerts reset when the application restarts.
_alerts = []


def create_alert(detection):
    """Create an alert or reuse an existing active alert for the same process."""

    pid = detection.get("pid")
    detection_type = detection.get("detection_type")

    # Avoid creating duplicate active alerts during repeated scans.
    for alert in _alerts:
        if (
            alert["process_id"] == pid
            and alert["detection_type"] == detection_type
            and alert["status"] in ("NEW", "INVESTIGATING")
        ):
            return alert.copy()

    process_name = detection.get("process_name", "Unknown")

    alert = {
        "alert_id": uuid4().hex[:12].upper(),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "source": "security_monitor",
        "process_id": pid,
        "process_name": process_name,
        "executable_path": detection.get("executable_path"),
        "parent_pid": detection.get("parent_pid"),
        "parent_name": detection.get("parent_name", "Unknown"),
        "detection_type": detection_type,
        "severity": detection.get("severity", "LOW"),
        "title": f"Watchlist process detected: {process_name}",
        "description": detection.get("reason", "Security watchlist match"),
        "status": "NEW"
    }

    _alerts.append(alert)
    return alert.copy()


def get_alerts(status=None):
    """Return all alerts, optionally filtered by status."""
    if status:
        return [
            alert.copy()
            for alert in _alerts
            if alert["status"] == status
        ]

    return [alert.copy() for alert in _alerts]


def update_alert_status(alert_id, new_status):
    """Update an alert status. Return None if the alert does not exist."""
    for alert in _alerts:
        if alert["alert_id"] == alert_id:
            alert["status"] = new_status
            alert["updated_at"] = datetime.now(timezone.utc).isoformat()
            return alert.copy()

    return None
