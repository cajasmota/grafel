package com.example.inject;

import javax.annotation.PostConstruct;
import javax.annotation.PreDestroy;
import javax.inject.Singleton;

@Singleton
class JavaxInjectBean {
    @PostConstruct
    void init() { }

    @PreDestroy
    void close() { }
}
