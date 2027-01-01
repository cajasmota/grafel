package com.example.spring;

import jakarta.annotation.PostConstruct;
import jakarta.annotation.PreDestroy;
import org.springframework.context.annotation.Configuration;

@Configuration
class SpringBean {
    @PostConstruct
    void init() { }

    @PreDestroy
    void close() { }
}
