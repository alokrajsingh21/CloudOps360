from health_monitor import check_alerts

print("\n========== WARNING TEST ==========")

warning_data = {
    "cpu_usage": 80,
    "memory_percent": 50,
    "disk_percent": 30
}

check_alerts(warning_data)

print("\n========== CRITICAL TEST ==========")

critical_data = {
    "cpu_usage": 95,
    "memory_percent": 50,
    "disk_percent": 30
}

check_alerts(critical_data)
