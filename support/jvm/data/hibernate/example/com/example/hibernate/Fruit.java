package com.example.hibernate;

import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.NamedQuery;

@Entity
@NamedQuery(name = "Fruit.findAll", query = "SELECT f FROM Fruit f")
public class Fruit {
    @Id
    Long id;
}
