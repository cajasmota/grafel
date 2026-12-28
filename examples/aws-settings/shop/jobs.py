import boto3
from django.conf import settings

s3 = boto3.client("s3")
ddb = boto3.client("dynamodb")


def save(item):
    ddb.put_item(TableName=settings.TABLE, Item=item)


def download(key):
    return s3.get_object(Bucket=settings.BUCKET, Key=key)
