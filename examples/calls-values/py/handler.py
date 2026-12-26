import os
import boto3

s3 = boto3.client("s3")


def handle(event, context):
    bucket = os.environ.get("BUCKET", "reports")
    s3.get_object(Bucket=bucket, Key="k")


class Repo:
    def __init__(self, name):
        self.table = boto3.resource("dynamodb").Table(name)

    def put(self, item):
        self.table.put_item(Item=item)


def call_repo():
    Repo("RepoTable").put({})


def call_kw_repo():
    Repo(name="KwTable").put({})
