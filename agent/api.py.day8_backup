
from fastapi import FastAPI, HTTPException
from pathlib import Path
import json

app = FastAPI(
    title="SentinelOps API",
    description="Linux Monitoring and Security Alert API",
    version="1.0.0"
)

BASE_DIR = Path(__file__).resolve().parent.parent

REPORTS_DIR = BASE_DIR / "reports"
DATA_DIR = BASE_DIR / "data"


def read_json(file_path):
    """Read JSON data safely."""
    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"File not found: {file_path.name}"
        )

    try:
        with open(file_path, "r") as file:
            return json.load(file)
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=500,
            detail="Invalid JSON file"
        )


@app.get("/")
def home():
    return {
        "project": "SentinelOps",
        "message": "Security Monitoring API is running",
        "version": "1.0.0"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "SentinelOps API"
    }


@app.get("/alerts")
def get_alerts():
    return read_json(DATA_DIR / "alerts_history.json")


@app.get("/alerts/{alert_id}")
def get_alert(alert_id: str):
    alerts = read_json(DATA_DIR / "alerts_history.json")

    # Support either a list or a dictionary containing alerts.
    if isinstance(alerts, dict):
        alerts = alerts.get("alerts", [])

    if not isinstance(alerts, list):
        raise HTTPException(
            status_code=500,
            detail="Unexpected alert data format"
        )

    for alert in alerts:
        if alert.get("id") == alert_id:
            return alert

    raise HTTPException(
        status_code=404,
        detail="Alert not found"
    )


@app.get("/system")
def get_system_report():
    return read_json(REPORTS_DIR / "report_20261031_181413.json")


@app.get("/processes")
def get_process_report():
    return read_json(REPORTS_DIR / "process_report.json")
