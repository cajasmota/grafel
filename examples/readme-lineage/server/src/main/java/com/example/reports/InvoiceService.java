package com.example.reports;

import org.springframework.stereotype.Service;
import java.util.List;

@Service
public class InvoiceService {
    private final InvoiceRepository invoices;

    public InvoiceService(InvoiceRepository invoices) {
        this.invoices = invoices;
    }

    public List<Invoice> list() {
        return invoices.findByAmountDueIsNotNull();
    }
}
