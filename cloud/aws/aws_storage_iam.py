"""
Storage and IAM service examples: S3, IAM, SSM.
"""


from aws_common import ClientError, boto3, client

# ---------------------------------------------------------------------------
# S3
# ---------------------------------------------------------------------------


def list_buckets() -> list[dict]:
    """S3: list all buckets (global)"""
    s3 = boto3.client("s3")
    buckets = s3.list_buckets().get("Buckets", [])
    print(f"\n[S3 Buckets]  {len(buckets)} returned:")
    for b in buckets:
        print(f"  {b['Name']:40s}  created={b['CreationDate'].strftime('%Y-%m-%d')}")
    return buckets


def list_objects(bucket: str, prefix: str = "", max_keys: int = 50) -> list[dict]:
    """S3: list objects in a bucket"""
    s3 = boto3.client("s3")
    resp = s3.list_objects_v2(Bucket=bucket, Prefix=prefix, MaxKeys=max_keys)
    objs = resp.get("Contents", [])
    print(f"\n[S3 Objects]  s3://{bucket}/{prefix}  {len(objs)} returned:")
    for o in objs:
        print(f"  {o['Key']:60s}  {o['Size']:>10d}B  {o['LastModified'].strftime('%Y-%m-%d')}")
    return objs


def get_bucket_policy(bucket: str) -> dict | None:
    """S3: get bucket policy"""
    s3 = boto3.client("s3")
    try:
        policy = s3.get_bucket_policy(Bucket=bucket)
        print(f"\n[Bucket Policy]  {bucket}:")
        print(f"  {policy['Policy'][:200]}...")
        return policy["Policy"]
    except ClientError as e:
        if e.response["Error"]["Code"] == "NoSuchBucketPolicy":
            print(f"\n[Bucket Policy]  {bucket}:  (none)")
            return None
        raise


def upload_object(bucket: str, key: str, content: str | bytes) -> None:
    """S3: upload an object"""
    s3 = boto3.client("s3")
    s3.put_object(Bucket=bucket, Key=key, Body=content if isinstance(content, bytes) else content.encode())
    print(f"\n[S3 Upload]  s3://{bucket}/{key}")


def delete_object(bucket: str, key: str) -> None:
    """S3: delete an object"""
    s3 = boto3.client("s3")
    s3.delete_object(Bucket=bucket, Key=key)
    print(f"\n[S3 Delete]  s3://{bucket}/{key}")


def generate_presigned_url(bucket: str, key: str, expires_in: int = 3600) -> str:
    """S3: generate presigned GET URL"""
    s3 = boto3.client("s3")
    url = s3.generate_presigned_url(
        "get_object",
        Params={"Bucket": bucket, "Key": key},
        ExpiresIn=expires_in,
    )
    print(f"\n[Presigned URL]  s3://{bucket}/{key}  (expires {expires_in}s)")
    print(f"  {url[:80]}...")
    return url


# ---------------------------------------------------------------------------
# IAM
# ---------------------------------------------------------------------------


def list_users_iam() -> list[dict]:
    """IAM: list all users"""
    iam = boto3.client("iam")
    paginator = iam.get_paginator("list_users")
    users = [u for page in paginator.paginate() for u in page["Users"]]
    print(f"\n[IAM Users]  {len(users)} returned:")
    for u in users[:20]:
        print(f"  {u['UserId']}  {u['UserName']:30s}  created {u['CreateDate'].strftime('%Y-%m-%d')}")
    return users


def list_roles() -> list[dict]:
    """IAM: list roles"""
    iam = boto3.client("iam")
    paginator = iam.get_paginator("list_roles")
    roles = [r for page in paginator.paginate() for r in page["Roles"]]
    print(f"\n[IAM Roles]  {len(roles)} returned:")
    for r in roles[:20]:
        print(f"  {r['RoleId']}  {r['RoleName']:40s}  {r.get('Arn','')[:60]}")
    return roles


def list_policies(scope: str = "All") -> list[dict]:
    """IAM: list policies (All | AWS | Local)"""
    iam = boto3.client("iam")
    paginator = iam.get_paginator("list_policies")
    policies = [p for page in paginator.paginate(Scope=scope) for p in page["Policies"]]
    print(f"\n[IAM Policies]  scope={scope}  {len(policies)} returned:")
    for p in policies[:20]:
        print(f"  {p['PolicyName']:40s}  [{p['PolicyId']}]  {p.get('Arn','')[:60]}")
    return policies


def get_account_summary() -> dict:
    """IAM: get account summary"""
    iam = boto3.client("iam")
    summary = iam.get_account_summary()["SummaryMap"]
    print("\n[IAM Account Summary]")
    for k, v in sorted(summary.items()):
        print(f"  {k}: {v}")
    return summary


# ---------------------------------------------------------------------------
# SSM (Parameter Store)
# ---------------------------------------------------------------------------


def list_parameters(region: str, max_results: int = 50) -> list[dict]:
    """SSM: list parameters"""
    ssm = client("ssm", region)
    paginator = ssm.get_paginator("describe_parameters")
    params = [p for page in paginator.paginate() for p in page["Parameters"]]
    print(f"\n[SSM Parameters] {region}  {len(params)} returned:")
    for p in params[:20]:
        print(f"  {p['Name']:60s}  [{p['Type']}]")
    return params


def get_parameter(region: str, name: str, decrypt: bool = True) -> str:
    """SSM: get single value"""
    ssm = client("ssm", region)
    resp = ssm.get_parameter(Name=name, WithDecryption=decrypt)
    value = resp["Parameter"]["Value"]
    param_type = resp["Parameter"]["Type"]
    display = "***" if param_type == "SecureString" else value[:60]
    print(f"\n[SSM Parameter]  {name}  [{param_type}]  value={display}")
    return value


def put_parameter(region: str, name: str, value: str,
                  param_type: str = "SecureString",
                  description: str = "") -> None:
    """SSM: create or update parameter"""
    ssm = client("ssm", region)
    ssm.put_parameter(
        Name=name, Value=value, Type=param_type,
        Description=description, Overwrite=True,
    )
    print(f"\n[SSM Put]  {name}  [{param_type}]")
