# SentinelOps

**Cross-Platform System Monitoring and Security Analytics**

SentinelOps is an MCA project designed to monitor system resources, inspect running processes, identify selected security indicators, and manage security alerts.

The project is being developed for Linux and Windows.

## 1. Current Features

- System information: hostname, operating system, release, and architecture.
- System metrics: CPU, memory, disk usage, and uptime.
- Process monitoring: running process count and top processes by memory usage.
- Security process detection: checks process names against a configurable watchlist.
- Alert management: creates alerts, prevents duplicate active alerts, filters alerts, and updates alert status.
- REST API using FastAPI.
- Automated tests using Python unittest.

## 2. Technology Stack

- Python
- FastAPI
- Uvicorn
- psutil
- Pydantic
- unittest

## 3. Project Structure

    SentinelOps/
    ├── app/
    │   ├── core/
    │   │   ├── process_monitor.py
    │   │   ├── security_monitor.py
    │   │   └── system_monitor.py
    │   ├── services/
    │   │   └── alert_manager.py
    │   ├── api/
    │   ├── platforms/
    │   └── main.py
    ├── tests/
    │   ├── test_alert_api.py
    │   └── test_security_monitor.py
    ├── requirements.txt
    └── README.md

## 4. Requirements

- Python 3.10 or later
- pip
- Git (optional)

## 5. Installation

### Linux (Ubuntu)

Open a terminal in the project directory and run:

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt

### Windows 10 / 11 (PowerShell)

Open PowerShell in the extracted project directory and run:

    py -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt

If PowerShell blocks activation, run:

    Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
    .\.venv\Scripts\Activate.ps1

## 6. Run SentinelOps

With the virtual environment activated:

    uvicorn app.main:app --reload

Application URLs:

- Home: http://127.0.0.1:8000/
- Health check: http://127.0.0.1:8000/api/health
- Interactive API documentation: http://127.0.0.1:8000/docs
- Alternative API documentation: http://127.0.0.1:8000/redoc

Stop the server using Ctrl + C.

## 7. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Project information |
| GET | /api/health | Application health check |
| GET | /api/system/info | System information |
| GET | /api/system/metrics | CPU, memory, disk, and uptime |
| GET | /api/system/processes | Process summary |
| GET | /api/security/scan | Scan processes against the watchlist |
| GET | /api/alerts | List alerts |
| GET | /api/alerts?status=NEW | Filter alerts by status |
| PATCH | /api/alerts/{alert_id}/status | Update alert status |

Supported alert statuses:

- NEW
- INVESTIGATING
- RESOLVED

Example status update request:

    {
      "status": "INVESTIGATING"
    }

## 8. Automated Tests

Run all tests with:

    python -m unittest discover -s tests -v

## 9. Current Limitations

- Alert data is stored in memory and is cleared when the application restarts.
- A database has not yet been integrated.
- Security detection currently uses process-name watchlist matching. A match is an indicator for investigation, not proof of malicious activity.
- The current version focuses on monitoring the machine running the application.
- Authentication, role-based access, and a graphical dashboard are not yet implemented.

## 10. Planned Enhancements

- Persistent alert storage using PostgreSQL.
- Graphical monitoring dashboard.
- User authentication and role-based access.
- Monitoring multiple systems.
- Expanded security event detection and analysis.
- Improved reporting and alert management.

## 11. Project Status

SentinelOps is under active development as an MCA project. Features and documentation will evolve as development progresses.
