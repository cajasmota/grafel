from django.db import models


class Note(models.Model):
    text = models.CharField(max_length=200)
    closed = models.BooleanField(default=False)


class Tag(models.Model):
    name = models.CharField(max_length=50)
