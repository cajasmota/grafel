<?php

namespace App\Jobs;

use Illuminate\Contracts\Queue\ShouldQueue;
use Illuminate\Foundation\Bus\Dispatchable;

class Ship implements ShouldQueue
{
    use Dispatchable;

    public function __construct(public int $id = 0) {}

    public function handle(): void {}
}
