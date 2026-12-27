import boto3

s3 = boto3.client("s3")
sqs = boto3.client("sqs")

class Tools:
    def one(self):
        return 1

s3.put_object(Bucket="bucket-top", Key="k")
