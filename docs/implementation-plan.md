# Implementation Plan

## Stage 1 — Repository and local environment
- [ ] Create GitHub repository `disney-data-platform-aws`
- [ ] Push starter files
- [ ] Create virtual environment and install requirements
- [ ] Configure AWS CLI authentication and verify caller identity
- [ ] Choose and document AWS Region

## Stage 2 — DynamoDB
- [ ] Create five tables and primary keys
- [ ] Create documented GSIs
- [ ] Configure Sessions TTL
- [ ] Enable PITR on export source tables
- [ ] Verify table/index status is ACTIVE

## Stage 3 — Data generation
- [ ] Generate 500 Accounts
- [ ] Generate 1,000 Profiles
- [ ] Generate 1,000 Sessions
- [ ] Generate 2,000 PlaybackEvents
- [ ] Generate 500 MyList records
- [ ] Verify total 5,000 and referential consistency

## Stage 4 — Query demonstrations
- [ ] Demonstrate GetItem and Query
- [ ] Query each GSI
- [ ] Demonstrate a limited Scan and explain its cost
- [ ] Save sanitized evidence

## Stage 5 — Backup and S3
- [ ] Complete full backup
- [ ] Complete full export to S3
- [ ] Complete PITR incremental export
- [ ] Verify export status and S3 objects/manifests

## Stage 6 — Analytics
- [ ] Transform raw exports to Parquet
- [ ] Create Glue database and catalog tables
- [ ] Configure Athena result location
- [ ] Run SQL analytics and save results

## Stage 7 — Final report
- [ ] Add architecture/data-model diagrams
- [ ] Add sanitized screenshots
- [ ] Document limitations, costs and cleanup
- [ ] Check repository for secrets and personal data
