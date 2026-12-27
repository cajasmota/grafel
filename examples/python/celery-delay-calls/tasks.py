from celery import shared_task

@shared_task
def refresh_building(bid):
    return bid
