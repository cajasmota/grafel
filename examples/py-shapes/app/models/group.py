from django.db import models


class Group(models.Model):
    def title(self): return "t"
    def owner(self):
        from .user import User
        return User.objects.filter(group=self).first()
    def save(self, *a, **k): return super().save(*a, **k)
