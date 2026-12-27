from orders.models import Order, Customer, Item
from orders.models import Order as Ord
from orders import models as om


class Ghost:
    pass


def list_orders():
    return Order.objects.filter(status="open").first()


def first_order():
    return Order.objects.order_by("id").first()


def create_order():
    return Order.objects.create(status="new")


def bulk_orders():
    Order.objects.bulk_create([])


def update_or_create_order():
    Order.objects.update_or_create(status="new")


def get_or_create_order():
    Order.objects.get_or_create(status="new")


def bulk_update_orders():
    Order.objects.bulk_update([], ["status"])


def update_open():
    Order.objects.filter(status="open").update(status="done")


def delete_open():
    Order.objects.filter(status="open").delete()


def save_new():
    o = Order()
    o.save()


def save_from_get():
    o = Order.objects.get(id=1)
    o.save()


def delete_first():
    o = Order.objects.filter(id=1).first()
    o.delete()


def save_loop():
    for o in Order.objects.all():
        o.save()


def save_annotated(order: Order):
    order.save()


def related_items(order: Order):
    return order.items.all()


def no_related(order: Order):
    return order.owner.all()


def alias_read():
    return Ord.objects.all()


def module_read():
    return om.Order.objects.all()


def custom_manager():
    return Order.active.all()


def customer_override():
    return Customer.objects.all()


def non_model():
    return Ghost.objects.all()
