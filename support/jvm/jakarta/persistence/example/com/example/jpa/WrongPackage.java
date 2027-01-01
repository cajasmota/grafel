package com.example.jpa;

import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import com.example.other.ManyToOne;

@Entity
class WrongPackage {
    @Id Long id;

    @ManyToOne
    private Owner owner;
}
