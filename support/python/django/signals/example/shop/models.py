from django.db import models


class Order(models.Model):
    total = models.IntegerField()


class Book:
    pass


class Author:
    pass
