import os
import boto3

from repo import OrderRepo
from settings import TABLE

s3 = boto3.client("s3")
kinesis = boto3.client("kinesis")
sqs = boto3.client("sqs")
fn = boto3.client("lambda")


def main(event, context):
    OrderRepo(TABLE).save({})
    # case 16: an object written to the bucket.
    s3.put_object(Bucket=os.environ.get("BUCKET"), Key="k", Body=b"x")
    # case 17: a stream.
    kinesis.put_record(StreamName=os.getenv("STREAM"), Data=b"x", PartitionKey="1")
    # case 18: no link, a name built from a part that is not known.
    sqs.send_message(QueueUrl=f"{event['prefix']}-queue", MessageBody="x")
    # case 19: a function by its fixed name.
    fn.invoke(FunctionName="report-fn", Payload=b"{}")
    # case 20: no link, the table comes with the event.
    ddb = boto3.client("dynamodb")
    ddb.get_item(TableName=event["table"], Key={})
