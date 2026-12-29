package com.example.jpa;

import jakarta.persistence.*;

@Entity(name = "ignored_name")
@Table(name = "chosen_table")
class TableWins {
    @Id Long id;
}
