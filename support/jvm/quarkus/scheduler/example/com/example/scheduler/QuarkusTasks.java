package com.example.scheduler;

import io.quarkus.scheduler.Scheduled;

public class QuarkusTasks {
    @Scheduled(every = "10s", identity = "task-job")
    public void task() {
    }

    @Scheduled(every = "${task.every}")
    public void configured() {
    }

    @Scheduled(identity = "no-every")
    public void noEvery() {
    }
}

abstract class AbstractTasks {
    @Scheduled(every = "20s", identity = "abstract-job")
    public abstract void abstractTask();
}

interface TaskApi {
    @Scheduled(every = "7s")
    void tick();
}
