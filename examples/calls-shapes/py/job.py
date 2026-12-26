import os

import boto3

import settings

ddb = boto3.client("dynamodb")
sqs = boto3.client("sqs")


# s12b: a parameter.
def send(url):
    sqs.send_message(QueueUrl=url, MessageBody="x")


def handle(event, context):
    settings.load()
    # s12a: a module variable set in a function.
    ddb.put_item(TableName=settings.TABLE, Item={})
    send(os.environ["JOBS_URL"])
    # n3: no link, a part of the name is a variable that nothing sets.
    sqs.send_message(QueueUrl=os.path.expandvars("${UNSET}-queue"), MessageBody="x")
    # n8: no link, only a test sets the variable.
    boto3.client("s3").put_object(Bucket=settings.OUTPUT, Key="k", Body=b"x")
