package com.example.jpa;

import jakarta.persistence.*;

@Entity
@Table(name = "bills")
@NamedQuery(name = "Bill.findAll", query = "SELECT b FROM Bill b")
class Bill {
    @Id Long id;
}
