package com.example.panache;

import io.quarkus.hibernate.orm.panache.PanacheEntity;
import jakarta.persistence.Entity;
import jakarta.persistence.Table;

@Entity
@Table(name = "fruitEntity")
public class FruitEntity extends PanacheEntity {
    public String name;

    public static FruitEntity byName(String name) {
        return find("name", name).firstResult();
    }
}
