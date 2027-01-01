package com.example.cdi;

import jakarta.annotation.PostConstruct;
import jakarta.annotation.PreDestroy;
import jakarta.enterprise.context.ApplicationScoped;

@ApplicationScoped
public class Bean {
    @PostConstruct
    void init() { }

    @PreDestroy
    void close() { }
}
