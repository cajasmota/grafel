<?php
namespace App\Shop;

class Runner {
    public function handle(array $payload): void {
        $command = new $payload['command']();
        $command->execute();
    }

    public function literal(): void {
        $job = new RunJob();
        $job->execute();
    }

    public function ambiguous(array $payload): void {
        $job = new $payload['job']();
        $job->run();
    }

    public function plain(array $payload): void {
        $job = new $payload['job']();
        $job->work();
    }

    public function dynamicMethod(array $payload, string $method): void {
        $job = new $payload['job']();
        $job->$method();
    }
}
