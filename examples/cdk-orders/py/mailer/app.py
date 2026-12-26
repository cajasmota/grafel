import json
import os

import boto3

dynamo = boto3.resource("dynamodb")
sns = boto3.client("sns")


def handler(event, context):
    log = dynamo.Table(os.environ["MAIL_LOG_TABLE"])
    # Set by no stack: the code falls back to not keeping bounces.
    bounce_bucket = os.environ.get("BOUNCE_BUCKET")
    for record in event["Records"]:
        body = json.loads(record["body"])
        log.put_item(Item={"eventId": record["messageId"], "body": json.dumps(body)})
        if body.get("bounced"):
            sns.publish(TopicArn=os.environ["ALERTS_TOPIC_ARN"], Message="mail bounced")
            if bounce_bucket:
                boto3.client("s3").put_object(Bucket=bounce_bucket, Key=record["messageId"], Body=record["body"])
