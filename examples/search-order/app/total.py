def invoice_total(lines):
    total = 0
    for line in lines:
        total += line.price
    return total
