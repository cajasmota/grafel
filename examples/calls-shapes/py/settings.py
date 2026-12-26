import os

TABLE = None


def load():
    global TABLE
    TABLE = os.environ["TABLE_NAME"]

OUTPUT = None
