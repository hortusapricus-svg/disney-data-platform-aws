# Power BI Dashboard

## Purpose

The Power BI report presents account-level analytics for the Disney Data Platform educational project. It uses query-result CSV files downloaded from Amazon Athena.

## Data flow

```mermaid
flowchart LR
  A[Amazon DynamoDB: Accounts] --> B[Full export to Amazon S3]
  B --> C[Amazon Athena: disney_analytics.accounts_raw]
  C --> D[SQL query results downloaded as CSV]
  D --> E[Power BI Desktop]
  E --> F[Account analytics dashboard]
```

The report is based on CSV files exported from Athena. It is not a live connection to DynamoDB or a DirectQuery connection to Athena.

## Input datasets

The report uses four CSV datasets:

| File | Contents |
|---|---|
| `accounts_kpi.csv` | Overall account KPIs |
| `accounts_by_status.csv` | Account counts grouped by status |
| `accounts_by_country.csv` | Account counts grouped by country |
| `accounts_country_status.csv` | Account counts grouped by country and status |

These files are query-result extracts. They should be regenerated from Athena when the source data or analysis period changes.

## Dashboard visuals

The dashboard contains the following four analytical elements:

1. **KPI cards** — total accounts, active accounts, cancelled accounts, and past-due accounts.
2. **Accounts by status** — comparison of account counts across statuses.
3. **Accounts by country** — distribution of accounts across countries.
4. **Country and status breakdown** — comparison of account statuses within each country.

## Verified account metrics

The Athena query results observed during the project run were:

| Metric | Value |
|---|---:|
| Total accounts | 500 |
| Active accounts | 178 |
| Cancelled accounts | 171 |
| Past-due accounts | 151 |
| Active account percentage | 35.6% |

Status totals sum to 500 records.

The country distribution observed during the project run was:

| Country code | Accounts |
|---|---:|
| ES | 86 |
| GB | 78 |
| DE | 74 |
| FR | 70 |
| US | 68 |
| JP | 65 |
| PL | 59 |
| **Total** | **500** |

## Refresh procedure

1. Open the Athena query editor in the AWS region used by the project (`eu-north-1`).
2. Select the `disney_analytics` database.
3. Run the corresponding SQL statements documented in [Athena and Power BI Analytics](athena-powerbi.md).
4. Download each query result as CSV, keeping the filenames listed above.
5. In Power BI Desktop, use **Home → Transform data** or **Refresh** after replacing the CSV files in their source folder.
6. Verify that KPI totals and chart values reconcile to the latest Athena results.
7. Save the updated Power BI report as `Disney_Data_Platform_Analytics.pbix`.

## Limitations and interpretation

- The current analytics dataset covers the `Accounts` table only.
- The report uses static CSV extracts. It does not refresh directly from DynamoDB and does not provide real-time analytics.
- The other DynamoDB tables (`Profiles`, `Sessions`, `PlaybackEvents`, and `MyList`) are not included in this dashboard.
- The report contains aggregated synthetic project data. It does not represent real Disney customers or business performance.

## Deliverables

Keep the Power BI `.pbix` report as a project deliverable. Add screenshots of the final report to the project documentation only after checking that they do not expose credentials, session tokens, private account details, or other sensitive information. Do not commit raw customer-level exports or AWS credentials.
