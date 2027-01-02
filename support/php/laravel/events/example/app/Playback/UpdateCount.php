<?php

namespace App\Playback;

use App\Events\{PlaybackStarted, PlaybackStopped};

final class UpdateCount
{
    public function handle(PlaybackStarted $event): void {}
    public function reset(PlaybackStopped $event): void {}
    public function handleLookalike(PlaybackStarted $event): void {}
}

final class PlaybackSubscriber
{
    public function subscribe($events): array
    {
        return [PlaybackStarted::class => 'onStart', PlaybackStopped::class => 'onStop'];
    }

    public function onStart(PlaybackStarted $event): void {}
    public function onStop(PlaybackStopped $event): void {}
}

final class StopSubscriber
{
    public function subscribe($events): array { return [PlaybackStopped::class => 'record']; }

    public function record(PlaybackStopped $event): void {}
}
