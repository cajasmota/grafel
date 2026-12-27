from shop.celery import app
from orders.signals import order_paid
from orders.tasks import notify, send_mail


def place_order(order_id):
    send_mail.delay(order_id)
    send_mail.apply_async(args=[order_id])
    notify.s(order_id)
    notify.si(order_id)
    app.send_task("orders.tasks.send_mail")
    app.send_task(name="orders.tasks.send_mail")
    app.send_task("reports.daily")
    order_paid.send()
    send_mail(order_id)
