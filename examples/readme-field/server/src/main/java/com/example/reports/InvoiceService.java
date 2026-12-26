package com.example.reports;

import org.springframework.stereotype.Service;
import java.util.List;

@Service
public class InvoiceService {
    public List<Invoice> list() {
        return List.of(new Invoice());
    }
}
