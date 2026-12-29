package com.example.panache;

import io.quarkus.hibernate.reactive.panache.PanacheEntity;
import jakarta.persistence.Entity;

@Entity
public class Price extends PanacheEntity {
    public Double value;
}
