"""Smoke tests AWS examples using mocked boto3 responses."""

# ruff: noqa: E402

import importlib.util
import os
import sys
import types
from datetime import datetime
from unittest.mock import MagicMock

import pytest

# ---------------------------------------------------------------------------
# Stub boto3/botocore BEFORE loading examples.py
# ---------------------------------------------------------------------------
stub_boto3 = types.ModuleType("boto3")
stub_boto3.client = MagicMock()
stub_boto3.resource = MagicMock()
sys.modules["boto3"] = stub_boto3

stub_botocore = types.ModuleType("botocore")
stub_botocore.exceptions = types.ModuleType("botocore.exceptions")


class ClientError(Exception):
    def __init__(self, error_response, operation_name):
        self.response = error_response
        self.operation_name = operation_name
        super().__init__(operation_name)


stub_botocore.exceptions.ClientError = ClientError
sys.modules["botocore"] = stub_botocore
sys.modules["botocore.exceptions"] = stub_botocore.exceptions

# ---------------------------------------------------------------------------
# Load examples.py by path
# ---------------------------------------------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

_spec = importlib.util.spec_from_file_location(
    "aws_examples", os.path.join(HERE, "examples.py")
)
ex = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ex)

# ---------------------------------------------------------------------------
# Expected public functions
# ---------------------------------------------------------------------------
EXPECTED_PUBLIC = [
    # aws_common
    "boto3",
    "ClientError",
    "_load_env",
    "load_env",
    "client",
    "resource",
    # aws_compute
    "list_instances",
    "list_security_groups",
    "list_vpcs",
    "list_key_pairs",
    "list_lambdas",
    "invoke_lambda",
    "list_rds_instances",
    "list_rds_snapshots",
    "list_clusters",
    "list_services",
    # aws_storage_iam
    "list_buckets",
    "list_objects",
    "get_bucket_policy",
    "upload_object",
    "delete_object",
    "generate_presigned_url",
    "list_users_iam",
    "list_roles",
    "list_policies",
    "get_account_summary",
    "list_parameters",
    "get_parameter",
    "put_parameter",
    # aws_ops
    "list_alarms",
    "get_metric_statistics",
    "list_log_groups",
    "list_stacks",
    "get_stack_outputs",
    "list_hosted_zones",
    "list_records",
    # examples.py
    "main",
]


@pytest.mark.parametrize("name", EXPECTED_PUBLIC)
def test_public_function_exists(name):
    assert hasattr(ex, name), f"missing {name} in examples module"


# ---------------------------------------------------------------------------
# Helper: monkeypatch boto3.client on a target module
# ---------------------------------------------------------------------------
def _patch_client(mod, mock_client):
    """Patch boto3.client on a module to return mock_client."""
    import boto3
    boto3.client = MagicMock(return_value=mock_client)


# ---------------------------------------------------------------------------
# Tests for specific functions
# ---------------------------------------------------------------------------

def test_list_instances(capsys, monkeypatch):
    """Test list_instances returns instance list and prints ID."""
    mock_ec2 = MagicMock()
    mock_ec2.describe_instances.return_value = {
        "Reservations": [{
            "Instances": [{
                "InstanceId": "i-1234567890abcdef0",
                "State": {"Name": "running"},
                "InstanceType": "t3.micro",
                "Tags": [{"Key": "Name", "Value": "test-instance"}],
            }]
        }]
    }

    # Patch aws_common.boto3.client which is what aws_common.client uses
    import cloud.aws.aws_common as aws_common
    monkeypatch.setattr(aws_common.boto3, "client", MagicMock(return_value=mock_ec2))
    result = ex.list_instances("us-east-1")
    assert len(result) == 1
    assert result[0]["InstanceId"] == "i-1234567890abcdef0"
    out = capsys.readouterr().out
    assert "i-1234567890abcdef0" in out


def test_list_buckets(capsys):
    """Test list_buckets returns bucket list with datetime CreationDate."""
    mock_s3 = MagicMock()
    mock_s3.list_buckets.return_value = {
        "Buckets": [{
            "Name": "test-bucket",
            "CreationDate": datetime(2026, 1, 15, 12, 0, 0),
        }]
    }

    import boto3
    boto3.client = MagicMock(return_value=mock_s3)
    result = ex.list_buckets()
    assert len(result) == 1
    assert result[0]["Name"] == "test-bucket"
    out = capsys.readouterr().out
    assert "test-bucket" in out


def test_load_env(tmp_path, monkeypatch):
    """Test load_env writes FOO_SWARM_TEST=bar from .env file."""
    env_file = tmp_path / ".env"
    env_file.write_text('FOO_SWARM_TEST="bar"\n')

    monkeypatch.delenv("FOO_SWARM_TEST", raising=False)

    ex.load_env(str(env_file))
    assert os.environ["FOO_SWARM_TEST"] == "bar"
