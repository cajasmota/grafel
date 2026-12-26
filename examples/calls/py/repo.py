import os
import boto3

ddb = boto3.resource("dynamodb")


class OrderRepo:
    def __init__(self, table_name):
        self.table = ddb.Table(table_name)

    # case 15: a handle object made from the environment variable.
    def save(self, item):
        self.table.put_item(Item=item)
