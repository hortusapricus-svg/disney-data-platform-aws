# Architecture

1. Python/boto3 creates DynamoDB tables and writes synthetic records.
2. DynamoDB stores operational data.
3. Full backups and full/incremental exports protect and extract data.
4. S3 stores raw exports and curated analytics datasets.
5. A transformation step parses DynamoDB typed JSON and writes Parquet.
6. AWS Glue Data Catalog registers curated datasets.
7. Athena executes SQL analytics.

## S3 prefix convention
```text
s3://<bucket>/
  backups/full/<table>/<export-id>/
  backups/incremental/<table>/<time-range>/<export-id>/
  raw/dynamodb/<table>/export_date=YYYY-MM-DD/
  processed/<table>/
  athena-results/
  evidence/
```

Keep backup artifacts separate from analytics-ready datasets. Raw exports should remain immutable; transformed Parquet belongs under `processed/`.
