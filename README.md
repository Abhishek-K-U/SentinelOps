# SentinelOps

### Linux System Monitoring and Security Alert Platform

SentinelOps is a Python-based Linux monitoring and security alert platform developed as an MCA project. It monitors system resource usage, tracks running processes, analyzes authentication logs, detects suspicious process activity, generates JSON reports, and provides a web dashboard for viewing and managing alerts.

## Features

- System Monitoring: CPU, memory, disk usage, hostname, OS, and uptime
- Process Monitoring: Process details, resource usage, and threshold-based alerts
- Security Detection: Checks process names against a configurable suspicious-process watchlist
- Log Analysis: Analyzes supported authentication log entries for repeated failed login attempts
- Live Monitoring: Periodically checks system metrics and suspicious activity
- Alert Management: Centralized alert history with NEW, INVESTIGATING, and RESOLVED statuses
- REST API: FastAPI endpoints for system metrics, processes, alerts, and reports
- Web Dashboard: Displays alert counts, severity, status, and timestamps; supports updating alert statuses
- JSON Reports: Stores monitoring and analysis output in JSON format

## Technology Stack

- Python
- Linux / Ubuntu
- psutil
- FastAPI
- Uvicorn
- HTML
- CSS
- JavaScript
- JSON
- unittest
- Git

## Project Structure

```text
SentinelOps/
├── agent/
│   ├── alert_manager.py
│   ├── api.py
│   ├── live_monitor.py
│   ├── log_analyzer.py
│   ├── monitor.py
│   ├── process_monitor.py
│   ├── report.py
│   └── security_detector.py
├── dashboard/
│   └── index.html
├── data/
│   └── alerts_history.json
├── docs/
│   └── PROGRESS.md
├── reports/
├── tests/
│   ├── test_monitor.py
│   ├── test_process_monitor.py
│   └── test_report.py
├── .gitignore
├── README.md
└── requirements.txt (if present in your environment)
```

## Requirements

- Linux system (developed and tested on Ubuntu)
- Python 3
- pip
- Git

## Installation

Clone the repository:

```bash
git clone <repository-url>
cd SentinelOps
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install psutil fastapi uvicorn
```

## Running SentinelOps

### 1. Start the API server

From the project root:

```bash
source .venv/bin/activate
uvicorn agent.api:app --reload
```

API base URL:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

### 2. Open the web dashboard

Visit:

```text
http://127.0.0.1:8000/dashboard
```

The dashboard displays recent alerts with severity and status. Use the dropdown menu and Update button to change an alert's status.

### 3. Run live monitoring

Open another terminal and run:

```bash
cd ~/SentinelOps
source .venv/bin/activate
python -m agent.live_monitor
```

Stop monitoring with Ctrl+C.

## API Endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/` | API information |
| GET | `/health` | Health check |
| GET | `/system` | System metrics |
| GET | `/system/live` | Live system metrics |
| GET | `/processes` | Process report |
| GET | `/alerts` | Alert history |
| GET | `/alerts/{alert_id}` | Retrieve an alert |
| PATCH | `/alerts/{alert_id}` | Update alert status |
| GET | `/security` | Security report |
| GET | `/logs/analysis` | Log analysis report |
| POST | `/analyze-logs` | Run log analysis |
| GET | `/reports` | List available reports |
| GET | `/reports/{filename}` | Retrieve a report |
| GET | `/dashboard` | Web dashboard |

## Updating an Alert

Example:

```bash
curl -X PATCH http://127.0.0.1:8000/alerts/ALERT_ID \
  -H "Content-Type: application/json" \
  -d '{"status":"INVESTIGATING"}'
```

Supported statuses:

- NEW
- INVESTIGATING
- RESOLVED

## Running Tests

Run the unit tests:

```bash
python -m unittest discover -s tests -v
```

Check Python syntax:

```bash
python -m compileall -q agent tests
```

## Security and Project Limitations

- Resource alerts are threshold-based and do not independently prove malicious activity.
- Suspicious process names are indicators for investigation, not confirmation of malware.
- Authentication log monitoring depends on log availability and read permissions. The expected `/var/log/auth.log` file may not exist on every Linux distribution.
- Process visibility and resource measurements depend on operating-system permissions and sampling behavior.
- Live monitoring currently uses local monitoring and JSON-based storage.
- PostgreSQL, Docker deployment, and a React frontend are not implemented.

## Project Status

Core monitoring, alert management, FastAPI integration, and the web dashboard are implemented. The current unit test suite contains 13 tests.

## Author

Developed as an MCA academic project.
