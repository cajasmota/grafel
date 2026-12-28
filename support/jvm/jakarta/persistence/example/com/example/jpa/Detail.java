package com.example.jpa;

import jakarta.persistence.*;

@Entity
@Table(name = "[Order Details]")
public class Detail {
    @Id Long id;
}
