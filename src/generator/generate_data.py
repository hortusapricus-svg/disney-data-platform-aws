from datetime import datetime, timedelta, timezone
import random

COUNTRIES = ["PL", "US", "GB", "DE", "FR", "ES", "JP"]
STATUSES = ["ACTIVE", "PAST_DUE", "CANCELLED"]
LANGUAGES = ["en", "pl", "es", "de", "fr"]
DEVICES = ["AppleTV", "iPhone", "AndroidTV", "WebBrowser", "iPad"]
CONTENT_IDS = ["MOV#frozen2", "MOV#insideout2", "MOV#moana", "SER#bluey", "SER#ahsoka", "SER#loki"]

def generate_dataset(seed: int = 42) -> dict[str, list[dict]]:
    rng = random.Random(seed)
    now = datetime.now(timezone.utc)

    accounts = [{
        "AccountID": f"ACC#{i:04d}", "Email": f"user{i:04d}@example.test",
        "FullName": f"Demo User {i:04d}", "Country": rng.choice(COUNTRIES),
        "CreatedAt": (now - timedelta(days=rng.randint(1, 900))).isoformat(),
        "Status": rng.choice(STATUSES)
    } for i in range(1, 501)]

    profiles = []
    for i in range(1, 1001):
        account_num = (i - 1) // 2 + 1
        profiles.append({
            "ProfileID": f"PROF#{i:04d}", "AccountID": f"ACC#{account_num:04d}",
            "DisplayName": f"Profile {i:04d}", "MaturityRating": rng.choice(["7+", "13+", "16+", "18+"]),
            "Language": rng.choice(LANGUAGES), "Avatar": f"avatar_{rng.randint(1,20):02d}",
            "KidsMode": rng.choice([True, False])
        })

    sessions = []
    for i in range(1, 1001):
        profile_num = rng.randint(1, 1000)
        account_num = (profile_num - 1) // 2 + 1
        sessions.append({
            "SessionID": f"SESS#{i:05d}", "AccountID": f"ACC#{account_num:04d}",
            "ProfileID": f"PROF#{profile_num:04d}", "DeviceID": f"{rng.choice(DEVICES)}-{i:04d}",
            "IssuedAt": (now - timedelta(hours=rng.randint(1, 720))).isoformat(),
            "ExpiresAt": int((now + timedelta(days=rng.randint(1, 30))).timestamp()),
            "IP": "192.0.2.10", "Region": "eu-central-1"
        })

    playback = []
    for _ in range(2000):
        profile_num = rng.randint(1, 1000)
        duration = rng.randint(1200, 9000)
        position = rng.randint(0, duration)
        playback.append({
            "ProfileID": f"PROF#{profile_num:04d}",
            "WatchedAt": (now - timedelta(minutes=rng.randint(0, 200000))).strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
            "AccountID": f"ACC#{((profile_num - 1)//2 + 1):04d}",
            "ContentID": rng.choice(CONTENT_IDS), "ContentType": rng.choice(["MOVIE", "EPISODE"]),
            "PositionSeconds": position, "DurationSeconds": duration,
            "Completed": position / duration >= 0.9, "DeviceID": rng.choice(DEVICES)
        })

    my_list = []
    for i in range(1, 501):
        profile_num = rng.randint(1, 1000)
        updated = now - timedelta(days=rng.randint(0, 365))
        my_list.append({
            "ProfileID": f"PROF#{profile_num:04d}", "ContentID": f"{rng.choice(CONTENT_IDS)}#{i:04d}",
            "AddedAt": updated.isoformat(), "UpdatedAt": updated.isoformat(),
            "Notes": rng.choice(["Favorite", "Watch later", "Family pick", ""])
        })

    return {"Accounts": accounts, "Profiles": profiles, "Sessions": sessions,
            "PlaybackEvents": playback, "MyList": my_list}

if __name__ == "__main__":
    dataset = generate_dataset()
    for name, items in dataset.items():
        print(f"{name}: {len(items)}")
    print(f"TOTAL: {sum(len(items) for items in dataset.values())}")
