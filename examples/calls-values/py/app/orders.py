from app.client import api


def list_orders():
    return api.get("/r4/orders")
