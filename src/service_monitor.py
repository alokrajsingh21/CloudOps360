
import subprocess
import logging
from pathlib import Path
from datetime import datetime

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

# Services available in this Ubuntu environment
MONITORED_SERVICES = [
    "cron",
    "rsyslog",
    "systemd-resolved",
    "chrony",
]

# Service monitoring logger
service_logger = logging.getLogger("service_monitor")
service_logger.setLevel(logging.INFO)
service_logger.propagate = False

if not service_logger.handlers:
    handler = logging.FileHandler(LOG_DIR / "services.log")
    handler.setFormatter(
        logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    )
    service_logger.addHandler(handler)


def check_service(service):

    try:
        load_result = subprocess.run(
            [
                "systemctl", "show", f"{service}.service",
                "--property=LoadState", "--value"
            ],
            capture_output=True,
            text=True,
            timeout=10
        )

        load_state = load_result.stdout.strip()

        if load_state == "not-found" or not load_state:
            return {
                "service": service,
                "status": "not-installed",
                "available": False
            }

        result = subprocess.run(
            ["systemctl", "is-active", f"{service}.service"],
            capture_output=True,
            text=True,
            timeout=10
        )

        status = result.stdout.strip() or "unknown"

        return {
            "service": service,
            "status": status,
            "available": status == "active"
        }

    except subprocess.TimeoutExpired:
        return {
            "service": service,
            "status": "timeout",
            "available": False
        }


def monitor_services():

    print("\n" + "=" * 55)
    print("       CLOUDOPS 360 - SERVICE AVAILABILITY")
    print("=" * 55)

    results = []

    for service in MONITORED_SERVICES:

        result = check_service(service)
        results.append(result)

        if result["available"]:
            print(f"[RUNNING] {service}")
            service_logger.info(
                "Service=%s | Status=%s",
                service,
                result["status"]
            )
        else:
            print(f"[ALERT]   {service} | Status={result['status']}")
            service_logger.warning(
                "Service=%s | Status=%s",
                service,
                result["status"]
            )

    running = sum(item["available"] for item in results)
    failed = len(results) - running

    print("-" * 55)
    print(f"Total Services : {len(results)}")
    print(f"Running        : {running}")
    print(f"Unavailable    : {failed}")
    print(f"Checked At     : {datetime.now()}")
    print("=" * 55)

    return results


if __name__ == "__main__":
    monitor_services()
