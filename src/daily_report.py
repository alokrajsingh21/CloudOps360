import re
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent.parent
LOG_FILE = BASE_DIR / "logs" / "health.log"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(exist_ok=True)

PATTERN = re.compile(
    r"^(?P<timestamp>.*?) \| INFO \| "
    r"Status=(?P<status>\w+) \| "
    r"CPU=(?P<cpu>[\d.]+)% \| "
    r"RAM=(?P<ram>[\d.]+)% \| "
    r"Disk=(?P<disk>[\d.]+)% \| "
    r"Processes=(?P<processes>\d+)$"
)


def read_health_records():

    records = []

    if not LOG_FILE.exists():
        print("Health log file not found.")
        return records

    today = datetime.now().date()

    with open(LOG_FILE, "r") as file:

        for line in file:
            match = PATTERN.match(line.strip())

            if not match:
                continue

            data = match.groupdict()
            timestamp = datetime.strptime(
                data["timestamp"],
                "%Y-%m-%d %H:%M:%S,%f"
            )

            if timestamp.date() != today:
                continue

            records.append({
                "status": data["status"],
                "cpu": float(data["cpu"]),
                "ram": float(data["ram"]),
                "disk": float(data["disk"]),
                "processes": int(data["processes"])
            })

    return records


def generate_report(records):

    if not records:
        print("No health records found for today.")
        return

    total = len(records)

    avg_cpu = sum(r["cpu"] for r in records) / total
    avg_ram = sum(r["ram"] for r in records) / total

    highest_cpu = max(r["cpu"] for r in records)
    highest_ram = max(r["ram"] for r in records)
    highest_disk = max(r["disk"] for r in records)

    healthy = sum(r["status"] == "HEALTHY" for r in records)
    warning = sum(r["status"] == "WARNING" for r in records)
    critical = sum(r["status"] == "CRITICAL" for r in records)

    if critical:
        overall = "CRITICAL"
    elif warning:
        overall = "WARNING"
    else:
        overall = "HEALTHY"

    today = datetime.now().strftime("%Y-%m-%d")

    report = f"""
==================================================
           CLOUDOPS 360 - DAILY REPORT
==================================================

Report Date              : {today}
Overall Daily Status     : {overall}

---------------- SYSTEM SUMMARY ------------------

Total Health Checks      : {total}
Healthy Checks           : {healthy}
Warning Checks           : {warning}
Critical Checks          : {critical}

---------------- RESOURCE SUMMARY ----------------

Average CPU Usage        : {avg_cpu:.2f}%
Highest CPU Usage        : {highest_cpu:.2f}%

Average RAM Usage        : {avg_ram:.2f}%
Highest RAM Usage        : {highest_ram:.2f}%

Highest Disk Usage       : {highest_disk:.2f}%

==================================================
             END OF DAILY REPORT
==================================================
"""

    report_file = REPORT_DIR / f"daily_report_{today}.txt"

    report_file.write_text(report)

    print(report)
    print(f"Report saved to: {report_file}")


if __name__ == "__main__":

    health_records = read_health_records()
    generate_report(health_records)
