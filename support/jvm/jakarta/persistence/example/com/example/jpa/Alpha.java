package com.example.jpa;

import jakarta.persistence.*;

@Entity
@Table(name = "alphas")
@NamedQuery(name = "shared.find", query = "SELECT a FROM Alpha a")
class Alpha {
    @Id Long id;
}
