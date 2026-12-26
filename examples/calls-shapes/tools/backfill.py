import boto3

sqs = boto3.client("sqs")

# s14: tool code is marked.
def run():
    sqs.send_message(QueueUrl="backfill-queue", MessageBody="x")
