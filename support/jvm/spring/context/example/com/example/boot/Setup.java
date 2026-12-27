package com.example.boot;

import jakarta.annotation.PostConstruct;
import jakarta.annotation.PreDestroy;
import org.springframework.boot.ApplicationArguments;
import org.springframework.boot.ApplicationRunner;
import org.springframework.context.annotation.Bean;

public class Setup implements ApplicationRunner {
    @Bean
    public Setup setup() { return this; }

    @PostConstruct
    public void init() { }

    @PreDestroy
    public void close() { }

    public void run(ApplicationArguments args) { }
}
