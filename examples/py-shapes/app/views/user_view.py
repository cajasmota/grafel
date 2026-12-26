import asyncio
from typing import Dict, List, Optional
from app import models as m
from ..models import Group, User
from ..util import helper as h, wrap


class Base:
    def __init__(self, svc=None):
        self.group = Group.objects.get(id=1)
        self.users: List[User] = []
    def shared(self): return self


class View(Base):
    @wrap("x")
    def get(self, request, user: Optional[User] = None):
        self.group.title(); self.shared().get(1); super().shared()
        for u in User.objects.filter(a=1).order_by("b"): u.display()
        [x.display() for x in self.users if x.boss.display()]
        found = None
        if request: found = m.User.make("n")
        found.display(); user.display()
        g, made = Group.objects.get_or_create(id=1); g.save()
        by: Dict[str, Group] = {}
        for k, v in by.items(): v.title()
        by["a"].title(); h().title()
        def inner(): return User()
        inner().display(); request.unknown()
        with open("f") as f: f.read()
        return sorted(self.users, key=lambda q: q.display())

    async def slow(self): return self.group
    async def outer(self): return (await self.slow()).title()


def main(): return asyncio.run(View().outer())
