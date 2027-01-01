from django.db import models


class ForeignKey(models.CharField):
    pass


class CustomForeignKey(models.ForeignKey):
    pass
