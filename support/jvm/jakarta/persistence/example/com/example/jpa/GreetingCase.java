package com.example.jpa;

import jakarta.persistence.*;

@Entity(name = "greeting")
class GreetingCase {
    @Id Long id;
}
