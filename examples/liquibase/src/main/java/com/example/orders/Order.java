package com.example.orders;

import javax.persistence.Entity;
import javax.persistence.Table;

@Entity
@Table(name = "orders")
public class Order {
    private Long id;

    public Long getId() { return id; }
}
