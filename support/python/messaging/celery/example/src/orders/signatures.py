import inspect

import celery
from celery import chain, group, signature

from orders.tasks import MAIL_TASK, notify
from shop.celery import app


def by_signature():
    signature("mail.send", args=(1,)).delay()


def by_app_signature():
    app.signature("mail.send").apply_async()


def by_module_signature():
    celery.signature("mail.send").delay()


def by_constant_signature():
    signature(MAIL_TASK).delay()


def by_unknown_signature(name):
    signature(name).delay()


def by_chain_signature():
    chain(signature("mail.send"), notify.s(1)).delay()


def by_group_signature():
    group(signature("mail.send"), notify.s(1)).apply_async()


def inspect_signature(f):
    return inspect.signature(f)
