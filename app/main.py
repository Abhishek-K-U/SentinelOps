from fastapi import FastAPI
from app.core.process_monitor import get_running_processes
from app.core.system_monitor import (
    get_system_info,
    get_system_metrics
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
def system_processes():
    return {
        "total": len(get_running_processes(limit=1000)),
        "processes": get_running_processes(limit=20)
    }
