import os
import requests

from consts import BASE


class Service:
    def __init__(self, base):
        self.base = base
        self.root = "/from-init"

    def show(self, ident):
        send(f"{self.root}/{ident}")
        send("%s/%s" % (BASE, ident))
        send("{}/{}".format(BASE, ident))
        send(os.environ.get("SERVICE_URL", "/default"))
        send(self.base)
        send(self.root)
        send(BASE)


def fetch_items():
    return requests.get("/items")


def fetch_path(path):
    return requests.get(path)


def use_fetch():
    return fetch_path("/orders")
