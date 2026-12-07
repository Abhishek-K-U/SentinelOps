import time
import psutil


def get_process_summary(limit=20, sort_by="memory"):
    """
    Collect running process information.

    Works on Windows and Linux.
    Includes parent process information for investigation.
    """

    processes = []
    process_objects = []
    process_name_by_pid = {}

    # First reading: collect process information.
    for process in psutil.process_iter(
        ["pid", "name", "username", "memory_percent", "ppid"]
    ):
        try:
            info = process.info

            process_name = info["name"] or "Unknown"
            process_pid = info["pid"]

            process_data = {
                "pid": process_pid,
                "name": process_name,
                "username": info["username"] or "Unknown",
                "parent_pid": info.get("ppid"),
                "parent_name": "Unknown",
                "cpu_percent": 0.0,
                "memory_percent": round(
                    info["memory_percent"] or 0, 2
                )
            }

            process.cpu_percent(interval=None)

            processes.append(process_data)
            process_objects.append((process, process_data))

            process_name_by_pid[process_pid] = process_name

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess
        ):
            continue

    # Resolve parent process names from collected process information.
    for process_data in processes:
        parent_pid = process_data["parent_pid"]

        process_data["parent_name"] = process_name_by_pid.get(
            parent_pid, "Unknown"
        )

    # Take a second reading after a short sampling interval.
    time.sleep(0.1)

    for process, process_data in process_objects:
        try:
            process_data["cpu_percent"] = round(
                process.cpu_percent(interval=None), 2
            )

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess
        ):
            continue

    # Sort by CPU or memory usage.
    if sort_by == "cpu":
        sort_key = "cpu_percent"
    else:
        sort_key = "memory_percent"

    processes.sort(
        key=lambda item: item[sort_key],
        reverse=True
    )

    return {
        "total": len(processes),
        "sort_by": sort_by,
        "processes": processes[:limit]
    }


def get_running_processes(limit=20):
    """Backward-compatible function returning only the process list."""
    return get_process_summary(limit)["processes"]
