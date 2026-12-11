# Project Specification — Disney Data Platform

## Overview
Build an educational cloud data platform inspired by a streaming service. DynamoDB stores account, profile, session, viewing-history and watchlist data. S3 stores backups and analytics datasets. Glue catalogs curated data and Athena runs SQL analytics.

This project is not affiliated with Disney. All data is fictional.

## Objectives
1. Create a five-table DynamoDB NoSQL database.
2. Generate at least 1,000 related records (target: 5,000).
3. Create and demonstrate secondary indexes.
4. Execute representative data-selection queries.
5. Perform a full backup/export.
6. Perform an incremental export using DynamoDB PITR capabilities.
7. Store exported data in S3.
8. Query curated S3 data with SQL in Athena.

## Target record counts
| Table | Records |
|---|---:|
| Accounts | 500 |
| Profiles | 1,000 |
| Sessions | 1,000 |
| PlaybackEvents | 2,000 |
| MyList | 500 |
| **Total** | **5,000** |

The generator maintains relationships: profiles reference accounts; sessions reference profiles and accounts; playback events and MyList items reference profiles.

## Services
Amazon DynamoDB, Amazon S3, AWS Glue Data Catalog, Amazon Athena, IAM, Python and boto3.

## Deliverables
Source code, database schema and GSIs, synthetic data generator, query examples, full and incremental backup/export evidence, S3 data lake, Glue catalog, Athena SQL scripts, screenshots and final report.

## Acceptance criteria
- Five tables and documented key schemas exist.
- At least 1,000 records exist (target 5,000).
- Planned GSIs exist and support documented access patterns.
- Query examples return expected records.
- Full backup/export and incremental export complete successfully.
- Exported data is stored in S3.
- Athena can query catalogued analytics tables.
- GitHub contains reproducible instructions and sanitized evidence.
