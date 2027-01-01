package com.example.jpa;

import jakarta.persistence.*;

@MappedSuperclass
class MappedOwner {
    @ManyToOne
    private Owner owner;
}
