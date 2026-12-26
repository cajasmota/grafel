from app.models import Group


def helper(): return Group()
def wrap(name):
    def deco(fn): return fn
    return deco
