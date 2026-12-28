import os
import boto3


class Files:
    def __init__(self):
        self.client = boto3.client("s3")
        self.bucket = os.getenv("AWS_BUCKET_NAME")

    def load(self, key, bucket=None):
        if bucket is None:
            bucket = self.bucket
        return self.client.get_object(Bucket=bucket, Key=key)

    def store(self, key, body):
        return self.client.put_object(Bucket=self.bucket, Key=key, Body=body)
