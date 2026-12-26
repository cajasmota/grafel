class InvoiceDto:
    def get_invoice_total(self):
        return self._total

    def set_invoice_total(self, value):
        self._total = value

    def invoice_total_text(self):
        return str(self._total)
