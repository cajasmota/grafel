<?php

namespace App\Jobs;

use Illuminate\Foundation\Bus\Dispatchable;
use Illuminate\Bus\Queueable;
use Illuminate\Contracts\Queue\ShouldQueue;

abstract class AbstractPackingJob
{
    use Dispatchable;

    public function handle(): void {}
}

class Pack extends AbstractPackingJob
{
    use Queueable;

    public function handle(): void {}
}

class PackingJob extends Pack {}

class PackingFromAbstract extends AbstractPackingJob {}

class Release implements ShouldQueue
{
    public function handle(): void {}
}
