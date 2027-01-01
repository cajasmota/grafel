package com.example.cdi;

import javax.annotation.PostConstruct;
import javax.annotation.PreDestroy;
import jakarta.enterprise.context.RequestScoped;

@RequestScoped
public class LegacyBean {
    @PostConstruct
    void open() { }

    @PreDestroy
    void stop() { }
}
