<?php
namespace Drupal\shop;

class Repo {
    public function save() {}
}

class AltRepo {
    public function save() {}
}

function repoProvider(): Repo {}

function altProvider(): AltRepo {}

function noReturnProvider() {}

class CoalesceReturnCalls {
    public function fromProvider(?Repo $maybe): void {
        $repo = $maybe ?? repoProvider();
        $repo->save();
    }

    public function fromUnknown($maybe): void {
        $repo = $maybe ?? repoProvider();
        $repo->save();
    }

    public function fromConflict(?AltRepo $maybe): void {
        $repo = $maybe ?? repoProvider();
        $repo->save();
    }

    public function fromAlt(?Repo $maybe): void {
        $repo = $maybe ?? altProvider();
        $repo->save();
    }

    public function fromUnknownReturn(?Repo $maybe): void {
        $repo = $maybe ?? noReturnProvider();
        $repo->save();
    }

    public function fromExternal(?Repo $maybe): void {
        $repo = $maybe ?? externalProvider();
        $repo->save();
    }

    public function fromNew(?Repo $maybe): void {
        $repo = $maybe ?? new Repo();
        $repo->save();
    }

    public function selfConflict(?AltRepo $repo): void {
        $repo = $repo ?? repoProvider();
        $repo->save();
    }

    public function selfOther(?Repo $repo): void {
        $repo = $repo ?? altProvider();
        $repo->save();
    }

    public function selfAgree(?Repo $repo): void {
        $repo = $repo ?? repoProvider();
        $repo->save();
    }

    public function leftAssignedAlt(): void {
        $maybe = altProvider();
        $repo = $maybe ?? repoProvider();
        $repo->save();
    }

    public function nestedLeftAlt(): void {
        $maybe = altProvider();
        $alt = $maybe ?? altProvider();
        $repo = $alt ?? repoProvider();
        $repo->save();
    }

    public function nestedProvider(): void {
        $maybe = repoProvider();
        $repo = $maybe ?? repoProvider();
        $repo->save();
    }

    public function directCall(): void {
        repoProvider()->save();
    }
}

function externalProvider(): \DateTimeInterface {}
