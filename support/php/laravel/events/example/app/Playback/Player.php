<?php

namespace App\Playback;

use App\Events\{PlaybackStarted, PlaybackStopped};
use Illuminate\Foundation\Bus\Dispatchable;
use Illuminate\Support\Facades\Event as Events;

final class Player
{
    public function store($song): void
    {
        event(new PlaybackStarted($song));
    }

    public function start($song): void
    {
        PlaybackStarted::dispatch($song);
    }

    public function stop(): void
    {
        Events::dispatch(new PlaybackStopped);
    }

    public function enqueue($song): void
    {
        ArchiveSong::dispatch($song);
    }

    public function report($song): void
    {
        event(new ArchiveSong($song));
        Events::dispatch('playback.started');
    }
}

final class ArchiveSong
{
    use Dispatchable;

    public function handle(): void {}
}
