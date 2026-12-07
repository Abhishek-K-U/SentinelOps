from typing import Literal

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

from app.core.process_monitor import get_process_summary
from app.core.security_monitor import scan_security_processes
from app.core.system_monitor import (
    get_system_info,
    get_system_metrics
)
from app.services.alert_manager import (
    create_alert,
    get_alerts,
    update_alert_status
)
from app.services.security_event_logger import (
    log_security_scan,
    get_security_events
)


app = FastAPI(
    title="SentinelOps",
    description="Cross-Platform System Monitoring and Security Analytics",
    version="0.1.0"
)


@app.get("/")
def home():
    return {
        "project": "SentinelOps",
        "message": "SentinelOps backend is running",
        "version": "0.1.0"
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "application": "SentinelOps"
    }


@app.get("/api/system/info")
def system_information():
    return get_system_info()


@app.get("/api/system/metrics")
def system_metrics():
    return get_system_metrics()


@app.get("/api/system/processes")
def system_processes(
    limit: int = Query(default=20, ge=1, le=100),
    sort_by: Literal["cpu", "memory"] = Query(default="memory")
):
    return get_process_summary(
        limit=limit,
        sort_by=sort_by
    )


@app.get("/api/security/scan")
def security_scan():
    """Scan processes, create alerts and record security events."""

    result = scan_security_processes()

    log_security_scan(result)

    registered_alerts = [
        create_alert(detection)
        for detection in result["detections"]
    ]

    result["alerts_created_or_updated"] = len(registered_alerts)
    result["alerts"] = registered_alerts

    return result


@app.get("/api/security/events")
def security_events(
    limit: int = Query(default=100, ge=1, le=500)
):
    """Return the latest recorded security events."""

    events = get_security_events(limit=limit)

    return {
        "total": len(events),
        "events": events
    }


class AlertStatusUpdate(BaseModel):
    status: Literal["NEW", "INVESTIGATING", "RESOLVED"]


@app.get("/api/alerts")
def list_alerts(
    status: Literal["NEW", "INVESTIGATING", "RESOLVED"] | None = None
):
    """List all alerts, optionally filtered by status."""

    return {
        "total": len(get_alerts(status)),
        "alerts": get_alerts(status)
    }


@app.patch("/api/alerts/{alert_id}/status")
def change_alert_status(
    alert_id: str,
    update: AlertStatusUpdate
):
    """Change the status of an existing alert."""

    alert = update_alert_status(alert_id, update.status)

    if alert is None:
        raise HTTPException(
            status_code=404,
            detail="Alert not found"
        )

    return {
        "message": "Alert status updated",
        "alert": alert
    }
