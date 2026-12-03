import platform
import socket
from datetime import datetime, timezone

import psutil


def get_system_info():
    """Collect basic cross-platform system information."""

    return {
        "hostname": socket.gethostname(),
        "operating_system": platform.system(),
        "os_release": platform.release(),
        "architecture": platform.machine(),
        "processor": platform.processor(),
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


def get_system_metrics():
    """Collect CPU, memory, disk and uptime information."""

    memory = psutil.virtual_memory()
    disk_path = "C:\\" if platform.system() == "Windows" else "/"
    disk = psutil.disk_usage(disk_path)

    return {
        "cpu_usage_percent": psutil.cpu_percent(interval=0.5),

        "memory": {
            "total": memory.total,
            "used": memory.used,
            "available": memory.available,
            "usage_percent": memory.percent
        },

        "disk": {
            "total": disk.total,
            "used": disk.used,
            "free": disk.free,
            "usage_percent": disk.percent
        },

        "uptime_seconds": int(
            datetime.now().timestamp() - psutil.boot_time()
        )
    }
