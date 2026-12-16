"""
AWS boto3 Examples
Covers: EC2, S3, IAM, SSM, CloudWatch, Lambda, RDS, ECS, Route53, CloudFormation

Auth: AWS_ACCESS_KEY_ID + AWS_SECRET_ACCESS_KEY (or AWS_PROFILE named profiles)
AWS_REGION (default: us-east-1)
Docs: https://boto3.amazonaws.com/v1/documentation/api/latest/index.html

Usage:
# Read-only demo (lists resources across services):
python cloud/aws/examples.py

# Target specific region:
python cloud/aws/examples.py --region us-west-2

# Include operations:
python cloud/aws/examples.py --demo-write --bucket my-unique-bucket-name
"""

import argparse
import os
import sys

from aws_common import (
    ClientError,  # noqa: F401 (re-exported)
    _load_env,  # noqa: F401 (re-exported)
    boto3,  # noqa: F401 (re-exported)
    client,  # noqa: F401 (re-exported)
    load_env,  # noqa: F401 (re-exported)
    resource,  # noqa: F401 (re-exported)
)
from aws_compute import (
    invoke_lambda,  # noqa: F401 (re-exported)
    list_clusters,
    list_instances,
    list_key_pairs,
    list_lambdas,
    list_rds_instances,
    list_rds_snapshots,  # noqa: F401 (re-exported)
    list_security_groups,
    list_services,
    list_vpcs,
)
from aws_ops import (
    get_metric_statistics,
    get_stack_outputs,  # noqa: F401 (re-exported)
    list_alarms,
    list_hosted_zones,
    list_log_groups,
    list_records,
    list_stacks,
)
from aws_storage_iam import (
    delete_object,
    generate_presigned_url,
    get_account_summary,
    get_bucket_policy,
    get_parameter,  # noqa: F401 (re-exported)
    list_buckets,
    list_objects,  # noqa: F401 (re-exported)
    list_parameters,
    list_policies,
    list_roles,
    list_users_iam,
    put_parameter,  # noqa: F401 (re-exported)
    upload_object,
)

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_CLOUD_DIR = os.path.dirname(_SCRIPT_DIR)

# Ensure sibling imports work both when run as script and when loaded by path
sys.path.insert(0, _SCRIPT_DIR)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="AWS boto3 examples — read-only demo by default",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("--region", default="us-east-1", help="AWS region (default: us-east-1)")
    parser.add_argument("--demo-write", action="store_true", help="Enable write operations (S3, SSM)")
    parser.add_argument("--bucket", help="S3 bucket for write demo (or set AWS_S3_BUCKET)")
    args = parser.parse_args()

    region = args.region

    # EC2
    print(f"\n{'='*60}")
    print("Compute")
    print(f"{'='*60}")
    list_instances(region)
    list_security_groups(region)
    list_vpcs(region)
    list_key_pairs(region)

    # S3
    print(f"\n{'='*60}")
    print("Storage")
    print(f"{'='*60}")
    list_buckets()

    # IAM
    print(f"\n{'='*60}")
    print("Identity")
    print(f"{'='*60}")
    get_account_summary()
    list_users_iam()
    list_roles()
    list_policies(scope="Local")

    # SSM
    print(f"\n{'='*60}")
    print("Parameter Store")
    print(f"{'='*60}")
    list_parameters(region)

    # CloudWatch
    print(f"\n{'='*60}")
    print("CloudWatch")
    print(f"{'='*60}")
    list_alarms(region)
    list_log_groups(region)
    get_metric_statistics(region, "AWS/EC2", "CPUUtilization")

    # Lambda
    print(f"\n{'='*60}")
    print("Lambda")
    print(f"{'='*60}")
    list_lambdas(region)

    # RDS
    print(f"\n{'='*60}")
    print("RDS")
    print(f"{'='*60}")
    list_rds_instances(region)

    # ECS
    print(f"\n{'='*60}")
    print("ECS")
    print(f"{'='*60}")
    cluster_arns = list_clusters(region)
    if cluster_arns:
        list_services(region, cluster_arns[0])

    # CloudFormation
    print(f"\n{'='*60}")
    print("CloudFormation")
    print(f"{'='*60}")
    list_stacks(region)

    # Route 53
    print(f"\n{'='*60}")
    print("Route 53")
    print(f"{'='*60}")
    zones = list_hosted_zones()
    if zones:
        list_records(zones[0]["Id"].split("/")[-1])

    # Write operations (opt-in)
    if args.demo_write:
        print(f"\n{'='*60}")
        print("Write Operations")
        print(f"{'='*60}")

        bucket = args.bucket or os.environ.get("AWS_S3_BUCKET", "")
        if not bucket:
            print("\n[Write] Set AWS_S3_BUCKET or pass --bucket to test S3 writes")
        else:
            key = "examples-test/test-object.txt"
            upload_object(bucket, key, content="Hello from cloud/aws/examples.py")
            generate_presigned_url(bucket, key)
            get_bucket_policy(bucket)
            import time
            time.sleep(1)
            delete_object(bucket, key)

    return 0


if __name__ == "__main__":
    sys.exit(main())
