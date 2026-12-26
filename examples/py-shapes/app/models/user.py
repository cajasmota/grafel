from django.db import models


class UserQuerySet:
    def active(self): return self


class User(models.Model):
    group = models.ForeignKey("Group", on_delete=models.CASCADE)

    class Meta:
        ordering = ["id"]

    def display(self): return self.group.title()

    @property
    def boss(self): return self.group.owner()

    @staticmethod
    def make(name: str) -> "User": return User()

    @classmethod
    def build(cls): return cls.make("x").display()
