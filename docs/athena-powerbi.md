# Athena and Power BI Analytics

## Scope

The analytics stage currently uses the exported `Accounts` table. The other DynamoDB tables are deployed and populated, but their data has not been exported to S3 for Athena analysis.

## AWS configuration

- AWS Region: `eu-north-1` (Stockholm)
- Athena workgroup: `primary`
- Athena catalog: `AwsDataCatalog`
- Database: `disney_analytics`
- Table: `accounts_raw`
- S3 full-export data location: `s3://<project-bucket>/backups/accounts/full/AWSDynamoDB/<export-id>/data/`
- Athena query results location: `s3://<project-bucket>/athena-results/`

Replace placeholders with the bucket and export ID from the target AWS environment. Do not commit credentials, account identifiers, access keys, session tokens, or private data.

## Source table

The Athena external table reads DynamoDB JSON records from the full export. Each row has an `item` struct with DynamoDB typed attributes, for example `item.status.s`, `item.country.s`, and `item.accountid.s`.

Example table definition:

```sql
CREATE EXTERNAL TABLE IF NOT EXISTS disney_analytics.accounts_raw (
  item struct<
    accountid:struct<s:string>,
    fullname:struct<s:string>,
    status:struct<s:string>,
    country:struct<s:string>,
    email:struct<s:string>,
    createdat:struct<s:string>
  >
)
ROW FORMAT SERDE 'org.openx.data.jsonserde.JsonSerDe'
LOCATION 's3://<project-bucket>/backups/accounts/full/AWSDynamoDB/<export-id>/data/'
TBLPROPERTIES ('ignore.malformed.json'='true');
```

## Analytics queries

### Accounts by status

```sql
SELECT item.status.s AS account_status, COUNT(*) AS total_accounts
FROM disney_analytics.accounts_raw
GROUP BY item.status.s
ORDER BY total_accounts DESC;
```

### Accounts by country

```sql
SELECT item.country.s AS country, COUNT(*) AS total_accounts
FROM disney_analytics.accounts_raw
GROUP BY item.country.s
ORDER BY total_accounts DESC;
```

### Account KPIs

```sql
SELECT
  COUNT(*) AS total_accounts,
  SUM(CASE WHEN item.status.s = 'ACTIVE' THEN 1 ELSE 0 END) AS active_accounts,
  SUM(CASE WHEN item.status.s = 'CANCELLED' THEN 1 ELSE 0 END) AS cancelled_accounts,
  SUM(CASE WHEN item.status.s = 'PAST_DUE' THEN 1 ELSE 0 END) AS past_due_accounts,
  ROUND(
    100.0 * SUM(CASE WHEN item.status.s = 'ACTIVE' THEN 1 ELSE 0 END) / COUNT(*),
    2
  ) AS active_percentage
FROM disney_analytics.accounts_raw;
```

### Country and status breakdown

```sql
SELECT
  item.country.s AS country,
  item.status.s AS account_status,
  COUNT(*) AS total_accounts
FROM disney_analytics.accounts_raw
GROUP BY item.country.s, item.status.s
ORDER BY country, account_status;
```

## Verified results from the project run

The full export contained 500 account records. The observed status breakdown was:

| Status | Accounts |
|---|---:|
| ACTIVE | 178 |
| CANCELLED | 171 |
| PAST_DUE | 151 |
| **Total** | **500** |

The active-account percentage was 35.6%.

The observed country totals were:

| Country | Accounts |
|---|---:|
| ES | 86 |
| GB | 78 |
| DE | 74 |
| FR | 70 |
| US | 68 |
| JP | 65 |
| PL | 59 |
| **Total** | **500** |

## Power BI

The report was built in Power BI Desktop using CSV query-result exports downloaded from Athena. The CSV datasets used for the report are:

- `accounts_by_status.csv`
- `accounts_by_country.csv`
- `accounts_kpi.csv`
- `accounts_country_status.csv`

The report contains account KPIs and visual analyses of status and country distributions. Save the Power BI report as a `.pbix` file locally. Add screenshots to the repository only after reviewing them for credentials, account IDs, email addresses, and other sensitive information. Do not commit raw exports or customer-level records.

## Backup and incremental-export note

A DynamoDB on-demand backup was created for each of the five tables. PITR was enabled for `Accounts`. A full export of `Accounts` to S3 completed successfully.

An incremental export of `Accounts` also completed successfully, but its manifest reported `itemCount: 0`. Therefore, the incremental-export workflow was exercised, but this run did not demonstrate exported changed records. Do not describe it as a non-empty change capture demonstration.

## Limitations

- Athena analytics currently cover `Accounts` only.
- `Profiles`, `Sessions`, `PlaybackEvents`, and `MyList` have not yet been exported to S3 for Athena.
- The Power BI report uses downloaded CSV query results; it is not configured as a live/direct Athena connection.
- AWS usage can incur charges. Review backup retention, PITR, S3 storage, and Athena scan costs after the project.
