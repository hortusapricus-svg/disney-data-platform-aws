# Power BI Dashboard

## Purpose

The current Power BI report presents account-level analytics for the Disney Data Platform educational project. It uses query-result CSV files downloaded from Amazon Athena. A separate PlaybackEvents export and genre-enriched Athena view have also been prepared; their integration into the Power BI report is not yet confirmed.

## Data flow

```mermaid
flowchart LR
  A[Amazon DynamoDB: Accounts] --> B[Full export to Amazon S3]
  B --> C[Amazon Athena: disney_analytics.accounts_raw]
  C --> D[SQL query results downloaded as CSV]
  D --> E[Power BI Desktop]
  E --> F[Account analytics dashboard]
  G[Amazon DynamoDB: PlaybackEvents] --> H[Full export to Amazon S3]
  H --> I[Amazon Athena: playbackevents_raw]
  I --> J[playbackevents_with_genre view]
  J -. CSV integration prepared, not yet confirmed .-> E
```

The account dashboard is based on CSV files exported from Athena. It is not a live connection to DynamoDB or a DirectQuery connection to Athena. Athena also contains the `PlaybackEvents` content-ID/genre view; this is a separate prepared analytics dataset, not yet a verified visual in the Power BI report.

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

## PlaybackEvents dataset prepared in Athena

The `PlaybackEvents` table was exported to S3 and exposed in Athena through `playbackevents_raw`. A view named `playbackevents_with_genre` adds a project-defined genre label derived from the observed `ContentID` values. The view can be queried and downloaded as CSV for a future Power BI extension. The six observed identifiers and the genre mapping are documented in [Athena and Power BI Analytics](athena-powerbi.md).

The genre values are inferred labels, not authoritative catalog metadata. The Athena schema currently validated for this dataset exposes `ContentID` only. `DeviceID`, `DurationSeconds`, and `PositionSeconds` have not yet been confirmed in the Athena table schema.

## Limitations and interpretation

- The existing Power BI dashboard visuals cover the `Accounts` dataset. The PlaybackEvents view has been prepared in Athena, but its import and visual integration in Power BI are not yet confirmed.
- The report uses static CSV extracts. It does not refresh directly from DynamoDB and does not provide real-time analytics.
- `Profiles`, `Sessions`, and `MyList` are not included in the current Athena analysis.
- The report and source data contain synthetic project records. They do not represent real Disney customers or business performance.

## Deliverables

Keep the Power BI `.pbix` report as a project deliverable. Add screenshots of the final report to the project documentation only after checking that they do not expose credentials, session tokens, private account details, or other sensitive information. Do not commit raw customer-level exports or AWS credentials.


## Extended PlaybackEvents analysis (planned Power BI extension)

A sample Athena result from `playbackevents_full_raw` has now shown `ContentID`, `DeviceID`, `DurationSeconds`, and `PositionSeconds`. The expanded Athena table definition and a proposed analysis by country, inferred genre, and device are documented in [Athena and Power BI Analytics](athena-powerbi.md).

The `AccountID` and `ProfileID` fields still need to be verified in the exported records and Athena query results before the proposed join to `Accounts` can be treated as working. The country/genre/device query has not yet been confirmed as executed successfully. Do not list PlaybackEvents visuals as completed Power BI deliverables until the query result has been imported and the visuals have been built and checked.
