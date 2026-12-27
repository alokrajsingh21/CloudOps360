import psutil
import time
import logging
from pathlib import Path
from datetime import datetime, timedelta

# Project directories
LOG_DIR = Path(__file__).resolve().parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

# Health report logger
health_logger = logging.getLogger("health_monitor")
health_logger.setLevel(logging.INFO)
health_logger.propagate = False

if not health_logger.handlers:
    health_handler = logging.FileHandler(LOG_DIR / "health.log")
    health_handler.setFormatter(
        logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    )
    health_logger.addHandler(health_handler)

# Alert logger
alert_logger = logging.getLogger("health_alerts")
alert_logger.setLevel(logging.INFO)
alert_logger.propagate = False

if not alert_logger.handlers:
    alert_handler = logging.FileHandler(LOG_DIR / "alerts.log")
    alert_handler.setFormatter(
        logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    )
    alert_logger.addHandler(alert_handler)


def get_system_health():

    cpu_usage = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage("/")

    boot_time = psutil.boot_time()
    uptime = str(timedelta(seconds=int(time.time() - boot_time)))

    process_count = len(psutil.pids())

    status = "HEALTHY"

    if cpu_usage >= 90 or memory.percent >= 90 or disk.percent >= 90:
        status = "CRITICAL"

    elif cpu_usage >= 75 or memory.percent >= 75 or disk.percent >= 75:
        status = "WARNING"

    return {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "cpu_usage": cpu_usage,
        "memory_total": round(memory.total / (1024 ** 3), 2),
        "memory_used": round(memory.used / (1024 ** 3), 2),
        "memory_available": round(memory.available / (1024 ** 3), 2),
        "memory_percent": memory.percent,
        "disk_total": round(disk.total / (1024 ** 3), 2),
        "disk_used": round(disk.used / (1024 ** 3), 2),
        "disk_free": round(disk.free / (1024 ** 3), 2),
        "disk_percent": disk.percent,
        "uptime": uptime,
        "process_count": process_count,
        "status": status,
    }


def display_report(data):

    print("\n" + "=" * 48)
    print("          CLOUDOPS 360 - HEALTH REPORT")
    print("=" * 48)

    print(f"Timestamp          : {data['timestamp']}")
    print(f"Overall Status     : {data['status']}")
    print("-" * 48)
    print(f"CPU Usage          : {data['cpu_usage']}%")
    print(f"RAM Total          : {data['memory_total']} GB")
    print(f"RAM Used           : {data['memory_used']} GB")
    print(f"RAM Available      : {data['memory_available']} GB")
    print(f"RAM Usage          : {data['memory_percent']}%")
    print("-" * 48)
    print(f"Disk Total         : {data['disk_total']} GB")
    print(f"Disk Used          : {data['disk_used']} GB")
    print(f"Disk Free          : {data['disk_free']} GB")
    print(f"Disk Usage         : {data['disk_percent']}%")
    print("-" * 48)
    print(f"System Uptime      : {data['uptime']}")
    print(f"Running Processes  : {data['process_count']}")
    print("=" * 48)


def save_log(data):

    health_logger.info(
        "Status=%s | CPU=%.1f%% | RAM=%.1f%% | Disk=%.1f%% | Processes=%d",
        data["status"],
        data["cpu_usage"],
        data["memory_percent"],
        data["disk_percent"],
        data["process_count"]
    )


def check_alerts(data):

    metrics = {
        "CPU": data["cpu_usage"],
        "RAM": data["memory_percent"],
        "DISK": data["disk_percent"]
    }

    alerts_found = False

    for metric, value in metrics.items():

        if value >= 90:
            message = f"CRITICAL: {metric} usage is {value}%"
            alert_logger.critical(message)
            print(f"ALERT: {message}")
            alerts_found = True

        elif value >= 75:
            message = f"WARNING: {metric} usage is {value}%"
            alert_logger.warning(message)
            print(f"ALERT: {message}")
            alerts_found = True

    if not alerts_found:
        message = "INFO: All monitored resources are healthy."
        alert_logger.info(message)
        print(f"\n{message}")
if __name__ == "__main__":

    health_data = get_system_health()

    display_report(health_data)
    save_log(health_data)
    check_alerts(health_data)

    print("\nHealth report saved to logs/health.log")
    print("Alert records saved to logs/alerts.log")
