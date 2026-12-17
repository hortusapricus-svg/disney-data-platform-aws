# Disney Data Platform on AWS

An educational data-engineering project inspired by a streaming platform. It demonstrates operational NoSQL storage with Amazon DynamoDB, backup and export workflows with Amazon S3, SQL analytics with Amazon Athena, and dashboarding with Microsoft Power BI.

All generated records are fictional. This is an independent educational project and is not affiliated with or endorsed by Disney.

## Project status

The implementation was deployed and tested in an AWS environment in `eu-north-1` (Stockholm).

Verified during the project run:
- Five DynamoDB tables: `Accounts`, `Profiles`, `Sessions`, `PlaybackEvents`, and `MyList`.
- 5,000 generated records across the five tables.
- Seven active Global Secondary Indexes.
- DynamoDB query examples executed successfully.
- On-demand backups created for all five tables.
- PITR enabled for `Accounts` and confirmed enabled for `PlaybackEvents`.
- Full S3 export of `Accounts` completed.
- Incremental S3 export of `Accounts` completed; its manifest reported `itemCount: 0`, so this run contained no exported changed records.
- Full S3 export of `PlaybackEvents` completed in `DYNAMODB_JSON` format.
- Athena database `disney_analytics`, external table `accounts_raw`, and external table `playbackevents_raw` created.
- Athena SQL analyses executed against 500 exported account records.
- Six unique `ContentID` values identified in the `PlaybackEvents` export.
- Athena view `playbackevents_with_genre` created with a project-defined genre classification derived from `ContentID`.
- Power BI account dashboard prepared using CSV query-result exports from Athena.

The Power BI dashboard currently documents account-level visuals. PlaybackEvents content-ID and genre enrichment is available in Athena; importing that view into Power BI and building playback-focused visuals is a subsequent enhancement. The additional `DeviceID`, `DurationSeconds`, and `PositionSeconds` attributes have not yet been validated in the Athena table schema.

## Architecture

```mermaid
flowchart TD
  A[Python + boto3] --> B[(DynamoDB: 5 tables)]
  B --> C[On-demand backups]
  B --> D[Full / incremental exports]
  D --> E[(Amazon S3)]
  E --> F[Amazon Athena]
  F --> G[SQL query results: CSV]
  G --> H[Microsoft Power BI]
  I[GitHub: source code and documentation] --- A
```

## Technology stack

- Amazon DynamoDB — operational NoSQL database and GSIs
- Amazon S3 — backup storage and export destination
- Amazon Athena — serverless SQL analytics over exported data
- Microsoft Power BI Desktop — dashboard built from Athena CSV query results
- Python 3.11+, boto3, pytest

## Repository structure

- `docs/` — project specification, architecture, AWS setup, database design, backup strategy, and analytics documentation
- `src/dynamodb/` — table creation, data loading, and query examples
- `src/generator/` — generator for 5,000 synthetic related records
- `src/backup/` — backup and export CLI
- `sql/` — Athena DDL and analytics SQL
- `tests/` — generator tests
- `infrastructure/` — AWS/IAM guidance

See [Athena and Power BI Analytics](docs/athena-powerbi.md) for verified SQL queries, observed results, the Accounts dashboard workflow, the PlaybackEvents export and genre view, and current limitations.

## Quick start

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
```

Configure AWS authentication using an approved AWS CLI or IAM Identity Center workflow. Do not put access keys in source code or commit credentials.

```bash
aws sts get-caller-identity
```

Set the AWS region to the region used by your environment:

```bash
# Linux/macOS
export AWS_REGION=eu-north-1
# Windows PowerShell
$env:AWS_REGION = "eu-north-1"
```

Run generator tests from the repository root:

```bash
python -m pytest -q
```

Review `docs/implementation-plan.md` before creating AWS resources. AWS services can incur charges.

## Data model

| Table | Primary key | Target records |
|---|---|---:|
| Accounts | AccountID | 500 |
| Profiles | ProfileID | 1,000 |
| Sessions | SessionID | 1,000 |
| PlaybackEvents | ProfileID + WatchedAt | 2,000 |
| MyList | ProfileID + ContentID | 500 |
| **Total** | | **5,000** |

See [Database Design](docs/database-design.md) for indexes and access patterns.

## Important design and security notes

- Run Python modules from the repository root, for example `python -m src.dynamodb.load_data`.
- Athena queries exported data in S3; it does not query DynamoDB tables directly.
- A GSI does not enforce uniqueness. Email uniqueness needs application-level or transactional enforcement.
- DynamoDB TTL deletion is asynchronous.
- Native DynamoDB incremental exports require PITR and a valid export time range.
- The incremental export recorded in this project completed with `itemCount: 0`; it verifies the export workflow but not a non-empty change-data example.
- Genre labels in `playbackevents_with_genre` are manually inferred from the six observed content identifiers. They are illustrative categories, not authoritative catalog metadata stored in DynamoDB.
- The current Athena schema for `PlaybackEvents` exposes `ContentID`; the device and playback-progress fields still require schema validation.
- Do not commit credentials, `.env`, AWS account-specific identifiers, backup payloads, raw exports, or real personal data.
- Review backup retention, PITR, S3 storage, and Athena scan costs. Clean up temporary resources when they are no longer needed.
