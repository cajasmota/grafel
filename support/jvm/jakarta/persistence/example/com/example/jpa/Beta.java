package com.example.jpa;

import jakarta.persistence.*;

@Entity
@Table(name = "betas")
@NamedQuery(name = "shared.find", query = "SELECT b FROM Beta b")
class Beta {
    @Id Long id;
}
