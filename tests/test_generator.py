from src.generator.generate_data import generate_dataset


def test_record_counts():
    data = generate_dataset(seed=7)
    assert {k: len(v) for k, v in data.items()} == {
        "Accounts": 500, "Profiles": 1000, "Sessions": 1000,
        "PlaybackEvents": 2000, "MyList": 500
    }
    assert sum(map(len, data.values())) == 5000


def test_profiles_reference_accounts():
    data = generate_dataset(seed=7)
    account_ids = {x["AccountID"] for x in data["Accounts"]}
    assert all(x["AccountID"] in account_ids for x in data["Profiles"])


def test_sessions_reference_matching_profiles_and_accounts():
    data = generate_dataset(seed=7)
    profile_accounts = {x["ProfileID"]: x["AccountID"] for x in data["Profiles"]}
    assert all(
        x["ProfileID"] in profile_accounts
        and x["AccountID"] == profile_accounts[x["ProfileID"]]
        for x in data["Sessions"]
    )


def test_playback_references_profiles():
    data = generate_dataset(seed=7)
    profile_ids = {x["ProfileID"] for x in data["Profiles"]}
    assert all(x["ProfileID"] in profile_ids for x in data["PlaybackEvents"])


def test_primary_keys_are_unique():
    data = generate_dataset(seed=7)
    key_fields = {
        "Accounts": ("AccountID",),
        "Profiles": ("ProfileID",),
        "Sessions": ("SessionID",),
        "PlaybackEvents": ("ProfileID", "WatchedAt"),
        "MyList": ("ProfileID", "ContentID"),
    }
    for table_name, fields in key_fields.items():
        keys = [tuple(item[field] for field in fields) for item in data[table_name]]
        assert len(keys) == len(set(keys)), f"Duplicate primary key in {table_name}"
