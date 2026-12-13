from src.utils.aws_clients import dynamodb_client

def create_tables():
    client = dynamodb_client()
    definitions = [
        {"TableName":"Accounts","KeySchema":[{"AttributeName":"AccountID","KeyType":"HASH"}],
         "AttributeDefinitions":[{"AttributeName":"AccountID","AttributeType":"S"},{"AttributeName":"Email","AttributeType":"S"}],
         "GlobalSecondaryIndexes":[{"IndexName":"GSI_Email","KeySchema":[{"AttributeName":"Email","KeyType":"HASH"}],"Projection":{"ProjectionType":"ALL"}}]},
        {"TableName":"Profiles","KeySchema":[{"AttributeName":"ProfileID","KeyType":"HASH"}],
         "AttributeDefinitions":[{"AttributeName":"ProfileID","AttributeType":"S"},{"AttributeName":"AccountID","AttributeType":"S"}],
         "GlobalSecondaryIndexes":[{"IndexName":"GSI_AccountProfiles","KeySchema":[{"AttributeName":"AccountID","KeyType":"HASH"}],"Projection":{"ProjectionType":"ALL"}}]},
        {"TableName":"Sessions","KeySchema":[{"AttributeName":"SessionID","KeyType":"HASH"}],
         "AttributeDefinitions":[{"AttributeName":"SessionID","AttributeType":"S"},{"AttributeName":"AccountID","AttributeType":"S"},{"AttributeName":"ProfileID","AttributeType":"S"}],
         "GlobalSecondaryIndexes":[
             {"IndexName":"GSI_ByAccount","KeySchema":[{"AttributeName":"AccountID","KeyType":"HASH"}],"Projection":{"ProjectionType":"ALL"}},
             {"IndexName":"GSI_ByProfile","KeySchema":[{"AttributeName":"ProfileID","KeyType":"HASH"}],"Projection":{"ProjectionType":"ALL"}}]},
        {"TableName":"PlaybackEvents","KeySchema":[{"AttributeName":"ProfileID","KeyType":"HASH"},{"AttributeName":"WatchedAt","KeyType":"RANGE"}],
         "AttributeDefinitions":[{"AttributeName":"ProfileID","AttributeType":"S"},{"AttributeName":"WatchedAt","AttributeType":"S"},{"AttributeName":"ContentID","AttributeType":"S"},{"AttributeName":"AccountID","AttributeType":"S"}],
         "GlobalSecondaryIndexes":[
             {"IndexName":"GSI_ByContent","KeySchema":[{"AttributeName":"ContentID","KeyType":"HASH"},{"AttributeName":"WatchedAt","KeyType":"RANGE"}],"Projection":{"ProjectionType":"ALL"}},
             {"IndexName":"GSI_ByAccountDate","KeySchema":[{"AttributeName":"AccountID","KeyType":"HASH"},{"AttributeName":"WatchedAt","KeyType":"RANGE"}],"Projection":{"ProjectionType":"ALL"}}]},
        {"TableName":"MyList","KeySchema":[{"AttributeName":"ProfileID","KeyType":"HASH"},{"AttributeName":"ContentID","KeyType":"RANGE"}],
         "AttributeDefinitions":[{"AttributeName":"ProfileID","AttributeType":"S"},{"AttributeName":"ContentID","AttributeType":"S"},{"AttributeName":"UpdatedAt","AttributeType":"S"}],
         "GlobalSecondaryIndexes":[{"IndexName":"GSI_LastUpdated","KeySchema":[{"AttributeName":"ProfileID","KeyType":"HASH"},{"AttributeName":"UpdatedAt","KeyType":"RANGE"}],"Projection":{"ProjectionType":"ALL"}}]}
    ]
    for definition in definitions:
        name = definition["TableName"]
        try:
            client.describe_table(TableName=name)
            print(f"SKIP: {name} already exists")
            continue
        except client.exceptions.ResourceNotFoundException:
            pass
        client.create_table(**definition, BillingMode="PAY_PER_REQUEST")
        print(f"CREATE requested: {name}")
    print("Wait until all tables and GSIs are ACTIVE before loading records.")

if __name__ == "__main__":
    create_tables()
