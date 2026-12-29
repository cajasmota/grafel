package com.example.spring;

import jakarta.persistence.*;
import org.springframework.stereotype.Component;

@Entity
@Component
class SpringCustomer {
    @Id Long id;
}
