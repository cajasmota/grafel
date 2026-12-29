package com.example.jpa;

import jakarta.persistence.*;
import java.util.Set;

@Entity
@Table(name = "vets")
class Vet {
    @Id Long id;

    @JoinTable(name = "vet_specialties")
    Set<String> specialties;

    @JoinTable
    Set<String> unassigned;
}
