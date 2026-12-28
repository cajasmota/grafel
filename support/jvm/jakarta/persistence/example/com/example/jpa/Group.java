package com.example.jpa;

import jakarta.persistence.*;

@Entity
@Table(name = "`groups`")
public class Group {
    @Id Long id;
}
