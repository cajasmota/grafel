from app.total import invoice_total
from app.store import store_invoice


def close_invoice(event):
    total = invoice_total(event.lines)
    store_invoice(total)
    return total
