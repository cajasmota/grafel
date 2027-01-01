package com.example.quarkus;

import jakarta.annotation.PostConstruct;
import jakarta.annotation.PreDestroy;

class StartupBean {
    @PostConstruct
    void init() { }

    @PreDestroy
    void close() { }
}
