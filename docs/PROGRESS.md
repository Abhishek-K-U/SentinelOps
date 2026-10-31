# SentinelOps — Development Progress

## Day 1: Project Setup
- Created the SentinelOps project directory.
- Created agent, backend, frontend, tests, and docs directories.
- Created a Python virtual environment.
- Installed psutil.
- Built the initial system monitoring script.

## Day 2: Continuous Monitoring
- Added continuous CPU, RAM, and disk monitoring.
- Added timestamps, hostname, operating system, and uptime.
- Added configurable resource warning thresholds.
- Added graceful shutdown with Ctrl+C.
- Added unit tests for resource warning logic.

## Current Status
- Monitoring agent: In progress
- Automated tests: In progress
- FastAPI backend: Not started
- PostgreSQL integration: Not started
- React dashboard: Not started
- Docker deployment: Not started

## Next Planned Step
Day 3: Introduce structured JSON output and begin designing
how the monitoring agent will communicate with a FastAPI backend.

## Day 3 - JSON Data Engine

### Completed
- Created structured JSON reporting engine.
- Collected CPU, RAM, disk and uptime metrics.
- Implemented threshold-based alerts.
- Added hostname and OS information.
- Added JSON report generation.
- Created unit tests for reporting.

### Next
- Day 4: FastAPI backend initialization.
- Create metrics ingestion endpoint.
- Validate incoming JSON data.
- Prepare backend-agent communication.

## Day 4 — Process Monitoring

### Implemented
- Created agent/process_monitor.py
- Collected process PID, name, username, CPU, RAM, and status.
- Sorted processes by memory consumption.
- Added configurable CPU and memory thresholds.
- Generated structured JSON process reports.
- Added five unit tests for alert detection.
- Saved reports under reports/.

### Validation
- Existing monitoring and reporting tests retained.
- Process-monitoring tests added.
- Full test suite executed.

### Limitations
- CPU usage may be inaccurate on the first sample.
- Process visibility depends on user permissions.
- Alerts are based on thresholds, not confirmed security threats.

### Next
- Day 5: Log monitoring and suspicious-event detection.
## Day 9 – FastAPI Backend Integration

Status: COMPLETED

### Completed
- Integrated FastAPI with monitoring modules.
- Added live system monitoring endpoint.
- Added process monitoring endpoint.
- Added security report endpoint.
- Integrated Linux log analyzer.
- Implemented POST log analysis endpoint.
- Implemented report listing and retrieval.
- Implemented dynamic latest system report retrieval.
- Tested API endpoints using curl.
- Verified JSON responses.

### Technologies
- Python
- FastAPI
- Uvicorn
- psutil
- REST API
- JSON
