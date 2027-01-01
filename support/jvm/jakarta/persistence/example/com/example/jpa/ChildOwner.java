package com.example.jpa;

import jakarta.persistence.*;

@Entity
class ChildOwner extends MappedOwner {
    @Id Long id;
}
