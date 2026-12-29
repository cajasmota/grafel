package com.example.spring;

import org.springframework.scheduling.annotation.Scheduled;

public class SpringTasks {
    @Scheduled(fixedRate = 5000)
    public void poll() {
    }

    @Scheduled(every = "30s")
    public void notQuarkus() {
    }
}
