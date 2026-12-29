<?php

namespace App\Controllers;

class ChildRepo {
    public function save(): void {}
}

class UserRepository {
    private ChildRepo $child;
    private ?ChildRepo $nullable;
    private ChildRepo|\stdClass $union;
    private ChildRepo&Other $intersection;
    private \stdClass $external;
    private $noType;

    public function save(): void {}
}

class ServiceHolder {
    private UserRepository $repo;
}

class NestedCalls {
    private UserRepository $repo;

    public function run(ServiceHolder $service): void {
        $this->repo->child->save();
        $service->repo->save();
        $this->repo->noType->save();
        $this->repo->missing->save();
    }

    public function nullable(): void {
        $this->repo->nullable->save();
    }

    public function typedVariants(): void {
        $this->repo->union->save();
        $this->repo->intersection->save();
        $this->repo->external->save();
    }
}

class ChainNode {
    public function next(): ChainNode {
        return $this;
    }

    public function save(): void {}
}

class ChainCalls {
    private ChainNode $node;

    public function run(): void {
        $this->node->next()->next()->next()->next()->next()->next()->next()->next()->next()->next()->save();
    }
}
