package com.example.jpa;

import jakarta.persistence.*;

@Embeddable
class Address {
    String street;
}
