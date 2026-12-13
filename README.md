# Disney Data Platform on AWS

An educational data-engineering project inspired by a streaming platform. It uses Amazon DynamoDB for operational NoSQL data, Amazon S3 for backups and a data lake, AWS Glue Data Catalog for metadata, and Amazon Athena for SQL analytics.

> Starter scaffold: resources must still be deployed and verified in your own AWS account. This repository does not claim that deployment has already happened. All generated data is fictional and the project is not affiliated with Disney.

## Architecture

```mermaid
flowchart TD
  A[Python + boto3] --> B[(DynamoDB: 5 tables)]
  B --> C[Full and incremental exports]
  C --> D[(Amazon S3)]
  D --> E[AWS Glue Data Catalog]
  E --> F[Amazon Athena]
  F --> G[SQL analytics]
  H[GitHub: code and docs] --- A
```

## Stack
- Amazon DynamoDB — operational NoSQL database
- Amazon S3 — backup storage and data lake
- AWS Glue Data Catalog — metadata
- Amazon Athena — serverless SQL
- Python 3.11+, boto3, pytest

## Repository
- `docs/` — specification, architecture, setup, database and backup documentation
- `src/dynamodb/` — table creation, data loading and query examples
- `src/generator/` — 5,000 synthetic related records
- `src/backup/`, `src/s3/`, `src/athena/` — implementation notes and extension points
- `sql/` — Athena DDL and analytics
- `tests/` — generator tests
- `infrastructure/` — AWS/IAM guidance

## Quick start
```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows: .venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
```

Configure AWS authentication using AWS CLI / IAM Identity Center; do not put access keys in source code.
```bash
aws configure --profile disney-project
aws sts get-caller-identity --profile disney-project
```
Set `AWS_PROFILE=disney-project` in your shell. Review `docs/implementation-plan.md` before creating resources.

Run generator tests from the repository root:
```bash
python -m pytest -q
```

## Data model and targets
| Table | Primary key | Target records |
|---|---|---:|
| Accounts | AccountID | 500 |
| Profiles | ProfileID | 1,000 |
| Sessions | SessionID | 1,000 |
| PlaybackEvents | ProfileID + WatchedAt | 2,000 |
| MyList | ProfileID + ContentID | 500 |
| **Total** | | **5,000** |

See `docs/database-design.md` for GSIs and access patterns.

## Important design notes
- Run Python modules from the repository root, for example `python -m src.dynamodb.load_data`.
- Athena queries S3 data, not DynamoDB directly. Export and transform data to Parquet, then register it in Glue.
- A GSI does not enforce uniqueness. Email uniqueness needs application-level or transactional enforcement.
- DynamoDB TTL deletion is asynchronous.
- Native incremental exports require PITR and a valid export time range.
- Do not commit credentials, `.env`, backup payloads, or real personal data.
- AWS services may incur charges. Use a dedicated test environment and clean up resources after the project.
