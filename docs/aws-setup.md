# AWS Setup

1. Use a dedicated AWS account/project environment and one Region.
2. Install AWS CLI v2 and Python 3.11+.
3. Authenticate with IAM Identity Center or a named CLI profile. Avoid root access keys.
4. Verify identity with `aws sts get-caller-identity`.
5. Create a globally unique S3 bucket, e.g. `disney-data-platform-<unique-suffix>`.
6. Enable S3 Block Public Access and default encryption. Enable versioning if demonstrating object version history.
7. Create DynamoDB tables with on-demand billing; wait for tables and GSIs to become ACTIVE.
8. Enable PITR on tables used for incremental export and configure TTL on Sessions using `ExpiresAt`.
9. Create Glue database `disney_analytics`.
10. Configure an Athena workgroup output location such as `s3://<bucket>/athena-results/`.

## Cost and cleanup
DynamoDB, PITR, backups, S3 storage/requests, Glue and Athena may incur charges. Athena charges are based on data scanned. Use Parquet and small test datasets. Preserve evidence, then delete test resources and S3 object versions when finished.
