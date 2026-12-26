from app.total import invoice_total
from app.store import store_invoice


def check_all():
    store_invoice(invoice_total([]))
