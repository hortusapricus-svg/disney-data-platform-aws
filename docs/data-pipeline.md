# S3, Glue and Athena Pipeline

Athena does not query DynamoDB tables directly. The project pipeline is:

1. Export DynamoDB data to S3.
2. Parse DynamoDB's typed JSON export representation.
3. Flatten and normalize values (strings, numbers, booleans, timestamps).
4. Write analytics-friendly Parquet files under `processed/`.
5. Register the Parquet datasets in Glue Data Catalog (crawler or explicit DDL).
6. Query the Glue tables in Athena.

Keep `raw/`, `processed/`, `backups/` and `athena-results/` separate. Validate table names, columns and types against the actual transformed dataset before running SQL.
