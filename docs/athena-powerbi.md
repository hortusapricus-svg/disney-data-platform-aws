# Athena and Power BI Analytics

## Scope

The analytics stage includes exported `Accounts` and `PlaybackEvents` data. Accounts analysis has been used for the Power BI account dashboard. PlaybackEvents analysis currently covers unique content identifiers and a derived genre view in Athena. `Profiles`, `Sessions`, and `MyList` have not been exported to S3 for Athena analysis. The PlaybackEvents device and playback-progress fields remain unvalidated.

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

- Athena analytics currently cover `Accounts` and an initial `PlaybackEvents` content-ID/genre analysis. `Profiles`, `Sessions`, and `MyList` have not yet been exported to S3 for Athena.
- The Power BI dashboard currently contains the documented Accounts visuals. The PlaybackEvents genre view is available in Athena, but its import into Power BI and playback-focused visuals have not yet been confirmed.
- The Power BI report uses downloaded CSV query results; it is not configured as a live/direct Athena connection.
- AWS usage can incur charges. Review backup retention, PITR, S3 storage, and Athena scan costs after the project.


## PlaybackEvents analytics

### DynamoDB export to S3

The `PlaybackEvents` DynamoDB table was exported to the project S3 bucket in `eu-north-1` using DynamoDB point-in-time export in `DYNAMODB_JSON` format. PITR was confirmed as enabled before the export.

The completed export data location for this project run is:

```text
s3://disney-data-platform-aws-777832745991-eu-north-1/athena/playbackevents/AWSDynamoDB/01797539459091-6cf5c7da/data/
```

The export contained four compressed JSON data files and the DynamoDB export manifests. The `_started` object alone is only an export marker; the data files and manifests confirm that the export output was written.

Example command used to inspect the export:

```bash
aws s3 ls s3://disney-data-platform-aws-777832745991-eu-north-1/athena/playbackevents/ --recursive --human-readable --region eu-north-1
```

### Athena external table

The Athena database is `disney_analytics`. The external table `playbackevents_raw` was created over the export's `data/` folder. Its initial schema exposed the `ContentID` string attribute:

```sql
CREATE EXTERNAL TABLE IF NOT EXISTS disney_analytics.playbackevents_raw (
    item STRUCT<
        contentid: STRUCT<s: STRING>
    >
)
ROW FORMAT SERDE 'org.openx.data.jsonserde.JsonSerDe'
STORED AS INPUTFORMAT 'org.apache.hadoop.mapred.TextInputFormat'
OUTPUTFORMAT 'org.apache.hadoop.hive.ql.io.HiveIgnoreKeyTextOutputFormat'
LOCATION 's3://disney-data-platform-aws-777832745991-eu-north-1/athena/playbackevents/AWSDynamoDB/01797539459091-6cf5c7da/data/';
```

### Unique content identifiers

The following query was run successfully to list unique content identifiers:

```sql
SELECT DISTINCT
    item.contentid.s AS content_id
FROM disney_analytics.playbackevents_raw
WHERE item.contentid.s IS NOT NULL
ORDER BY content_id;
```

The observed result contained six identifiers:

| Content ID |
|---|
| MOV#frozen2 |
| MOV#insideout2 |
| MOV#moana |
| SER#ahsoka |
| SER#bluey |
| SER#loki |

### Genre enrichment view

Genre labels are inferred manually from the content identifiers/titles for this analytics exercise. They are not genre attributes stored in the DynamoDB source records. The following view adds a derived `genre` column while retaining the source content identifier:

```sql
CREATE OR REPLACE VIEW disney_analytics.playbackevents_with_genre AS
SELECT
    item.contentid.s AS content_id,
    CASE
        WHEN item.contentid.s IN (
            'MOV#frozen2',
            'MOV#insideout2',
            'MOV#moana'
        ) THEN 'Animation'
        WHEN item.contentid.s = 'SER#ahsoka'
            THEN 'Sci-Fi / Adventure'
        WHEN item.contentid.s = 'SER#bluey'
            THEN 'Kids Animation'
        WHEN item.contentid.s = 'SER#loki'
            THEN 'Sci-Fi / Fantasy'
        ELSE 'Unknown'
    END AS genre
FROM disney_analytics.playbackevents_raw
WHERE item.contentid.s IS NOT NULL;
```

Check the view with:

```sql
SELECT *
FROM disney_analytics.playbackevents_with_genre
LIMIT 20;
```

The genre mapping is a simplified, project-defined classification. A title can belong to more than one formal genre, so these labels should be presented as inferred categories rather than authoritative metadata.

### Adding playback device and progress fields

The first `playbackevents_raw` table definition exposed only `ContentID`. Athena therefore returned a column-resolution error when a view attempted to select `DeviceID`, `DurationSeconds`, and `PositionSeconds`. These attributes must first be added to an external table schema (or exposed through a separate external table over the same S3 `data/` prefix) using their actual DynamoDB JSON types and names.

A second table definition, `playbackevents_full_raw`, was proposed for this purpose, but successful validation of all three additional attributes has not yet been confirmed. Do not treat the device/progress view as verified until a sample query returns non-null values from the actual export.

### Exporting Athena view results to CSV for Power BI

Athena views are queried like tables. To download the enriched results:

1. Open Athena Query Editor and select database `disney_analytics`.
2. Run:

```sql
SELECT *
FROM disney_analytics.playbackevents_with_genre;
```

3. Wait for the query to finish successfully.
4. In **Query results**, choose **Download results** to download the CSV.
5. In Power BI Desktop, select **Home → Get data → Text/CSV**, choose the downloaded file, and load it.

For larger result sets, consider exporting query results to S3 rather than relying on the editor's direct download. Review Athena and S3 charges before running large scans or exports.

### Analytics scope update

The project analytics include an Athena export and initial content-ID/genre analysis for `PlaybackEvents`, in addition to the `Accounts` analysis. The initial `PlaybackEvents` Athena schema exposes `ContentID`; the additional device and playback-progress attributes still require schema validation. The Power BI account dashboard remains based on downloaded CSV files, not a live/direct Athena connection. The PlaybackEvents view can also be downloaded as CSV, but its integration into the Power BI report has not yet been confirmed.


## Extended PlaybackEvents schema and country/device analysis

### Sample fields observed in Athena

A sample query against `playbackevents_full_raw` returned one row with the following DynamoDB attributes:

- `ContentID` (string), example: `SER#ahsoka`
- `DeviceID` (string), example: `AppleTV`
- `DurationSeconds` (number), example: `1696`
- `PositionSeconds` (number), example: `651`

This confirms that the sample row exposes content, device, duration, and playback-position attributes. The screenshot/sample does not show `AccountID` or `ProfileID`; their availability in the exported records and Athena schema must be checked separately before attempting a join to `Accounts`.

The project data generator defines both `AccountID` and `ProfileID` on generated PlaybackEvents records. This is evidence about the generated source data, but it is not by itself proof that those fields are present and readable in the specific S3 export/Athena table. The join below is therefore conditional on validating `item.accountid.s` in Athena.

### Separate external table exposing playback fields

The following table definition uses the same S3 export prefix as `playbackevents_raw` and exposes the observed playback attributes. It also declares `accountid` and `profileid` to support validation and a possible join. Athena returns null for a field if it is absent from a particular source record.

```sql
CREATE EXTERNAL TABLE IF NOT EXISTS disney_analytics.playbackevents_join_raw (
    item STRUCT<
        accountid: STRUCT<s: STRING>,
        profileid: STRUCT<s: STRING>,
        contentid: STRUCT<s: STRING>,
        deviceid: STRUCT<s: STRING>,
        durationseconds: STRUCT<n: STRING>,
        positionseconds: STRUCT<n: STRING>
    >
)
ROW FORMAT SERDE 'org.openx.data.jsonserde.JsonSerDe'
STORED AS INPUTFORMAT 'org.apache.hadoop.mapred.TextInputFormat'
OUTPUTFORMAT 'org.apache.hadoop.hive.ql.io.HiveIgnoreKeyTextOutputFormat'
LOCATION 's3://disney-data-platform-aws-777832745991-eu-north-1/athena/playbackevents/AWSDynamoDB/01797539459091-6cf5c7da/data/';
```

Validate the declared attributes with a small sample:

```sql
SELECT
    item.accountid.s AS account_id,
    item.profileid.s AS profile_id,
    item.contentid.s AS content_id,
    item.deviceid.s AS device_id,
    item.durationseconds.n AS duration_seconds,
    item.positionseconds.n AS position_seconds
FROM disney_analytics.playbackevents_join_raw
LIMIT 10;
```

Do not assume the account/profile identifiers are populated until this query has been run and its results inspected.

### Conditional join: country, inferred genre, device, and playback progress

If the validation query confirms that `item.accountid.s` is present and populated, the following query joins PlaybackEvents to Accounts by AccountID. It groups playback activity by account country, a project-defined inferred genre, and device. It also calculates distinct accounts and average playback progress.

```sql
SELECT
    a.item.country.s AS country,
    CASE
        WHEN p.item.contentid.s IN (
            'MOV#frozen2',
            'MOV#insideout2',
            'MOV#moana'
        ) THEN 'Animation'
        WHEN p.item.contentid.s = 'SER#ahsoka'
            THEN 'Sci-Fi / Adventure'
        WHEN p.item.contentid.s = 'SER#bluey'
            THEN 'Kids Animation'
        WHEN p.item.contentid.s = 'SER#loki'
            THEN 'Sci-Fi / Fantasy'
        ELSE 'Unknown'
    END AS genre,
    p.item.deviceid.s AS device,
    COUNT(*) AS playback_count,
    COUNT(DISTINCT p.item.accountid.s) AS unique_accounts,
    ROUND(
        AVG(
            CAST(p.item.positionseconds.n AS DOUBLE) /
            NULLIF(CAST(p.item.durationseconds.n AS DOUBLE), 0)
        ) * 100,
        2
    ) AS avg_watch_progress_percent
FROM disney_analytics.playbackevents_join_raw p
JOIN disney_analytics.accounts_raw a
    ON p.item.accountid.s = a.item.accountid.s
GROUP BY 1, 2, 3
ORDER BY playback_count DESC;
```

The query is a proposed analysis, not a verified result. Run it only after confirming that AccountID is available and populated in `playbackevents_join_raw`. If AccountID is missing, a direct join to Accounts is not supported by the currently verified Athena fields. A relationship through Profiles would require exporting and exposing the Profiles table in Athena first.

### Interpretation and Power BI extension

The query output can be downloaded from Athena as CSV and imported into Power BI using **Home → Get data → Text/CSV**. Potential visuals include:

- playback count by country and genre;
- playback count by device;
- average playback progress by genre or device;
- distinct accounts by country and genre.

The genre categories are manually inferred from the six observed ContentID values. They are project labels, not genre metadata stored in the source records. The query and its output have not yet been confirmed as successfully executed, and the PlaybackEvents visuals are not yet part of the verified Power BI dashboard.
