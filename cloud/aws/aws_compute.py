"""
Compute service examples: EC2, Lambda, RDS, ECS.
"""

import json

from aws_common import client

# ---------------------------------------------------------------------------
# EC2
# ---------------------------------------------------------------------------


def list_instances(region: str, max_results: int = 20) -> list[dict]:
    """EC2: describe all instances"""
    ec2 = client("ec2", region)
    resp = ec2.describe_instances(MaxResults=max_results)
    instances = [i for r in resp["Reservations"] for i in r["Instances"]]
    print(f"\n[EC2 Instances] {region}  {len(instances)} returned:")
    for i in instances:
        name = next((t["Value"] for t in i.get("Tags", []) if t["Key"] == "Name"), "—")
        print(f"  {i['InstanceId']}  [{i['State']['Name']:10s}]  "
              f"{i['InstanceType']:14s}  {name}")
    return instances


def list_security_groups(region: str) -> list[dict]:
    """EC2: list security groups"""
    ec2 = client("ec2", region)
    sgs = ec2.describe_security_groups()["SecurityGroups"]
    print(f"\n[Security Groups] {region}  {len(sgs)} returned:")
    for sg in sgs[:15]:
        print(f"  {sg['GroupId']}  {sg['GroupName']:30s}  {sg.get('Description','')[:40]}")
    return sgs


def list_vpcs(region: str) -> list[dict]:
    """EC2: list VPCs"""
    ec2 = client("ec2", region)
    vpcs = ec2.describe_vpcs()["Vpcs"]
    print(f"\n[VPCs] {region}  {len(vpcs)} returned:")
    for vpc in vpcs:
        name = next((t["Value"] for t in vpc.get("Tags", []) if t["Key"] == "Name"), "—")
        default = " [default]" if vpc.get("IsDefault") else ""
        print(f"  {vpc['VpcId']}  {vpc['CidrBlock']}  {name}{default}")
    return vpcs


def list_key_pairs(region: str) -> list[dict]:
    """EC2: list key pairs"""
    ec2 = client("ec2", region)
    keys = ec2.describe_key_pairs()["KeyPairs"]
    print(f"\n[Key Pairs] {region}  {len(keys)} returned:")
    for k in keys:
        print(f"  {k['KeyPairId']}  {k['KeyName']}  ({k.get('KeyType','?')})")
    return keys


# ---------------------------------------------------------------------------
# Lambda
# ---------------------------------------------------------------------------


def list_lambdas(region: str) -> list[dict]:
    """Lambda: list all functions"""
    lam = client("lambda", region)
    paginator = lam.get_paginator("list_functions")
    functions = [f for page in paginator.paginate() for f in page["Functions"]]
    print(f"\n[Lambda Functions] {region}  {len(functions)} returned:")
    for f in functions[:20]:
        print(f"  {f['FunctionName']:40s}  [{f['Runtime']:12s}]  "
              f"{f['MemorySize']}MB  {f.get('LastModified','?')[:10]}")
    return functions


def invoke_lambda(region: str, function_name: str,
                  payload: dict | None = None,
                  invocation_type: str = "RequestResponse") -> dict:
    """Lambda: invoke a function
    invocation_type: RequestResponse | Event | DryRun
    """
    lam = client("lambda", region)
    resp = lam.invoke(
        FunctionName=function_name,
        InvocationType=invocation_type,
        Payload=json.dumps(payload or {}).encode(),
    )
    status = resp["StatusCode"]
    result = json.loads(resp["Payload"].read()) if invocation_type == "RequestResponse" else {}
    print(f"\n[Lambda Invoke] {function_name}  status={status}")
    if result:
        print(f"  response: {str(result)[:100]}")
    return result


# ---------------------------------------------------------------------------
# RDS
# ---------------------------------------------------------------------------


def list_rds_instances(region: str) -> list[dict]:
    """RDS: list DB instances"""
    rds = client("rds", region)
    instances = rds.describe_db_instances()["DBInstances"]
    print(f"\n[RDS Instances] {region}  {len(instances)} returned:")
    for db in instances:
        print(f"  {db['DBInstanceIdentifier']:30s}  [{db['DBInstanceStatus']:12s}]  "
              f"{db['DBInstanceClass']}  {db['Engine']}")
    return instances


def list_rds_snapshots(region: str, max_results: int = 10) -> list[dict]:
    """RDS: list DB snapshots"""
    rds = client("rds", region)
    snaps = rds.describe_db_snapshots(MaxRecords=max_results)["DBSnapshots"]
    print(f"\n[RDS Snapshots] {region}  {len(snaps)} returned:")
    for s in snaps:
        print(f"  {s['DBSnapshotIdentifier']:40s}  [{s['Status']}]  "
              f"{s.get('SnapshotCreateTime','?')}")
    return snaps


# ---------------------------------------------------------------------------
# ECS
# ---------------------------------------------------------------------------


def list_clusters(region: str) -> list[str]:
    """ECS: list cluster ARNs"""
    ecs = client("ecs", region)
    arns = ecs.list_clusters()["clusterArns"]
    print(f"\n[ECS Clusters] {region}  {len(arns)} returned:")
    for arn in arns:
        print(f"  {arn.split('/')[-1]}")
    return arns


def list_services(region: str, cluster: str) -> list[str]:
    """ECS: list services in a cluster"""
    ecs = client("ecs", region)
    arns = ecs.list_services(cluster=cluster)["serviceArns"]
    if arns:
        details = ecs.describe_services(cluster=cluster, services=arns)["services"]
        print(f"\n[ECS Services] {cluster}  {len(details)} returned:")
        for svc in details:
            print(f"  {svc['serviceName']:40s}  [{svc['status']:8s}]  "
                  f"desired={svc['desiredCount']} running={svc['runningCount']}")
    return arns
