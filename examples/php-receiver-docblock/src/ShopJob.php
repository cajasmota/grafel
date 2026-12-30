<?php
namespace App\Shop;

use App\Queue\QueueService as Queue;

class ShopJob {
    /** @var Queue */
    private $service;

    /** @var \App\Queue\QueueService */
    private $direct;

    /** @var Queue|OtherService */
    private $unionService;

    /** @var \App\Missing\QueueService */
    private $external;

    /** @var $dynamic */
    private $dynamic;

    private $missing;

    /** @return Queue */
    public function getQueue() {
        return $this->service;
    }

    /** @return \App\Queue\QueueService */
    public function getDirect() {
        return $this->direct;
    }

    /** @return LocalQueue */
    public function getLocal() {
        return new LocalQueue();
    }

    /** @return Queue|OtherService */
    public function getUnion() {
        return $this->service;
    }

    /** @return \App\Missing\QueueService */
    public function getExternal() {
        return $this->external;
    }

    /** @return $dynamic */
    public function getDynamic() {
        return $this->service;
    }

    /* @return Queue */
    public function getPlain() {
        return $this->service;
    }

    public function getMissing() {
        return $this->service;
    }

    public function run(): void {
        $this->getQueue()->enqueue();
        $this->service->enqueue();
        $this->getDirect()->enqueue();
        $this->direct->enqueue();
        $this->getLocal()->enqueue();
        $this->getUnion()->enqueue();
        $this->unionService->enqueue();
        $this->getExternal()->enqueue();
        $this->external->enqueue();
        $this->getDynamic()->enqueue();
        $this->dynamic->enqueue();
        $this->getPlain()->enqueue();
        $this->missing->enqueue();
        $this->getMissing()->enqueue();
    }

    public function useProperty(): void {
        $this->service->enqueue();
    }

    public function useDirectProperty(): void {
        $this->direct->enqueue();
    }

    public function useDirectGetter(): void {
        $this->getDirect()->enqueue();
    }

    public function useFactory(): void {
        Queue::create()->enqueue();
    }
}

/** @return Queue */
function makeQueue() {
    return new Queue();
}

function useFunction(): void {
    makeQueue()->enqueue();
}

class NamedHolder {
    /** @var Queue $named */
    private $namedService;

    /** @var Queue $first $second */
    private $twoNames;

    public function useNamed(): void {
        $this->namedService->enqueue();
    }

    public function useTwoNames(): void {
        $this->twoNames->enqueue();
    }
}

class BaseJob {
    public function enqueue(): void {}

    /** @return static */
    public static function child() {
        return new static();
    }
}

class ChildJob extends BaseJob {
    public function enqueue(): void {}

    public function runChild(): void {
        ChildJob::child()->enqueue();
    }
}

trait QueueHelper {
    /** @return self */
    public function helper() {
        return $this;
    }

    public function onlyHelper(): void {}
}

class HelperUser {
    use QueueHelper;

    public function onlyHelper(): void {}

    public function useHelper(): void {
        $this->helper()->onlyHelper();
    }
}
