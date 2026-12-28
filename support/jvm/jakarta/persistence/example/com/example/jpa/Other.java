package com.example.jpa;

import jakarta.persistence.*;

@Entity
@Table(name = "other_rows")
@NamedQuery(name = "Bill.findAll", query = "SELECT o FROM Other o")
class Other {
    @Id Long id;
}
