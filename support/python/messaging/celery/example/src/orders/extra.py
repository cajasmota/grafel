import socket
import sqlite3

from shop.celery import app
from orders.models import Order


class Router:
    def connect(self, handler, sender=None):
        return None


router = Router()


@app.task
def sync_orders():
    return None


def plain_handler(sender, **kwargs):
    return None


def run_checks():
    router.connect(plain_handler, sender=Order)
    sqlite3.connect("orders.sqlite3")
    sock = socket.socket()
    sock.connect(("localhost", 8000))
    app.send_task(name="orders.extra.sync_orders")


def signature(name):
    return name


def by_project_signature():
    return signature("mail.send")
