package com.example.inject;

import jakarta.annotation.PostConstruct;
import jakarta.annotation.PreDestroy;
import jakarta.inject.Singleton;

@Singleton
class InjectBean {
    @PostConstruct
    void init() { }

    @PreDestroy
    void close() { }
}
