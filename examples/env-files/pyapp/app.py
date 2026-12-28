import os
import requests


def fetch_orders():
    return requests.get(f"{os.environ.get('PY_API')}/orders")
