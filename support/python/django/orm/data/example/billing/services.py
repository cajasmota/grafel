from billing.models.invoice import Invoice


def invoices():
    return Invoice.objects.all()
