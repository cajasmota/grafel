package com.example.shop;

import javax.persistence.Entity;

@Entity
public class Customer {
    private Long id;
    private String name;

    public Long getId() { return id; }
    public String getName() { return name; }
}
