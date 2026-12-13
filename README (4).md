# Backup implementation

Implement the workflows here:
- Managed full backup: DynamoDB `CreateBackup` and `DescribeBackup`.
- Full S3 export: `ExportTableToPointInTime` with `ExportType=FULL_EXPORT`.
- Incremental S3 export: `ExportType=INCREMENTAL_EXPORT` after PITR is enabled and a valid export interval is selected.

Exports are asynchronous. Poll `DescribeExport` and record completion status. Never commit backup objects to Git.
