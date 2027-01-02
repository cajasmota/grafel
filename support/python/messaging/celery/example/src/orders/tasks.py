from celery import shared_task

from shop.celery import app
from config import TASK_NAME


@shared_task
def send_mail(order_id):
    return order_id


@app.task(name="orders.tasks.notify_customer")
def notify(order_id):
    return order_id


@app.task(bind=True)
def charge(order_id):
    return order_id



@app.task(name=TASK_NAME)
def imported_name():
    return None


@app.task(name=NOPE)
def unknown_name():
    return None


MAIL_TASK = "mail.send"


@shared_task(name=MAIL_TASK)
def deliver_mail(order_id):
    return order_id
