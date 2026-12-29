package com.example.jpa;

import jakarta.persistence.*;

@Entity
@Table(schema = "app")
class UnnamedTable {
    @Id Long id;
}
