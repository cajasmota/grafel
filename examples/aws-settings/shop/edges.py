import os
import boto3


class Edges:
    def __init__(self):
        self.client = boto3.client("s3")

    def either(self, key):
        bucket = os.getenv("BUCKET_A") or os.getenv("BUCKET_B")
        return self.client.get_object(Bucket=bucket, Key=key)

    def raw(self, key, bucket):
        return self.client.get_object(Bucket=bucket, Key=key)
