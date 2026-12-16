"""
Operations service examples: CloudWatch, CloudFormation, Route53.
"""


from aws_common import boto3, client

# ---------------------------------------------------------------------------
# CloudWatch
# ---------------------------------------------------------------------------


def list_alarms(region: str, max_results: int = 20) -> list[dict]:
    """CloudWatch: list metric alarms"""
    cw = client("cloudwatch", region)
    alarms = cw.describe_alarms(MaxRecords=max_results)["MetricAlarms"]
    print(f"\n[CloudWatch Alarms] {region}  {len(alarms)} returned:")
    for a in alarms:
        print(f"  [{a['StateValue']:10s}]  {a['AlarmName'][:55]}")
    return alarms


def get_metric_statistics(region: str, namespace: str, metric_name: str,
                          dimensions: list[dict] | None = None,
                          period: int = 300, lookback_seconds: int = 3600) -> dict:
    """CloudWatch: get metric statistics"""
    cw = client("cloudwatch", region)
    import time
    end = int(time.time())
    start = end - lookback_seconds
    resp = cw.get_metric_statistics(
        Namespace=namespace,
        MetricName=metric_name,
        Dimensions=dimensions or [],
        StartTime=start,
        EndTime=end,
        Period=period,
        Statistics=["Average", "Maximum", "Minimum"],
    )
    points = sorted(resp["Datapoints"], key=lambda d: d["Timestamp"])
    print(f"\n[CloudWatch Metric]  {namespace}/{metric_name}  "
          f"period={period}s  last {lookback_seconds}s  {len(points)} points:")
    for p in points:
        print(f"  {p['Timestamp'].strftime('%H:%M:%S')}  "
              f"avg={p.get('Average',0):.2f}  max={p.get('Maximum',0):.2f}  "
              f"min={p.get('Minimum',0):.2f}")
    return resp


def list_log_groups(region: str, max_results: int = 20) -> list[dict]:
    """CloudWatch Logs: list log groups"""
    logs = client("logs", region)
    groups = logs.describe_log_groups(limit=max_results)["logGroups"]
    print(f"\n[CloudWatch Log Groups] {region}  {len(groups)} returned:")
    for g in groups:
        print(f"  {g['logGroupName']:50s}  "
              f"stored={g.get('storedBytes',0)/1024/1024:.1f}MiB  "
              f"retention={g.get('retentionInDays','never')}")
    return groups


# ---------------------------------------------------------------------------
# CloudFormation
# ---------------------------------------------------------------------------


def list_stacks(region: str, status_filter: list[str] | None = None) -> list[dict]:
    """CloudFormation: list stacks"""
    cfn = client("cloudformation", region)
    filters = status_filter or [
        "CREATE_COMPLETE", "UPDATE_COMPLETE", "ROLLBACK_COMPLETE"
    ]
    stacks = cfn.list_stacks(StackStatusFilter=filters)["StackSummaries"]
    print(f"\n[CloudFormation Stacks] {region}  {len(stacks)} returned:")
    for s in stacks[:20]:
        print(f"  {s['StackName']:40s}  [{s['StackStatus']}]")
    return stacks


def get_stack_outputs(region: str, stack_name: str) -> list[dict]:
    """CloudFormation: get stack outputs"""
    cfn = client("cloudformation", region)
    stack = cfn.describe_stacks(StackName=stack_name)["Stacks"][0]
    outputs = stack.get("Outputs", [])
    print(f"\n[Stack Outputs]  {stack_name}:")
    for o in outputs:
        print(f"  {o['OutputKey']:30s}  {o['OutputValue'][:60]}")
    return outputs


# ---------------------------------------------------------------------------
# Route 53
# ---------------------------------------------------------------------------


def list_hosted_zones() -> list[dict]:
    """Route 53: list hosted zones (global)"""
    r53 = boto3.client("route53")
    zones = r53.list_hosted_zones()["HostedZones"]
    print(f"\n[Route53 Hosted Zones]  {len(zones)} returned:")
    for z in zones:
        private = " [private]" if z["Config"]["PrivateZone"] else ""
        print(f"  {z['Id'].split('/')[-1]}  {z['Name']}{private}  "
              f"records={z['ResourceRecordSetCount']}")
    return zones


def list_records(zone_id: str, max_results: int = 20) -> list[dict]:
    """Route 53: list records in a hosted zone"""
    r53 = boto3.client("route53")
    records = r53.list_resource_record_sets(HostedZoneId=zone_id, MaxItems=str(max_results))["ResourceRecordSets"]
    print(f"\n[Route53 Records]  {zone_id}  {len(records)} returned:")
    for r in records:
        vals = r.get("ResourceRecords", [])
        val_str = ", ".join(v["Value"][:40] for v in vals[:3])
        if len(vals) > 3:
            val_str += f" ... ({len(vals)} total)"
        print(f"  {r['Name']:50s}  [{r['Type']:5s}]  {val_str}")
    return records
