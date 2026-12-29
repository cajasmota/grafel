<?php
namespace App\Services;

class UserRepository {
    public function save(): void {}
}

class Other {
    public function save(): void {}
}

class PropertyCalls {
    private UserRepository $repo;
    private $noType;
    private UserRepository|Other $union;
    private UserRepository&Other $intersection;
    private ?UserRepository $nullable;
    private \DateTimeInterface $external;

    public function __construct(private UserRepository $promoted) {}

    public function callTyped(): void { $this->repo->save(); }

    public function callPromoted(): void { $this->promoted->save(); }

    public function callNullable(): void { $this->nullable->save(); }

    public function callLookalikes($other): void {
        $this->noType->save();
        $this->union->save();
        $this->intersection->save();
        $this->missing->save();
        $this->external->save();
        $other->repo->save();
    }
}
