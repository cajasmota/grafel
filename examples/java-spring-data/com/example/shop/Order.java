package com.example.shop;

import javax.persistence.Entity;
import javax.persistence.Table;

@Entity
@Table(name = "orders")
public class Order {
    private Long id;
    private String customer;
    private String status;

    public Long getId() { return id; }
    public String getCustomer() { return customer; }
    public String getStatus() { return status; }
    public void setStatus(String status) { this.status = status; }
}
