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
