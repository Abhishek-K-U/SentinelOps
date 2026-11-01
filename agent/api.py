from fastapi.responses import FileResponse
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from agent.alert_manager import save_history, current_time
from pathlib import Path
import json

from agent.monitor import get_system_metrics, check_warnings
from agent.process_monitor import generate_process_report
from agent.log_analyzer import analyze_logs, SAMPLE_LOGS, OUTPUT_FILE
from agent.security_detector import detect_processes, save_alerts
from agent.report import generate_report


class AlertStatusUpdate(BaseModel):
    status: str


app = FastAPI(
    title="SentinelOps API",
    description="Linux Monitoring and Security Alert API",
    version="1.1.0"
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
        with file_path.open("r", encoding="utf-8") as file:
            return json.load(file)

    except json.JSONDecodeError:
        raise HTTPException(
            status_code=500,
            detail="Invalid JSON file"
        )


def get_latest_system_report():
    """Find the latest saved system report."""

    reports = sorted(
        REPORTS_DIR.glob("report_*.json"),
        key=lambda file: file.stat().st_mtime,
        reverse=True
    )

    if reports:
        return read_json(reports[0])

    return generate_report()


@app.get("/")
def home():
    return {
        "project": "SentinelOps",
        "message": "Security Monitoring API is running",
        "version": "1.1.0"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "SentinelOps API"
    }


@app.get("/system")
def get_system_report():
    return get_latest_system_report()


@app.get("/system/live")
def get_live_system():
    metrics = get_system_metrics()

    return {
        "project": "SentinelOps",
        "module": "Live System Monitor",
        "metrics": metrics,
        "warnings": check_warnings(metrics),
        "status": (
            "WARNING"
            if check_warnings(metrics)
            else "HEALTHY"
        )
    }


@app.get("/processes")
def get_process_report():
    return generate_process_report()


@app.get("/alerts")
def get_alerts():
    return read_json(DATA_DIR / "alerts_history.json")


@app.get("/alerts/{alert_id}")
def get_alert(alert_id: str):
    alerts = get_alerts()

    if isinstance(alerts, dict):
        alerts = alerts.get("alerts", [])

    if not isinstance(alerts, list):
        raise HTTPException(
            status_code=500,
            detail="Unexpected alert data format"
        )

    for alert in alerts:
        if isinstance(alert, dict) and alert.get("id") == alert_id:
            return alert

    raise HTTPException(
        status_code=404,
        detail="Alert not found"
    )


@app.get("/security")
def get_security_report():
    return read_json(REPORTS_DIR / "security_alerts.json")


@app.get("/logs/analysis")
def get_log_analysis():
    return read_json(OUTPUT_FILE)


@app.post("/analyze-logs")
def run_log_analysis():
    report = analyze_logs(SAMPLE_LOGS)

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    return {
        "message": "Log analysis completed",
        "report": report
    }


@app.get("/reports")
def list_reports():
    reports = sorted(
        REPORTS_DIR.glob("*.json"),
        key=lambda file: file.stat().st_mtime,
        reverse=True
    )

    return {
        "total_reports": len(reports),
        "reports": [
            {
                "filename": file.name,
                "size_bytes": file.stat().st_size
            }
            for file in reports
        ]
    }


@app.get("/reports/{filename}")
def get_report(filename: str):

    # Prevent directory traversal.
    if Path(filename).name != filename or not filename.endswith(".json"):
        raise HTTPException(
            status_code=400,
            detail="Invalid report filename"
        )

    report_path = REPORTS_DIR / filename

    return read_json(report_path)



@app.patch("/alerts/{alert_id}")
def update_alert_status(
    alert_id: str,
    payload: AlertStatusUpdate
):
    valid_statuses = ["NEW", "INVESTIGATING", "RESOLVED"]

    new_status = payload.status.upper()

    if new_status not in valid_statuses:
        raise HTTPException(
            status_code=400,
            detail="Invalid alert status"
        )

    alerts = read_json(DATA_DIR / "alerts_history.json")

    if not isinstance(alerts, list):
        raise HTTPException(
            status_code=500,
            detail="Invalid alert history format"
        )

    for alert in alerts:
        if alert.get("id") == alert_id:
            alert["status"] = new_status
            alert["updated_at"] = current_time()

            save_history(alerts)

            return {
                "message": "Alert status updated",
                "alert_id": alert_id,
                "status": new_status
            }

    raise HTTPException(
        status_code=404,
        detail="Alert not found"
    )

@app.get("/dashboard", include_in_schema=False)
def dashboard():
    return FileResponse("dashboard/index.html")
