# DynamoDB Database Design

All table names are case-sensitive. Start with `PAY_PER_REQUEST` billing for the small educational workload.

## Accounts
- PK: `AccountID` (String)
- GSI `GSI_Email`: PK `Email` (String)
- Attributes: Email, FullName, Country, CreatedAt, Status
- Access: GetItem by ID; Query GSI by email.

A GSI does not guarantee unique email values. Enforce uniqueness in application logic or with a transactional uniqueness-claim design.

## Profiles
- PK: `ProfileID` (String)
- GSI `GSI_AccountProfiles`: PK `AccountID` (String)
- Access: GetItem by profile; Query profiles by account.

## Sessions
- PK: `SessionID` (String)
- GSI `GSI_ByAccount`: PK `AccountID` (String)
- GSI `GSI_ByProfile`: PK `ProfileID` (String)
- TTL attribute: `ExpiresAt` (Number, Unix epoch seconds)
- Access: Query sessions by account/profile. TTL deletion is asynchronous.

## PlaybackEvents
- PK: `ProfileID` (String), SK `WatchedAt` (String, ISO-8601 UTC)
- GSI `GSI_ByContent`: PK `ContentID`, SK `WatchedAt`
- Optional GSI `GSI_ByAccountDate`: PK `AccountID`, SK `WatchedAt`
- Access: recent history by profile; events by content.

## MyList
- PK `ProfileID` (String), SK `ContentID` (String)
- GSI `GSI_LastUpdated`: PK `ProfileID`, SK `UpdatedAt`
- Access: list saved titles by profile; order by last update.

## Index summary
| Table | Index | Partition key | Sort key |
|---|---|---|---|
| Accounts | GSI_Email | Email | — |
| Profiles | GSI_AccountProfiles | AccountID | — |
| Sessions | GSI_ByAccount | AccountID | — |
| Sessions | GSI_ByProfile | ProfileID | — |
| PlaybackEvents | GSI_ByContent | ContentID | WatchedAt |
| PlaybackEvents | GSI_ByAccountDate | AccountID | WatchedAt |
| MyList | GSI_LastUpdated | ProfileID | UpdatedAt |

Use `ALL` projection for the initial demonstration, then discuss its storage/write-cost trade-off versus `INCLUDE` or `KEYS_ONLY`.
