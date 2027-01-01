package com.example.mixed;

import jakarta.annotation.PostConstruct;
import jakarta.annotation.PreDestroy;
import jakarta.enterprise.context.ApplicationScoped;
import org.springframework.context.annotation.Configuration;

@Configuration
@ApplicationScoped
class MixedBean {
    @PostConstruct
    void init() { }

    @PreDestroy
    void close() { }
}
