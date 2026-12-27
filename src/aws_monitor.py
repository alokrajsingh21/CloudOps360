
import boto3
from botocore.exceptions import ClientError, EndpointConnectionError
from datetime import datetime

AWS_REGION = "ap-southeast-2"
AWS_ENDPOINT = "http://localhost:4566"

AWS_CONFIG = {
    "region_name": AWS_REGION,
    "endpoint_url": AWS_ENDPOINT,
    "aws_access_key_id": "test",
    "aws_secret_access_key": "test",
}


def get_aws_session():
    return boto3.session.Session(region_name=AWS_REGION)


def get_aws_monitoring():

    result = {
        "connection": "Connected",
        "region": AWS_REGION,
        "checked_at": datetime.now().isoformat(),
        "ec2": [],
        "s3": [],
        "iam": [],
        "errors": [],
    }

    try:
        session = get_aws_session()

        # EC2 Monitoring
        ec2 = session.client("ec2", **AWS_CONFIG)
        response = ec2.describe_instances()

        for reservation in response.get("Reservations", []):
            for instance in reservation.get("Instances", []):

                result["ec2"].append({
                    "instance_id": instance.get("InstanceId"),
                    "state": instance.get("State", {}).get("Name"),
                    "instance_type": instance.get("InstanceType"),
                    "private_ip": instance.get("PrivateIpAddress"),
                    "public_ip": instance.get("PublicIpAddress"),
                    "availability_zone": (
                        instance.get("Placement", {}).get("AvailabilityZone")
                    ),
                    "vpc_id": instance.get("VpcId"),
                    "subnet_id": instance.get("SubnetId"),
                    "launch_time": (
                        instance.get("LaunchTime").isoformat()
                        if instance.get("LaunchTime") else None
                    ),
                })

        # S3 Monitoring
        s3 = session.client("s3", **AWS_CONFIG)
        response = s3.list_buckets()

        for bucket in response.get("Buckets", []):
            result["s3"].append({
                "bucket_name": bucket.get("Name"),
                "created_at": (
                    bucket.get("CreationDate").isoformat()
                    if bucket.get("CreationDate") else None
                ),
            })

        # IAM Monitoring
        iam = session.client("iam", **AWS_CONFIG)
        response = iam.list_users()

        for user in response.get("Users", []):
            result["iam"].append({
                "username": user.get("UserName"),
                "user_id": user.get("UserId"),
                "created_at": (
                    user.get("CreateDate").isoformat()
                    if user.get("CreateDate") else None
                ),
            })

    except EndpointConnectionError:
        result["connection"] = "Disconnected"
        result["errors"].append("Cannot connect to LocalStack.")

    except ClientError as error:
        result["connection"] = "Error"
        result["errors"].append(
            error.response.get("Error", {}).get("Message", "AWS API error")
        )

    except Exception as error:
        result["connection"] = "Error"
        result["errors"].append(str(error))

    return result


if __name__ == "__main__":
    import json
    print(json.dumps(get_aws_monitoring(), indent=4))
