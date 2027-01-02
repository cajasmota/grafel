from shop.models import Book
from shop.receivers import Senders, sentinel
from shop.signals import paid, refunded


def pay():
    paid.send(sender=Book)


def refund():
    refunded.send_robust(Book)


class Checkout:
    def complete(self):
        paid.send(sender=self.__class__)


def retry(sender):
    paid.send(sender=sender)


def announce():
    paid.send(sender=sentinel)
    paid.send(sender=Senders.key)
