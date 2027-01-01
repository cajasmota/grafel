from django.db import models


class Note(models.Model):
    text = models.CharField(max_length=200)
    closed = models.BooleanField(default=False)


class ActiveManager(models.Manager):
    pass


class Tag(models.Model):
    STATUS_CHOICES = (("open", "Open"), ("closed", "Closed"))
    name = models.CharField(max_length=50)
    objects = models.Manager()
    active = ActiveManager()
