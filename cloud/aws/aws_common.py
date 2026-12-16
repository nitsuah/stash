"""
Common utilities for AWS examples.
"""

import os
import sys

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_CLOUD_DIR = os.path.dirname(_SCRIPT_DIR)

try:
    import boto3
    from botocore.exceptions import ClientError  # noqa: F401 (re-exported)
except ImportError:
    print("ERROR: boto3 not installed. Run: pip install boto3", file=sys.stderr)
    sys.exit(1)


def _load_env(path: str) -> None:
    if not os.path.exists(path):
        return
    try:
        from dotenv import load_dotenv  # type: ignore
        load_dotenv(path, override=False)
        return
    except ImportError:
        pass
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, val = line.partition("=")
            os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))


def load_env(env_file: str | None = None) -> None:
    for p in [env_file,
              os.path.join(_SCRIPT_DIR, ".env"),
              os.path.join(_CLOUD_DIR, ".env")]:
        if p and os.path.exists(p):
            _load_env(p)
            return


def client(service: str, region: str) -> "boto3.client":
    return boto3.client(service, region_name=region)


def resource(service: str, region: str) -> "boto3.resource":
    return boto3.resource(service, region_name=region)
