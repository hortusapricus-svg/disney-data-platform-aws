-- Starter DDL. Replace YOUR_BUCKET and confirm actual Parquet schema before execution.
CREATE EXTERNAL TABLE IF NOT EXISTS disney_analytics.accounts (
  accountid string, email string, fullname string, country string, createdat string, status string
)
STORED AS PARQUET
LOCATION 's3://YOUR_BUCKET/processed/Accounts/';

CREATE EXTERNAL TABLE IF NOT EXISTS disney_analytics.playback_events (
  profileid string, watchedat string, accountid string, contentid string, contenttype string,
  positionseconds bigint, durationseconds bigint, completed boolean, deviceid string
)
STORED AS PARQUET
LOCATION 's3://YOUR_BUCKET/processed/PlaybackEvents/';
