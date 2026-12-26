from app.total import invoice_total


def test_invoice_total():
    assert invoice_total([]) == 0


def test_invoice_total_closed():
    assert invoice_total([]) == 0
