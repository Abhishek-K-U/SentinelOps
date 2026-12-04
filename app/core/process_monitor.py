import psutil


def get_process_summary(limit=20):
    """
    Collect running process information in one scan.

    Works on Windows and Linux.
    Returns the total process count and top processes
    sorted by memory usage.
    """

    processes = []

    for process in psutil.process_iter(
        ["pid", "name", "username", "memory_percent"]
    ):
        try:
            info = process.info

            processes.append({
                "pid": info["pid"],
                "name": info["name"] or "Unknown",
                "username": info["username"] or "Unknown",
                "memory_percent": round(
                    info["memory_percent"] or 0, 2
                )
            })

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess
        ):
            continue

    processes.sort(
        key=lambda item: item["memory_percent"],
        reverse=True
    )

    return {
        "total": len(processes),
        "processes": processes[:limit]
    }


def get_running_processes(limit=20):
    """
    Backward-compatible function returning only the process list.
    """

    return get_process_summary(limit)["processes"]
