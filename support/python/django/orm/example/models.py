from django.db import models


class RootThing(models.Model):
    name = models.CharField(max_length=100)


class RootOther(models.Model):
    thing = models.ForeignKey("RootThing", on_delete=models.CASCADE)
    app_thing = models.ForeignKey("app.RootThing", on_delete=models.CASCADE)
