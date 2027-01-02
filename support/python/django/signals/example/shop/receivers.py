from django.dispatch import receiver

from shop.models import Author, Book
from shop.signals import paid, payment_pending, refunded


@receiver(paid)
def on_paid(sender, **kwargs):
    pass


@receiver(paid, sender=Book)
def on_book(sender, **kwargs):
    pass


@receiver(paid, sender=Author)
def on_author(sender, **kwargs):
    pass


@receiver([paid, refunded])
def on_payment_change(sender, **kwargs):
    pass


def audit_payment(sender, **kwargs):
    pass


paid.connect(audit_payment)


@receiver(payment_pending)
def on_pending(sender, **kwargs):
    pass


class Senders:
    key = object()


sentinel = object()


@receiver(paid, sender=sentinel)
def on_sentinel(sender, **kwargs):
    pass


@receiver(paid, sender=Senders.key)
def on_key(sender, **kwargs):
    pass


for model in (Book, Author):
    receiver(paid, sender=model)(audit_payment)


@receiver(paid, sender=make_sender())
def on_made(sender, **kwargs):
    pass
