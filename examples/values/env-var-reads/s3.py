import os

class S3Helper:
    def __init__(self):
        self.key = os.getenv("AWS_KEY")
        self.region = os.environ["AWS_REGION"]
