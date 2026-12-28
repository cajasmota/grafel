package com.example.jpa;

import jakarta.persistence.*;

@Entity
@Table(name = "held_invoices")
@NamedQueries({
    @NamedQuery(name = "HeldInvoice.findAll", query = "SELECT o FROM HeldInvoice o"),
    @NamedQuery(name = "HeldInvoice.close", query = "UPDATE HeldInvoice o SET o.open = false")
})
@NamedNativeQuery(name = "HeldInvoice.nativeRead", query = "SELECT * FROM billing.legacy_bills")
class HeldInvoice {
    @Id Long id;
    boolean open;
}
