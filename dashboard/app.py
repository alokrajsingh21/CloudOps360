
from flask import Flask, jsonify, render_template
from pathlib import Path
from datetime import datetime
import sys
import logging

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
LOG_DIR = BASE_DIR / "logs"
REPORT_DIR = BASE_DIR / "reports"

# Import monitoring modules
sys.path.insert(0, str(BASE_DIR / "src"))

from health_monitor import get_system_health
from service_monitor import MONITORED_SERVICES, check_service
from aws_monitor import get_aws_monitoring, AWS_CONFIG

app = Flask(__name__)
# ==========================================
# LOCALSTACK EC2 MANAGEMENT
# ==========================================

import boto3
from flask import request

EC2_TEST_INSTANCE_ID = "i-5e34bb47a033b5099"


def get_localstack_ec2_client():
    return boto3.client("ec2", **AWS_CONFIG)


@app.route("/api/aws/ec2/start", methods=["POST"])
def start_ec2_api():
    instance_id = EC2_TEST_INSTANCE_ID
    try:
        data = request.get_json(silent=True) or {}
        instance_id = data.get("instance_id", EC2_TEST_INSTANCE_ID)

        if instance_id != EC2_TEST_INSTANCE_ID:
            return jsonify({
                "success": False,
                "message": "Only the configured LocalStack test instance is allowed."
            }), 400

        ec2 = get_localstack_ec2_client()

        response = ec2.start_instances(
            InstanceIds=[instance_id]
        )

        log_aws_operation("EC2", "START", instance_id, "SUCCESS", "EC2 start request submitted.")

        return jsonify({
            "success": True,
            "operation": "start",
            "instance_id": instance_id,
            "message": "EC2 start request submitted.",
            "details": response.get("StartingInstances", [])
        })

    except Exception as error:
        log_aws_operation("EC2", "START", instance_id, "FAILED", str(error))
        logger.exception("EC2 start failed")
        return jsonify({
            "success": False,
            "message": "Unable to start LocalStack EC2 instance."
        }), 500


@app.route("/api/aws/ec2/stop", methods=["POST"])
def stop_ec2_api():
    instance_id = EC2_TEST_INSTANCE_ID
    try:
        data = request.get_json(silent=True) or {}
        instance_id = data.get("instance_id", EC2_TEST_INSTANCE_ID)

        if instance_id != EC2_TEST_INSTANCE_ID:
            return jsonify({
                "success": False,
                "message": "Only the configured LocalStack test instance is allowed."
            }), 400

        ec2 = get_localstack_ec2_client()

        response = ec2.stop_instances(
            InstanceIds=[instance_id]
        )

        log_aws_operation("EC2", "STOP", instance_id, "SUCCESS", "EC2 stop request submitted.")

        return jsonify({
            "success": True,
            "operation": "stop",
            "instance_id": instance_id,
            "message": "EC2 stop request submitted.",
            "details": response.get("StoppingInstances", [])
        })

    except Exception as error:
        log_aws_operation("EC2", "STOP", instance_id, "FAILED", str(error))
        logger.exception("EC2 stop failed")
        return jsonify({
            "success": False,
            "message": "Unable to stop LocalStack EC2 instance."
        }), 500

# ==========================================
# LOCALSTACK S3 BUCKET MANAGEMENT
# ==========================================

import re

S3_BUCKET_PREFIX = "cloudops360-demo-"


def get_localstack_s3_client():
    return boto3.client("s3", **AWS_CONFIG)


@app.route("/api/aws/s3/create", methods=["POST"])
def create_s3_bucket_api():
    bucket_name = "unknown"
    try:
        data = request.get_json(silent=True) or {}
        bucket_name = data.get("bucket_name", "").strip()

        if not re.fullmatch(
            r"cloudops360-demo-[a-z0-9][a-z0-9-]{1,40}[a-z0-9]",
            bucket_name
        ):
            return jsonify({
                "success": False,
                "message": "Use a valid bucket name starting with cloudops360-demo-."
            }), 400

        s3 = get_localstack_s3_client()

        s3.create_bucket(
            Bucket=bucket_name,
            CreateBucketConfiguration={
                "LocationConstraint": AWS_CONFIG["region_name"]
            }
        )

        log_aws_operation("S3", "CREATE", bucket_name, "SUCCESS", "S3 bucket created successfully.")
        logger.info("S3 bucket created: %s", bucket_name)

        return jsonify({
            "success": True,
            "message": "S3 bucket created successfully.",
            "bucket_name": bucket_name
        })

    except Exception as error:
        log_aws_operation("S3", "CREATE", bucket_name, "FAILED", str(error))
        logger.exception("S3 bucket creation failed")
        return jsonify({
            "success": False,
            "message": "Unable to create S3 bucket."
        }), 500


@app.route("/api/aws/s3/delete", methods=["POST"])
def delete_s3_bucket_api():
    bucket_name = "unknown"
    try:
        data = request.get_json(silent=True) or {}
        bucket_name = data.get("bucket_name", "").strip()

        if not bucket_name.startswith(S3_BUCKET_PREFIX):
            return jsonify({
                "success": False,
                "message": "Only CloudOps 360 demo buckets can be deleted."
            }), 400

        s3 = get_localstack_s3_client()

        objects = s3.list_objects_v2(
            Bucket=bucket_name,
            MaxKeys=1
        )

        if objects.get("KeyCount", 0) > 0:
            return jsonify({
                "success": False,
                "message": "Bucket is not empty. Delete its objects first."
            }), 400

        s3.delete_bucket(Bucket=bucket_name)

        log_aws_operation("S3", "DELETE", bucket_name, "SUCCESS", "S3 bucket deleted successfully.")
        logger.info("S3 bucket deleted: %s", bucket_name)

        return jsonify({
            "success": True,
            "message": "S3 bucket deleted successfully.",
            "bucket_name": bucket_name
        })

    except Exception as error:
        log_aws_operation("S3", "DELETE", bucket_name, "FAILED", str(error))
        logger.exception("S3 bucket deletion failed")
        return jsonify({
            "success": False,
            "message": "Unable to delete S3 bucket."
        }), 500



# ==========================================
# LOCALSTACK IAM USER MANAGEMENT
# ==========================================

IAM_USER_PREFIX = "cloudops360-lab-"


def get_localstack_iam_client():
    return boto3.client("iam", **AWS_CONFIG)


@app.route("/api/aws/iam/create", methods=["POST"])
def create_iam_user_api():
    username = "unknown"
    try:
        data = request.get_json(silent=True) or {}
        username = data.get("username", "")

        if not isinstance(username, str):
            return jsonify({
                "success": False,
                "message": "Username must be text."
            }), 400

        username = username.strip()

        if not re.fullmatch(
            r"cloudops360-lab-[a-z0-9][a-z0-9-]{0,40}",
            username
        ):
            return jsonify({
                "success": False,
                "message": "Username must start with cloudops360-lab- and contain valid characters."
            }), 400

        iam = get_localstack_iam_client()
        response = iam.create_user(UserName=username)

        user = response.get("User", {})

        log_aws_operation("IAM", "CREATE", username, "SUCCESS", "IAM test user created successfully.")
        logger.info("IAM test user created: %s", username)

        return jsonify({
            "success": True,
            "message": "IAM test user created successfully.",
            "username": user.get("UserName"),
            "user_id": user.get("UserId")
        })

    except Exception as error:
        log_aws_operation("IAM", "CREATE", username, "FAILED", str(error))
        logger.exception("IAM user creation failed")
        return jsonify({
            "success": False,
            "message": "Unable to create IAM test user."
        }), 500


@app.route("/api/aws/iam/delete", methods=["POST"])
def delete_iam_user_api():
    username = "unknown"
    try:
        data = request.get_json(silent=True) or {}
        username = data.get("username", "")

        if not isinstance(username, str):
            return jsonify({
                "success": False,
                "message": "Username must be text."
            }), 400

        username = username.strip()

        if not re.fullmatch(
            r"cloudops360-lab-[a-z0-9][a-z0-9-]{0,40}",
            username
        ):
            return jsonify({
                "success": False,
                "message": "Only CloudOps 360 test users can be deleted."
            }), 400

        iam = get_localstack_iam_client()

        user = iam.get_user(UserName=username)["User"]

        access_keys = iam.list_access_keys(
            UserName=username
        ).get("AccessKeyMetadata", [])

        attached_policies = iam.list_attached_user_policies(
            UserName=username
        ).get("AttachedPolicies", [])

        groups = iam.list_groups_for_user(
            UserName=username
        ).get("Groups", [])

        if access_keys or attached_policies or groups:
            return jsonify({
                "success": False,
                "message": "User has access keys, attached policies, or group memberships. Remove these dependencies first."
            }), 400

        iam.delete_user(UserName=username)

        log_aws_operation("IAM", "DELETE", username, "SUCCESS", "IAM test user deleted successfully.")
        logger.info("IAM test user deleted: %s", username)

        return jsonify({
            "success": True,
            "message": "IAM test user deleted successfully.",
            "username": username
        })

    except Exception as error:
        log_aws_operation("IAM", "DELETE", username, "FAILED", str(error))
        logger.exception("IAM user deletion failed")
        return jsonify({
            "success": False,
            "message": "Unable to delete IAM test user."
        }), 500


# Dashboard logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("cloudops_dashboard")

# ==========================================
# AWS OPERATION HISTORY LOGGER
# ==========================================

import json

AWS_OPERATION_LOG = LOG_DIR / "aws_operations.log"


def log_aws_operation(service, operation, resource, status, message):
    try:
        LOG_DIR.mkdir(parents=True, exist_ok=True)

        record = {
            "timestamp": datetime.now().astimezone().isoformat(),
            "service": service,
            "operation": operation,
            "resource": resource,
            "status": status,
            "message": message
        }

        with AWS_OPERATION_LOG.open("a", encoding="utf-8") as log_file:
            log_file.write(json.dumps(record) + "\n")

    except Exception:
        logger.exception("Unable to write AWS operation history")




@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/health")
def health_api():
    try:
        return jsonify(get_system_health())
    except Exception:
        logger.exception("Health API failed")
        return jsonify({
            "error": "Unable to retrieve system health"
        }), 500


@app.route("/api/services")
def services_api():
    try:
        results = [
            check_service(service)
            for service in MONITORED_SERVICES
        ]

        return jsonify({
            "total": len(results),
            "running": sum(item["available"] for item in results),
            "unavailable": sum(
                not item["available"] for item in results
            ),
            "services": results
        })

    except Exception:
        logger.exception("Service API failed")
        return jsonify({
            "error": "Unable to retrieve service status"
        }), 500



# AWS operation history API
@app.route("/api/aws/operations")
def aws_operations_api():
    try:
        if not AWS_OPERATION_LOG.exists():
            return jsonify({
                "success": True,
                "total": 0,
                "operations": []
            })

        records = []

        with AWS_OPERATION_LOG.open("r", encoding="utf-8") as log_file:
            for line in log_file:
                try:
                    record = json.loads(line)
                    if isinstance(record, dict):
                        records.append(record)
                except json.JSONDecodeError:
                    logger.warning("Skipping malformed AWS operation log entry.")

        latest = list(reversed(records[-100:]))

        return jsonify({
            "success": True,
            "total": len(latest),
            "operations": latest
        })

    except Exception:
        logger.exception("AWS operation history API failed")
        return jsonify({
            "success": False,
            "message": "Unable to retrieve AWS operation history.",
            "operations": []
        }), 500


# AWS monitoring API
@app.route("/api/aws")
def aws_api():
    try:
        aws_data = get_aws_monitoring()

        status_code = (
            200 if aws_data["connection"] == "Connected"
            else 503
        )

        return jsonify(aws_data), status_code

    except Exception:
        logger.exception("AWS API failed")
        return jsonify({
            "connection": "Error",
            "errors": ["Unable to retrieve AWS information"]
        }), 500


# Complete alert history API
@app.route("/api/alerts")
def alerts_api():
    try:
        alert_file = LOG_DIR / "alerts.log"

        if not alert_file.exists():
            return jsonify({
                "total": 0,
                "counts": {
                    "INFO": 0,
                    "WARNING": 0,
                    "CRITICAL": 0
                },
                "alerts": []
            })

        lines = alert_file.read_text(
            encoding="utf-8",
            errors="replace"
        ).splitlines()

        alerts = []

        for line in lines:
            parts = line.split(" | ", 2)

            if len(parts) != 3:
                continue

            timestamp, severity, message = parts

            if severity not in ["INFO", "WARNING", "CRITICAL"]:
                continue

            alerts.append({
                "timestamp": timestamp,
                "severity": severity,
                "message": message
            })

        counts = {
            "INFO": sum(
                a["severity"] == "INFO" for a in alerts
            ),
            "WARNING": sum(
                a["severity"] == "WARNING" for a in alerts
            ),
            "CRITICAL": sum(
                a["severity"] == "CRITICAL" for a in alerts
            )
        }

        return jsonify({
            "total": len(alerts),
            "counts": counts,
            "alerts": alerts[::-1]
        })

    except Exception:
        logger.exception("Alerts API failed")
        return jsonify({
            "error": "Unable to retrieve alert history"
        }), 500


@app.route("/api/reports")
def reports_api():
    try:
        reports = sorted(
            REPORT_DIR.glob("daily_report_*.txt"),
            key=lambda file: file.stat().st_mtime,
            reverse=True
        )

        results = []

        for report in reports[:7]:
            results.append({
                "filename": report.name,
                "content": report.read_text(
                    encoding="utf-8",
                    errors="replace"
                )
            })

        return jsonify({"reports": results})

    except Exception:
        logger.exception("Reports API failed")
        return jsonify({
            "error": "Unable to retrieve reports"
        }), 500


@app.route("/api/dashboard")
def dashboard_api():
    try:
        health = get_system_health()

        services = [
            check_service(service)
            for service in MONITORED_SERVICES
        ]

        alert_file = LOG_DIR / "alerts.log"

        alert_lines = (
            alert_file.read_text(
                encoding="utf-8",
                errors="replace"
            ).splitlines()
            if alert_file.exists()
            else []
        )

        reports = sorted(
            REPORT_DIR.glob("daily_report_*.txt"),
            key=lambda file: file.stat().st_mtime,
            reverse=True
        )

        return jsonify({
            "timestamp": datetime.now().isoformat(),
            "health": health,
            "services": {
                "total": len(services),
                "running": sum(
                    item["available"] for item in services
                ),
                "unavailable": sum(
                    not item["available"] for item in services
                ),
                "items": services
            },
            "alerts": alert_lines[-10:][::-1],
            "latest_report": (
                reports[0].read_text(
                    encoding="utf-8",
                    errors="replace"
                )
                if reports else None
            )
        })

    except Exception:
        logger.exception("Dashboard API failed")
        return jsonify({
            "error": "Unable to load dashboard data"
        }), 500


@app.route("/api/history")
def history_api():
    try:
        log_file = LOG_DIR / "health.log"

        if not log_file.exists():
            return jsonify({"records": []})

        lines = log_file.read_text(
            encoding="utf-8",
            errors="replace"
        ).splitlines()

        records = []

        for line in lines[-1440:]:
            parts = line.split(" | ")

            if len(parts) < 7:
                continue

            values = {}

            for part in parts[2:]:
                if "=" in part:
                    key, value = part.split("=", 1)
                    values[key] = value.rstrip("%")

            try:
                records.append({
                    "timestamp": parts[0],
                    "status": values["Status"],
                    "cpu": float(values["CPU"]),
                    "ram": float(values["RAM"]),
                    "disk": float(values["Disk"]),
                    "processes": int(values["Processes"])
                })

            except (KeyError, ValueError):
                continue

        return jsonify({"records": records})

    except Exception:
        logger.exception("History API failed")
        return jsonify({
            "error": "Unable to retrieve historical data"
        }), 500


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
