package com.example.jobs;

import org.springframework.scheduling.annotation.Async;
import org.springframework.scheduling.annotation.Scheduled;

public class Jobs {
    @Scheduled(cron = "0 0 * * * *")
    public void hourly() { }

    @Scheduled(fixedRate = 5000)
    public void poll() { }

    @Scheduled(fixedDelay = 1000)
    public void drain() { }

    @Async
    public void send() { }
}
