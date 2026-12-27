import boto3

sqs = boto3.client("sqs")

def send():
    sqs.send_message(QueueUrl="https://sqs.us-east-1.amazonaws.com/123456789012/queue-one", MessageBody="a")
    print("x")
    sqs.send_message(QueueUrl="https://sqs.us-east-1.amazonaws.com/123456789012/queue-one", MessageBody="b")
