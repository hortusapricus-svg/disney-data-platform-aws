# Backup implementation

The executable helper is `backup.py`. Run commands from the repository root after configuring AWS credentials and the required IAM permissions.

## 1. Create a managed full backup

```bash
python -m src.backup.backup create-backup --table Accounts
```

This calls DynamoDB `CreateBackup`. Save the returned backup ARN and check its status in the AWS console or with `DescribeBackup`.

## 2. Enable point-in-time recovery (PITR)

Do this for every table that will be exported:

```bash
python -m src.backup.backup enable-pitr --table Accounts
```

The command waits until AWS reports PITR as `ENABLED`.

## 3. Request a full export to S3

```bash
python -m src.backup.backup export --table Accounts --bucket YOUR_BUCKET --prefix backups/accounts/full --type FULL_EXPORT
```

## 4. Request an incremental export to S3

Choose a real UTC time interval after PITR is enabled. Replace the placeholders below with UTC timestamps in ISO 8601 format:

```bash
python -m src.backup.backup export --table Accounts --bucket YOUR_BUCKET --prefix backups/accounts/incremental --type INCREMENTAL_EXPORT --from-time "YYYY-MM-DDTHH:MM:SSZ" --to-time "YYYY-MM-DDTHH:MM:SSZ"
```

The default view is `NEW_AND_OLD_IMAGES`. Use `--view-type NEW_IMAGE` if only the resulting item images are required. DynamoDB validates the permitted export window and PITR availability.

## 5. Check export completion

Copy the export ARN printed by the request command:

```bash
python -m src.backup.backup describe-export --arn 'YOUR_EXPORT_ARN'
```

Exports are asynchronous. A successful request is not proof of completion; record `COMPLETED` and inspect the S3 manifest/data objects.

## Notes

- `S3_BUCKET` may be set in the environment; otherwise pass `--bucket`.
- The AWS identity needs DynamoDB backup/PITR/export permissions and permission to write exports to the destination S3 bucket.
- A managed DynamoDB backup and an S3 export are different artifacts. Keep evidence for both if the assignment requires both.
- Never commit backup objects, credentials, or real personal data to Git.
- AWS charges may apply for backups, PITR, exports and S3 storage.
