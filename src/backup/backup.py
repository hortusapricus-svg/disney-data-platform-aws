"""DynamoDB backup and point-in-time export helpers.

Run from the repository root:
  python -m src.backup.backup create-backup --table Accounts
  python -m src.backup.backup enable-pitr --table Accounts
  python -m src.backup.backup export --table Accounts --bucket YOUR_BUCKET \
      --prefix backups/accounts/full --type FULL_EXPORT
  python -m src.backup.backup export --table Accounts --bucket YOUR_BUCKET \
      --prefix backups/accounts/incremental --type INCREMENTAL_EXPORT \
      --from-time "YYYY-MM-DDTHH:MM:SSZ" --to-time "YYYY-MM-DDTHH:MM:SSZ"

The commands request AWS operations; they do not create or access resources
until run with valid AWS credentials and permissions.
"""
import argparse
import time
from datetime import datetime, timezone

from src.utils.aws_clients import dynamodb_client
from src.utils.config import settings


def _parse_time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise argparse.ArgumentTypeError("Timestamp must include a timezone, e.g. Z.")
    return parsed.astimezone(timezone.utc)


def create_managed_backup(table_name: str) -> dict:
    client = dynamodb_client()
    response = client.create_backup(
        TableName=table_name,
        BackupName=f"{table_name}-{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}",
    )
    backup = response["BackupDetails"]
    print(f"Backup ARN: {backup['BackupArn']}")
    print(f"Backup status: {backup.get('BackupStatus', 'CREATING')}")
    return backup


def enable_point_in_time_recovery(table_name: str, wait: bool = True,
                                  timeout_seconds: int = 900) -> dict:
    client = dynamodb_client()
    client.update_continuous_backups(
        TableName=table_name,
        PointInTimeRecoverySpecification={"PointInTimeRecoveryEnabled": True},
    )
    deadline = time.monotonic() + timeout_seconds
    while True:
        response = client.describe_continuous_backups(TableName=table_name)
        description = response["ContinuousBackupsDescription"]
        pitr = description.get("PointInTimeRecoveryDescription", {})
        status = pitr.get("PointInTimeRecoveryStatus", "ENABLING")
        print(f"PITR status for {table_name}: {status}")
        if status == "ENABLED" or not wait:
            return description
        if status == "DISABLED":
            raise RuntimeError(f"PITR remains DISABLED for {table_name}.")
        if time.monotonic() >= deadline:
            raise TimeoutError(f"Timed out waiting for PITR on {table_name}.")
        time.sleep(15)


def request_export(table_name: str, bucket: str, prefix: str,
                   export_type: str, from_time: datetime | None = None,
                   to_time: datetime | None = None,
                   view_type: str = "NEW_AND_OLD_IMAGES") -> dict:
    if not bucket:
        raise ValueError("S3 bucket is required (pass --bucket or set S3_BUCKET).")
    if export_type not in {"FULL_EXPORT", "INCREMENTAL_EXPORT"}:
        raise ValueError("Export type must be FULL_EXPORT or INCREMENTAL_EXPORT.")

    client = dynamodb_client()
    table = client.describe_table(TableName=table_name)["Table"]
    args = {
        "TableArn": table["TableArn"],
        "S3Bucket": bucket,
        "S3Prefix": prefix.strip("/"),
        "ExportFormat": "DYNAMODB_JSON",
        "ExportType": export_type,
    }

    if export_type == "INCREMENTAL_EXPORT":
        if from_time is None or to_time is None:
            raise ValueError("Incremental export requires --from-time and --to-time.")
        if to_time <= from_time:
            raise ValueError("--to-time must be later than --from-time.")
        if to_time > datetime.now(timezone.utc):
            raise ValueError("--to-time cannot be in the future.")
        if view_type not in {"NEW_IMAGE", "NEW_AND_OLD_IMAGES"}:
            raise ValueError("Invalid incremental export view type.")
        args["IncrementalExportSpecification"] = {
            "ExportFromTime": from_time,
            "ExportToTime": to_time,
            "ExportViewType": view_type,
        }
    elif from_time is not None or to_time is not None:
        raise ValueError("Time range arguments are only valid for incremental exports.")

    response = client.export_table_to_point_in_time(**args)
    description = response["ExportDescription"]
    print(f"Export ARN: {description['ExportArn']}")
    print(f"Export status: {description.get('ExportStatus', 'IN_PROGRESS')}")
    print(f"S3 destination: s3://{bucket}/{prefix.strip('/')}/")
    return description


def describe_export(export_arn: str) -> dict:
    response = dynamodb_client().describe_export(ExportArn=export_arn)
    description = response["ExportDescription"]
    print(f"Export status: {description.get('ExportStatus')}")
    print(f"Exported item count: {description.get('ItemCount', 'not available yet')}")
    print(f"Exported bytes: {description.get('BilledSizeBytes', 'not available yet')}")
    if description.get("FailureCode"):
        print(f"Failure: {description['FailureCode']} - {description.get('FailureMessage', '')}")
    return description


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="DynamoDB backup and S3 export utility")
    commands = parser.add_subparsers(dest="command", required=True)

    backup = commands.add_parser("create-backup", help="Create a managed on-demand backup")
    backup.add_argument("--table", required=True)

    pitr = commands.add_parser("enable-pitr", help="Enable point-in-time recovery")
    pitr.add_argument("--table", required=True)
    pitr.add_argument("--no-wait", action="store_true")

    export = commands.add_parser("export", help="Request a full or incremental S3 export")
    export.add_argument("--table", required=True)
    export.add_argument("--bucket", default=settings.s3_bucket)
    export.add_argument("--prefix", required=True)
    export.add_argument("--type", dest="export_type",
                        choices=["FULL_EXPORT", "INCREMENTAL_EXPORT"], required=True)
    export.add_argument("--from-time", type=_parse_time)
    export.add_argument("--to-time", type=_parse_time)
    export.add_argument("--view-type", choices=["NEW_IMAGE", "NEW_AND_OLD_IMAGES"],
                        default="NEW_AND_OLD_IMAGES")

    describe = commands.add_parser("describe-export", help="Check an export's status")
    describe.add_argument("--arn", required=True)
    return parser


def main() -> None:
    args = _build_parser().parse_args()
    if args.command == "create-backup":
        create_managed_backup(args.table)
    elif args.command == "enable-pitr":
        enable_point_in_time_recovery(args.table, wait=not args.no_wait)
    elif args.command == "export":
        request_export(args.table, args.bucket, args.prefix, args.export_type,
                       args.from_time, args.to_time, args.view_type)
    elif args.command == "describe-export":
        describe_export(args.arn)


if __name__ == "__main__":
    main()
