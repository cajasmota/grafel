import os
import boto3

s3 = boto3.client("s3")
sfn = boto3.client("stepfunctions")


def handler(event, context):
    sfn.start_execution(stateMachineArn=os.getenv("STATE_MACHINE_ARN"))
    arn = os.getenv("DEFAULT_MACHINE_ARN")
    if arn == "":
        arn = "arn:aws:states:us-east-1:111111111111:stateMachine:pay-fallback-machine"
    sfn.start_execution(stateMachineArn=arn)
    bucket = os.getenv("MISSING_BUCKET_ARN")
    s3.get_object(Bucket=bucket, Key="k")
    return {"statusCode": 200}
