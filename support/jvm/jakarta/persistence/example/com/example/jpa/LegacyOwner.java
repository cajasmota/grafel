package com.example.jpa;

import javax.persistence.*;

@Entity
class LegacyOwner {
    @Id Long id;

    @ManyToOne
    private Owner owner;
}
