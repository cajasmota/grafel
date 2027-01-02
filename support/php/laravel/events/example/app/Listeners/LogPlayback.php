<?php

namespace App\Listeners;

use App\Events\{PlaybackStarted, PlaybackStopped};
use Vendor\MissingEvent;

final class LogPlayback
{
    public function handlePlayback(PlaybackStarted|PlaybackStopped $event): void {}
    public function __invoke(PlaybackStopped $event): void {}
    public function handleMissing(MissingEvent $event): void {}
    public function handleUntyped($event, PlaybackStarted $context): void {}
    private function handlePrivate(PlaybackStarted $event): void {}
}
