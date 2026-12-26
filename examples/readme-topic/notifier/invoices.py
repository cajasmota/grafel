from confluent_kafka import Consumer


def receive_invoices():
    consumer = Consumer({"group.id": "notifier"})
    consumer.subscribe(topics=["invoices.created"])
    while True:
        message = consumer.poll(1.0)
        if message is not None:
            notify(message.value())
