import os
import boto3
import dotenv


class S3Helper:
    _s3_client = boto3.client("s3", region_name=os.getenv("AWS_REGION"))

    def __init__(self):
        dotenv.load_dotenv()
        self.bucket_name = os.getenv("AWS_BUCKET_NAME")
        self.s3_client = self._s3_client

    def read_file(self, file_key, bucket_name=None):
        if bucket_name is None:
            bucket_name = self.bucket_name
        return self.s3_client.get_object(Bucket=bucket_name, Key=file_key)

    def upload(self, name, bucket_name=None):
        return self.s3_client.upload_file(name, bucket_name or self.bucket_name, name)

    def upload_obj(self, name):
        return self.s3_client.upload_fileobj(name, Bucket=self.bucket_name, Key=name)

    def download(self, key):
        return self.s3_client.download_file(self.bucket_name, key, key)

    def download_obj(self, key):
        return self.s3_client.download_fileobj(self.bucket_name, key, key)
