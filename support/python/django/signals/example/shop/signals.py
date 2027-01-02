from django.db.models.signals import post_save
from django.dispatch import Signal, receiver

from shop.models import Order

order_paid = Signal()
paid = Signal()
refunded = Signal()
payment_pending = Signal()


@receiver(post_save, sender=Order)
def on_order_saved(sender, instance, **kwargs):
    order_paid.send(sender=Order)


def on_order_paid(sender, **kwargs):
    pass


order_paid.connect(on_order_paid, sender=Order)
