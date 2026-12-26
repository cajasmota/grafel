from django.db import models


class ActiveManager(models.Manager):
    def active(self):
        return self.get_queryset().filter(status="open")


class BaseModel(models.Model):
    class Meta:
        abstract = True


class Customer(models.Model):
    name = models.CharField(max_length=100)

    class Meta:
        db_table = "crm_customers"


class Order(BaseModel):
    status = models.CharField(max_length=20)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    active = ActiveManager()


class Item(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    owner = models.ForeignKey(Customer, on_delete=models.CASCADE)
