# Backup Strategy

## Full backup
DynamoDB on-demand backup is a managed backup retained by DynamoDB. DynamoDB full export to S3 is a separate capability that writes a table snapshot to S3. For the assignment, demonstrate a completed full backup and preferably a full S3 export. Record table, timestamp, operation/export ARN, status and destination.

## Incremental export
DynamoDB native incremental export to S3 requires Point-in-Time Recovery (PITR), and the requested time range must satisfy the service's export constraints.

1. Enable PITR.
2. Record a valid export time window.
3. Insert, update and delete several test records.
4. Request an incremental export for that window.
5. Wait for completion and inspect the S3 manifest/data.
6. Record export status and validate the changes represented.

An incremental export is not just a manually copied subset of records. Use the native DynamoDB incremental export feature if available for the selected table/Region/account.

## Evidence checklist
- [ ] PITR enabled
- [ ] Full backup or full export completed
- [ ] Incremental export completed
- [ ] S3 destination and object prefixes verified
- [ ] Status, timestamps and identifiers documented
- [ ] No credentials or real personal data in evidence
