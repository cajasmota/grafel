package com.example.both;

import jakarta.annotation.PostConstruct;
import jakarta.annotation.PreDestroy;

class BothBean {
    @PostConstruct
    void init() { }

    @PreDestroy
    void close() { }
}
