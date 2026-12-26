import base64

from app.models import Group


span.context.trace_id = 1


def helper(): return Group()
def wrap(name):
    def deco(fn): return fn
    return deco
def header(user, secret):
    return base64.b64encode(f"{user}:{secret}".encode())
def on_bucket(path):
    return f"{path}/b".startswith("s3://")
