# CloudOps 360
## Cloud Infrastructure Administration & Monitoring Platform

## 1. Project Overview

CloudOps 360 is a local cloud infrastructure administration and monitoring platform built for practical Cloud Engineer learning.

It combines a Flask dashboard, Linux system monitoring, service monitoring, automated reports, alert history and AWS-compatible resource management through LocalStack.

Main dashboard: http://127.0.0.1:5000/

## 2. Architecture

The platform has four main components:

1. Flask Dashboard
   - Browser-based interface and REST APIs.
   - Displays system health, services, AWS resources, alerts, reports and history.

2. Linux Monitoring
   - Collects CPU, memory, disk, uptime and process information using psutil.
   - Monitors selected Linux services.
   - Records health information and alerts.

3. AWS Resource Management
   - Uses boto3 with LocalStack.
   - Supports EC2 start/stop, S3 bucket creation/deletion and IAM user creation/deletion.
   - Uses a simulated AWS environment rather than real AWS resources.

4. Optional Metrics Monitoring
   - Prometheus collects metrics from Prometheus and Node Exporter.
   - Grafana is configured as an optional visualization service.
   - The Flask dashboard is the primary user interface.

## 3. Technology Stack

| Component | Technology / Version |
|---|---|
| Environment | Ubuntu on WSL2 |
| Python | 3.14.4 |
| Flask | 3.1.3 |
| boto3 | 1.45.8 |
| psutil | 7.2.2 |
| AWS simulation | LocalStack |
| Containers | Docker |
| Metrics | Prometheus |
| Metrics exporter | Node Exporter |
| Optional visualization | Grafana |
| Frontend | HTML, CSS, JavaScript |

Versions reflect the development environment when this document was written.

## 4. Project Structure

~~~text
CloudOps360/
├── dashboard/
│   ├── app.py
│   ├── static/style.css
│   └── templates/index.html
├── src/
│   ├── aws_monitor.py
│   ├── daily_report.py
│   ├── health_monitor.py
│   ├── service_monitor.py
│   └── test_alerts.py
├── monitoring/
│   ├── prometheus/prometheus.yml
│   └── grafana/
├── logs/
├── reports/
├── permissions-lab/
├── .env
├── .gitignore
├── docker-compose.yml
└── PROJECT_DOCUMENTATION.md
~~~

Dated backup files and generated data may also be present.

## 5. Main Features

### System Monitoring
- CPU utilization.
- Memory utilization.
- Disk usage and free space.
- Process count.
- System uptime.
- Health status and alerts.

### Linux Service Monitoring

The monitored services include:
- cron
- rsyslog
- systemd-resolved
- chrony

### AWS Resource Management through LocalStack
- View EC2, S3 and IAM resources.
- Start and stop EC2 instances.
- Create and delete S3 buckets.
- Create and delete IAM users.
- Record operation status and history.
- Handle unsuccessful operations and API errors.

Application-level safeguards include resource-name restrictions and protection against deleting non-empty S3 buckets.

### Reports and History
- Automated daily monitoring reports.
- Health-check summaries.
- CPU, RAM and disk summaries.
- Alert records.
- Historical monitoring data.

## 6. Flask API Routes

### Monitoring

| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | Main dashboard |
| GET | /api/health | Current system health |
| GET | /api/services | Linux service status |
| GET | /api/alerts | Alert information |
| GET | /api/reports | Daily reports |
| GET | /api/dashboard | Combined dashboard summary |
| GET | /api/history | Historical monitoring records |

### AWS Operations

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/aws | AWS resource overview |
| GET | /api/aws/operations | AWS operation history |
| POST | /api/aws/ec2/start | Start EC2 instance |
| POST | /api/aws/ec2/stop | Stop EC2 instance |
| POST | /api/aws/s3/create | Create S3 bucket |
| POST | /api/aws/s3/delete | Delete S3 bucket |
| POST | /api/aws/iam/create | Create IAM user |
| POST | /api/aws/iam/delete | Delete IAM user |

## 7. Python Environment Setup

There is currently no requirements.txt or pyproject.toml dependency manifest.

The development environment uses these packages:

~~~bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install Flask==3.1.3 boto3==1.45.8 psutil==7.2.2
~~~

## 8. Starting the Flask Dashboard

From the project root:

~~~bash
source .venv/bin/activate
python dashboard/app.py
~~~

Open http://127.0.0.1:5000/ in your browser.

Application configuration:
- Host: 127.0.0.1
- Port: 5000
- Debug mode: disabled

## 9. LocalStack Configuration

LocalStack provides the simulated AWS environment.

- Endpoint: http://localhost:4566
- Region: ap-southeast-2
- The LocalStack container must be running before AWS operations are used.
- Use LocalStack test credentials only.
- Do not configure real AWS credentials for this practice environment.

LocalStack is managed separately from the monitoring services in docker-compose.yml.

## 10. Optional Prometheus and Grafana Services

Docker Compose defines:

| Service | Local port |
|---|---:|
| Prometheus | 9090 |
| Node Exporter | 9100 |
| Grafana | 3000 |

Start these optional services:

~~~bash
docker compose up -d
~~~

Stop these services without stopping the separately managed LocalStack container:

~~~bash
docker compose stop prometheus grafana node-exporter
~~~

Prometheus scrape interval: 15 seconds.

Grafana dashboard creation is not required for the main CloudOps 360 workflow.

## 11. Automated Monitoring

The existing cron configuration includes:

| Task | Schedule |
|---|---|
| System health monitoring | Every minute |
| Service monitoring | Every 5 minutes |
| Daily report generation | 23:55 daily |

Monitoring scripts are in src/.

Generated logs are stored in logs/, and daily reports are stored in reports/.

Preserve existing cron jobs unless deliberately changing them.

## 12. Security and Configuration

- .env contains local configuration and the Grafana administrator password.
- .env is listed in .gitignore.
- Current .env permissions are 600.
- Never publish .env or share its contents.
- Do not commit credentials or secrets.
- The project folder is not currently initialized as a Git repository.
- LocalStack is currently published on all host network interfaces at port 4566. Restrict this to localhost when safely recreating the container.
- Prometheus, Node Exporter and Grafana ports are bound to localhost.

## 13. Verification Results

Final verification on 28 December 2026 confirmed:

- Flask health API returned HEALTHY.
- Main dashboard summary API returned successfully.
- All four monitored Linux services were active.
- AWS monitoring connected to LocalStack.
- EC2 resource information was retrieved.
- AWS operation history was available.
- S3 and IAM operations were recorded successfully.
- An intentionally unsuccessful S3 operation was correctly recorded as FAILED.
- Alert API returned records and alert counts.
- Daily reports were retrieved successfully.
- LocalStack, Prometheus, Node Exporter and Grafana were running during verification.

Prometheus, Grafana and Node Exporter were subsequently stopped because they are optional for the chosen Flask dashboard workflow.

## 14. Known Limitations

- AWS resources are simulated through LocalStack, not real AWS.
- LocalStack data is not persistent across container restarts in the current configuration.
- Node Exporter has simplified host access. Its metrics represent the container/WSL-visible environment rather than guaranteed full Windows host metrics.
- Prometheus and Grafana are optional and are not required by the Flask dashboard.
- Python dependencies are not yet recorded in a requirements file.
- LocalStack's current port binding should be restricted to localhost during a future safe container recreation.

## 15. Project Status

CloudOps 360 provides practical system monitoring, service monitoring, daily reports, alert and history APIs, and LocalStack-based EC2, S3 and IAM management.

The Flask dashboard is the primary interface. Optional Prometheus and Grafana services can remain stopped when they are not needed.

The project is intended as a practical Cloud Engineer learning project.
