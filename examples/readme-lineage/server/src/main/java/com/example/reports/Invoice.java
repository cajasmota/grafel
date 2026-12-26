package com.example.reports;

import javax.persistence.Entity;
import javax.persistence.Id;
import javax.persistence.Table;
import java.math.BigDecimal;

@Entity
@Table(name = "invoices")
public class Invoice {
    @Id
    private Long id;
    private BigDecimal amountDue;

    public Long getId() { return id; }
    public BigDecimal getAmountDue() { return amountDue; }
}
