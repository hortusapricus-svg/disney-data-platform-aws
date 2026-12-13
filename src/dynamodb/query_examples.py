from boto3.dynamodb.conditions import Key
from src.utils.aws_clients import dynamodb_resource

def recent_profile_history(profile_id: str, limit: int = 20):
    return dynamodb_resource().Table("PlaybackEvents").query(
        KeyConditionExpression=Key("ProfileID").eq(profile_id),
        ScanIndexForward=False, Limit=limit
    )

def sessions_for_account(account_id: str):
    return dynamodb_resource().Table("Sessions").query(
        IndexName="GSI_ByAccount",
        KeyConditionExpression=Key("AccountID").eq(account_id)
    )

def account_by_email(email: str):
    return dynamodb_resource().Table("Accounts").query(
        IndexName="GSI_Email", KeyConditionExpression=Key("Email").eq(email), Limit=2
    )
