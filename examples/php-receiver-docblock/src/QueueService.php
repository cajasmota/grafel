<?php
namespace App\Queue;

class QueueService {
    public function enqueue(): void {}

    /** @return QueueService */
    public static function create() {
        return new self();
    }
}

class OtherService {
    public function enqueue(): void {}
}
