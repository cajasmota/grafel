<?php
namespace Drupal\shop;

class Repo {
    public function save(): void {}
}

class AltRepo {
    public function save(): void {}
}

class CoalescePropHolder {
    private Repo $repo;
    private AltRepo $alt;
    private $untyped;
    private Repo|AltRepo $union;

    public function useRepo($maybe): void {
        $selected = $maybe ?? $this->repo;
        $selected->save();
    }

    public function useAlt($maybe): void {
        $selected = $maybe ?? $this->alt;
        $selected->save();
    }

    public function agreeing(?Repo $maybe): void {
        $selected = $maybe ?? $this->repo;
        $selected->save();
    }

    public function conflicting(?AltRepo $maybe): void {
        $selected = $maybe ?? $this->repo;
        $selected->save();
    }

    public function untypedLookalike($maybe): void {
        $selected = $maybe ?? $this->untyped;
        $selected->save();
    }

    public function missingLookalike($maybe): void {
        $selected = $maybe ?? $this->missing;
        $selected->save();
    }

    public function unionLookalike($maybe): void {
        $selected = $maybe ?? $this->union;
        $selected->save();
    }

    public function directNew($maybe): void {
        ($maybe ?? new Repo())->save();
    }

    public function directFunction($maybe): void {
        ($maybe ?? make_repo())->save();
    }

    public function typedProperty(): void {
        $this->repo->save();
    }

    public function aliasProperty(): void {
        $alias = $this->alt;
        $selected = $alias ?? $this->repo;
        $selected->save();
    }

    public function aliasParam(?AltRepo $maybe): void {
        $alias = $maybe;
        $selected = $alias ?? $this->repo;
        $selected->save();
    }

    public function aliasFunction(): void {
        $alias = make_alt();
        $selected = $alias ?? $this->repo;
        $selected->save();
    }
}

function make_alt(): AltRepo {
    return new AltRepo();
}

class ChainHolder {
    public function next(): ChainHolder {
        return $this;
    }

    public function save(): void {}

    public function c13(): void {
        $this->next()->next()->next()->next()->next()->next()->next()->next()->next()->next()->next()->next()->next()->save();
    }
}
