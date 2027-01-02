<?php

namespace App\Http\Controllers;

use App\Jobs\Pack;
use App\Jobs\PackingFromAbstract;
use App\Jobs\PackingJob;
use App\Jobs\Release;
use App\Jobs\Ship as Shipment;
use Illuminate\Console\Command;
use Illuminate\Console\Scheduling\Schedule;
use Illuminate\Contracts\Bus\Dispatcher;
use Illuminate\Contracts\Queue\ShouldQueue;
use Illuminate\Foundation\Bus\DispatchesJobs;
use Illuminate\Support\Facades\Bus as JobBus;
use Illuminate\Support\Facades\Queue;

class ShippingController
{
    use DispatchesJobs;

    private Dispatcher $dispatcher;

    public function __construct(private Dispatcher $bus)
    {
        $this->dispatcher = $bus;
    }

    public function index(int $id): void
    {
        Shipment::dispatch($id);
    }

    public function sync(int $id): void
    {
        Shipment::dispatchSync($id);
    }

    public function whenReady(int $id): void
    {
        Shipment::dispatchIf($id > 0, $id);
    }

    public function unlessCancelled(int $id): void
    {
        Shipment::dispatchUnless($id < 0, $id);
    }

    public function afterResponse(int $id): void
    {
        Shipment::dispatchAfterResponse($id);
    }

    public function helper(int $id): void
    {
        dispatch(new Shipment($id));
    }

    public function bus(int $id): void
    {
        JobBus::dispatch(new Shipment($id));
        JobBus::dispatch(new Release);
    }

    public function chain(int $id, mixed $unknown): void
    {
        JobBus::chain([new Pack, new Shipment($id), $unknown])->dispatch();
    }

    public function batch(int $id): void
    {
        JobBus::batch([[new Shipment($id), new Pack], new Shipment($id)])->dispatch();
    }

    public function push(int $id): void
    {
        Queue::push(new Shipment($id));
    }

    public function pushNamed(int $id): void
    {
        Queue::push(data: new Shipment($id), job: new Pack);
    }

    public function inheritedHandler(): void
    {
        PackingJob::dispatch();
        PackingFromAbstract::dispatch();
    }

    public function throughTrait(int $id): void
    {
        $this->dispatch(new Shipment($id));
    }

    public function schedule(int $id, Schedule $schedule): void
    {
        $schedule->job(new Shipment($id));
    }

    public function local(int $id): void
    {
        $job = new Shipment($id);
        dispatch($job);
    }

    public function conditional(int $id): void
    {
        if ($id > 0) {
            $job = new Shipment($id);
            dispatch($job);
        }
    }

    public function enclosingAssignment(int $id): void
    {
        if ($id > 0) {
            $job = new Shipment($id);
            if ($id > 1) {
                dispatch($job);
            }
        }
    }

    public function bodyAssignment(int $id): void
    {
        $job = new Shipment($id);
        if ($id > 0) {
            dispatch($job);
        }
    }

    public function throughDispatcher(int $id, Dispatcher $dispatcher): void
    {
        $dispatcher->dispatch(new Shipment($id));
    }

    public function throughPromotedDispatcher(int $id): void
    {
        $this->bus->dispatch(new Shipment($id));
    }

    public function throughDeclaredDispatcher(int $id): void
    {
        $this->dispatcher->dispatch(new Shipment($id));
    }

    public function unrelated(int $id, OtherDispatcher $schedule, mixed $unknown): void
    {
        $callable = Shipment::dispatch(...);
        Queue::push(data: new Shipment($id), other: new Pack);
        $job = new Shipment($id);
        $job = $unknown;
        dispatch($job);
        OtherDispatcher::dispatch($id);
        JobBus::dispatch(new OtherDispatcher);
        JobBus::dispatch(Shipment::make($id));
        $schedule->job(new Shipment($id));
        if ($id > 0) {
            $job = new Shipment($id);
        }
        dispatch($job);
        $job = new Shipment($id);
        $job = new class {};
        dispatch($job);
    }
}

class OtherDispatcher
{
    public static function dispatch(int $id): void {}
    public function job(object $value): void {}
    public function handle(): void {}
}

class LooksLikeMiddleware
{
    public function handle(): void {}
}

class ShippingCommand extends Command
{
    public function handle(): void {}
}

class QueuedListener implements ShouldQueue
{
    public function handle(): void {}
}
