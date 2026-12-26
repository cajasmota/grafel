from celery.schedules import crontab

CELERY_BEAT_SCHEDULE = {
    "send-mail": {
        "task": "orders.tasks.send_mail",
        # run early
        "schedule": crontab(hour=2),
    },
    "notify": {"task": "orders.tasks.notify_customer", "schedule": 300.0},
    "odd": {"task": "orders.tasks.notify_customer", "schedule": 1+2},
    "signed": {"task": "orders.tasks.charge", "schedule": -5},
}
