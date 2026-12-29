package com.example.jpa;

import jakarta.persistence.*;

@Entity(name = "PersonForEntity")
class Person {
    @Id Long id;
}
