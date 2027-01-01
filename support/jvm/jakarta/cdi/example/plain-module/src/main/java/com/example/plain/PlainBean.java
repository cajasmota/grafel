package com.example.plain;

import jakarta.annotation.PostConstruct;
import jakarta.annotation.PreDestroy;

class PlainBean {
    @PostConstruct
    void init() { }

    @PreDestroy
    void close() { }
}
