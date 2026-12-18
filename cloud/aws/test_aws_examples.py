"""Smoke tests for AWS boto3 examples using moto mocks."""

import os
import sys

import boto3
import pytest
from moto import mock_aws

# Add the stash root to path so cloud.aws can be imported
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import cloud.aws.examples as examples


@pytest.fixture
def aws_credentials():
    """Mocked AWS Credentials for moto."""
    os.environ["AWS_ACCESS_KEY_ID"] = "testing"
    os.environ["AWS_SECRET_ACCESS_KEY"] = "testing"
    os.environ["AWS_SECURITY_TOKEN"] = "testing"
    os.environ["AWS_SESSION_TOKEN"] = "testing"
    os.environ["AWS_REGION"] = "us-east-1"


@pytest.fixture
def ec2_client(aws_credentials):
    with mock_aws():
        yield boto3.client("ec2", region_name="us-east-1")


@pytest.fixture
def s3_client(aws_credentials):
    with mock_aws():
        yield boto3.client("s3", region_name="us-east-1")


@pytest.fixture
def iam_client(aws_credentials):
    with mock_aws():
        yield boto3.client("iam", region_name="us-east-1")


@pytest.fixture
def lambda_client(aws_credentials):
    with mock_aws():
        yield boto3.client("lambda", region_name="us-east-1")


@pytest.fixture
def iam_client(aws_credentials):
    with mock_aws():
        yield boto3.client("iam", region_name="us-east-1")


# ── EC2 Tests ────────────────────────────────────────────────────────────────

def test_list_instances(ec2_client, capsys):
    ec2_client.run_instances(ImageId="ami-12345", MinCount=1, MaxCount=1)
    result = examples.list_instances("us-east-1")
    assert len(result) == 1
    assert result[0]["InstanceId"].startswith("i-")
    captured = capsys.readouterr()
    assert "EC2 Instances" in captured.out


def test_list_vpcs(ec2_client, capsys):
    # moto creates a default VPC, so we create one more and check for it
    ec2_client.create_vpc(CidrBlock="10.0.0.0/16")
    result = examples.list_vpcs("us-east-1")
    assert len(result) >= 2  # default VPC + our new one
    found = any(v["CidrBlock"] == "10.0.0.0/16" for v in result)
    assert found, "Our created VPC should be in the list"
    captured = capsys.readouterr()
    assert "VPCs" in captured.out


def test_list_security_groups(ec2_client, capsys):
    # moto creates default SGs for default VPCs
    vpc = ec2_client.create_vpc(CidrBlock="10.0.0.0/16")
    ec2_client.create_security_group(
        GroupName="test-sg", Description="Test SG", VpcId=vpc["Vpc"]["VpcId"]
    )
    result = examples.list_security_groups("us-east-1")
    assert len(result) >= 3  # 2 default SGs + our new one
    found = any(sg["GroupName"] == "test-sg" for sg in result)
    assert found, "Our created security group should be in the list"
    captured = capsys.readouterr()
    assert "Security Groups" in captured.out


def test_list_key_pairs(ec2_client, capsys):
    ec2_client.create_key_pair(KeyName="test-key")
    result = examples.list_key_pairs("us-east-1")
    assert len(result) == 1
    assert result[0]["KeyName"] == "test-key"
    captured = capsys.readouterr()
    assert "Key Pairs" in captured.out


# ── S3 Tests ─────────────────────────────────────────────────────────────────

def test_list_buckets(s3_client, capsys):
    s3_client.create_bucket(Bucket="test-bucket")
    result = examples.list_buckets()
    assert len(result) == 1
    assert result[0]["Name"] == "test-bucket"
    captured = capsys.readouterr()
    assert "S3 Buckets" in captured.out


def test_list_objects(s3_client, capsys):
    s3_client.create_bucket(Bucket="test-bucket")
    s3_client.put_object(Bucket="test-bucket", Key="test-key", Body=b"test content")
    result = examples.list_objects("test-bucket")
    assert len(result) == 1
    assert result[0]["Key"] == "test-key"
    captured = capsys.readouterr()
    assert "S3 Objects" in captured.out


def test_get_bucket_policy(s3_client, capsys):
    s3_client.create_bucket(Bucket="test-bucket")
    result = examples.get_bucket_policy("test-bucket")
    assert result is None
    captured = capsys.readouterr()
    assert "no policy attached" in captured.out


# ── IAM Tests ────────────────────────────────────────────────────────────────

def test_get_account_summary(iam_client, capsys):
    result = examples.get_account_summary()
    assert "Users" in result
    assert "Roles" in result
    captured = capsys.readouterr()
    assert "IAM Account Summary" in captured.out


def test_list_users_iam(iam_client, capsys):
    iam_client.create_user(UserName="test-user")
    result = examples.list_users_iam()
    assert len(result) == 1
    assert result[0]["UserName"] == "test-user"
    captured = capsys.readouterr()
    assert "IAM Users" in captured.out


def test_list_roles(iam_client, capsys):
    iam_client.create_role(
        RoleName="test-role",
        AssumeRolePolicyDocument="{\"Version\":\"2012-10-17\",\"Statement\":[]}",
    )
    result = examples.list_roles()
    assert len(result) == 1
    assert result[0]["RoleName"] == "test-role"
    captured = capsys.readouterr()
    assert "IAM Roles" in captured.out


def test_list_policies(iam_client, capsys):
    result = examples.list_policies(scope="Local")
    assert isinstance(result, list)
    captured = capsys.readouterr()
    assert "IAM Policies" in captured.out


# ── Lambda Tests ─────────────────────────────────────────────────────────────

def test_list_lambdas(lambda_client, capsys):
    # moto doesn't validate IAM roles for Lambda, so we just check the empty list case
    result = examples.list_lambdas("us-east-1")
    assert isinstance(result, list)
    captured = capsys.readouterr()
    assert "Lambda Functions" in captured.out


def test_list_lambdas_with_function(lambda_client, iam_client, capsys):
    # Create a role first, then a function
    role = iam_client.create_role(
        RoleName="lambda-role",
        AssumeRolePolicyDocument="""{
            "Version": "2012-10-17",
            "Statement": [{
                "Effect": "Allow",
                "Principal": {"Service": "lambda.amazonaws.com"},
                "Action": "sts:AssumeRole"
            }]
        }""",
    )
    lambda_client.create_function(
        FunctionName="test-func",
        Runtime="python3.9",
        Role=role["Role"]["Arn"],
        Handler="lambda_function.lambda_handler",
        Code={"ZipFile": b"fake zip"},
    )
    result = examples.list_lambdas("us-east-1")
    assert len(result) == 1
    assert result[0]["FunctionName"] == "test-func"
    captured = capsys.readouterr()
    assert "Lambda Functions" in captured.out


if __name__ == "__main__":
    pytest.main([__file__, "-v"])