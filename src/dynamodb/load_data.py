from src.generator.generate_data import generate_dataset
from src.utils.aws_clients import dynamodb_resource

KEYS = {
    "Accounts": ["AccountID"], "Profiles": ["ProfileID"], "Sessions": ["SessionID"],
    "PlaybackEvents": ["ProfileID", "WatchedAt"], "MyList": ["ProfileID", "ContentID"]
}


def load_data():
    db = dynamodb_resource()
    for table_name, items in generate_dataset().items():
        table = db.Table(table_name)
        with table.batch_writer(overwrite_by_pkeys=KEYS[table_name]) as batch:
            for item in items:
                batch.put_item(Item=item)
        print(f"Loaded {len(items)} records into {table_name}")


if __name__ == "__main__":
    load_data()
