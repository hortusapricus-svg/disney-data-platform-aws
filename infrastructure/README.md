# IAM Guidance

Use IAM Identity Center or short-lived role credentials. Grant least-privilege permissions for the current stage and scope resource ARNs to the project tables and bucket.

Permission areas may include DynamoDB table/index read-write, table management, backup/export, PITR and TTL; S3 list/get/put for project prefixes; Glue catalog operations; and Athena query execution/results. Add `iam:PassRole` only if a service integration explicitly requires it, and constrain the role ARN.

Do not use root credentials or commit access keys. Avoid broad administrator permissions as a shortcut.
