# CloudOps 360
### Cloud Infrastructure Administration & Monitoring Platform

A practical Cloud Engineering project combining Linux monitoring, cloud resource management, automation and a Flask web dashboard.

## Features

- CPU, RAM, disk and process monitoring.
- Linux service monitoring.
- EC2 start and stop operations.
- S3 bucket creation and deletion.
- IAM user creation and deletion.
- AWS operation history and error handling.
- System alerts and daily reports.
- Historical monitoring data.
- Flask-based web dashboard.
- Optional Prometheus, Node Exporter and Grafana integration.

## Technology Stack

Python 3.14, Flask, boto3, psutil, LocalStack, Docker, Prometheus, Node Exporter, Grafana, HTML, CSS, JavaScript and Ubuntu/WSL2.

## Architecture

CloudOps 360 uses a Flask dashboard at port 5000.

The dashboard integrates:
- System monitoring using psutil.
- Linux service monitoring.
- AWS-compatible resource operations using boto3 and LocalStack.
- Alerts, reports and operation history.

Optional metrics monitoring uses Prometheus, Node Exporter and Grafana.

## Project Structure

- `dashboard/` — Flask application and frontend.
- `src/` — Monitoring and AWS modules.
- `monitoring/` — Prometheus and Grafana configuration.
- `logs/` — Monitoring logs.
- `reports/` — Generated daily reports.
- `requirements.txt` — Python dependencies.
- `PROJECT_DOCUMENTATION.md` — Detailed documentation.

## Getting Started

1. Clone the repository: `git clone https://github.com/alokrajsingh21/CloudOps360.git`
2. Enter the directory: `cd CloudOps360`
3. Create a virtual environment: `python3 -m venv .venv`
4. Activate it: `source .venv/bin/activate`
5. Install dependencies: `pip install -r requirements.txt`
6. Ensure LocalStack is running.
7. Start the dashboard: `python dashboard/app.py`
8. Open `http://127.0.0.1:5000/`

## LocalStack Configuration

- Endpoint: `http://localhost:4566`
- Region: `ap-southeast-2`

Use LocalStack test credentials only. This project uses simulated AWS resources, not real AWS infrastructure.

## API Endpoints

| Method | Endpoint |
|---|---|
| GET | `/api/health` |
| GET | `/api/services` |
| GET | `/api/aws` |
| GET | `/api/aws/operations` |
| GET | `/api/alerts` |
| GET | `/api/reports` |
| GET | `/api/dashboard` |
| GET | `/api/history` |
| POST | `/api/aws/ec2/start` |
| POST | `/api/aws/ec2/stop` |
| POST | `/api/aws/s3/create` |
| POST | `/api/aws/s3/delete` |
| POST | `/api/aws/iam/create` |
| POST | `/api/aws/iam/delete` |

## Security

- `.env` is excluded through `.gitignore`.
- Never upload passwords, access keys or private keys.
- Use LocalStack for simulated AWS operations.
- Do not expose administrative services publicly.

## Documentation

See [PROJECT_DOCUMENTATION.md](PROJECT_DOCUMENTATION.md) for detailed setup instructions, architecture, verification results and known limitations.

## Project Status

The core CloudOps 360 learning-project scope has been implemented and locally verified.

Built as a practical Cloud Engineer learning project.
