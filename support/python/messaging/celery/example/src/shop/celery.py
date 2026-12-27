from celery import Celery

app = Celery("shop")

app.conf.beat_schedule = {
    "charge": {"task": "orders.tasks.charge", "schedule": 60.0},
}
