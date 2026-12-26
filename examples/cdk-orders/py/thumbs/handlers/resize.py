import os

import boto3

s3 = boto3.client("s3")


def main(event, context):
    for record in event["Records"]:
        source = record["s3"]["bucket"]["name"]
        key = record["s3"]["object"]["key"]
        original = s3.get_object(Bucket=source, Key=key)["Body"].read()
        s3.put_object(Bucket=os.environ["THUMB_BUCKET"], Key="thumbs/" + key, Body=original[:1024])
