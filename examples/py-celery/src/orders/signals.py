from django.db.models.signals import post_save
from django.dispatch import Signal, receiver

from orders.models import Order

order_paid = Signal()


@receiver(post_save, sender=Order)
def order_saved(sender, instance, **kwargs):
    return None


def on_order_saved(sender, instance, **kwargs):
    return None


post_save.connect(on_order_saved, sender=Order)


def on_order_paid(sender, instance, **kwargs):
    return None


order_paid.connect(on_order_paid)
