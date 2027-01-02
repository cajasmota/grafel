<?php

namespace App\Providers;

use App\Events\{PlaybackStarted, PlaybackStopped};
use App\Playback\{UpdateCount, PlaybackSubscriber, StopSubscriber};
use Illuminate\Foundation\Support\Providers\EventServiceProvider as Provider;
use Illuminate\Support\Facades\Event as Events;

final class EventServiceProvider extends Provider
{
    protected $listen = [PlaybackStarted::class => [UpdateCount::class]];
    protected $subscribe = [PlaybackSubscriber::class];

    public function boot(): void
    {
        Events::listen(PlaybackStopped::class, [UpdateCount::class, 'reset']);
        Events::listen(fn (PlaybackStarted $event) => null);
        Events::listen('playback.started', [UpdateCount::class, 'handleLookalike']);
        Events::subscribe(StopSubscriber::class);
    }
}
