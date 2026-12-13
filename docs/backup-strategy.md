# Backup Strategy

## Managed full backup
DynamoDB on-demand backup is a managed backup retained by DynamoDB. Create it with:

```bash
python -m src.backup.backup create-backup --table Accounts
```

Record the backup ARN, table, creation time and final status.

## Full export to S3
A DynamoDB export writes a point-in-time table snapshot to S3. Enable PITR first, then request a full export:

```bash
python -m src.backup.backup enable-pitr --table Accounts
python -m src.backup.backup export --table Accounts --bucket YOUR_BUCKET --prefix backups/accounts/full --type FULL_EXPORT
```

## Incremental export
DynamoDB native incremental export to S3 requires PITR and a valid time interval. After enabling PITR, make a small, documented test change to the table and request an interval that includes that change:

```bash
python -m src.backup.backup export --table Accounts --bucket YOUR_BUCKET --prefix backups/accounts/incremental --type INCREMENTAL_EXPORT --from-time "YYYY-MM-DDTHH:MM:SSZ" --to-time "YYYY-MM-DDTHH:MM:SSZ"
```

Replace the placeholders with a real UTC interval after PITR is enabled and accepted by DynamoDB. The default export view is `NEW_AND_OLD_IMAGES`; `NEW_IMAGE` is also supported. Incremental export is not a manually copied subset of records.

## Check completion
Both S3 export types are asynchronous. Use the export ARN returned by the request:

```bash
python -m src.backup.backup describe-export --arn 'YOUR_EXPORT_ARN'
```

Wait for `COMPLETED`, then inspect the S3 manifest and exported data. A successful API request alone does not prove the export completed.

## Evidence checklist
- [ ] Managed full backup created and final status recorded
- [ ] PITR enabled on the exported table
- [ ] Full S3 export completed
- [ ] Incremental S3 export completed for a valid interval
- [ ] S3 destination, manifest, timestamps and export identifiers verified
- [ ] No credentials or real personal data in evidence
