<?php

namespace App\Elvis;

class Repo {
    public function save(): void {}
}

class AltRepo {
    public function save(): void {}
}

function makeRepo(): Repo {
    return new Repo();
}

class ElvisCalls {
    public function fromFunction(): void {
        $repo = makeRepo() ?: new Repo();
        $repo->save();
    }

    public function fromTyped(?Repo $known): void {
        $repo = $known ?: new Repo();
        $repo->save();
    }

    public function fromConflict(AltRepo $alt): void {
        $repo = $alt ?: new Repo();
        $repo->save();
    }

    public function fromUnknownVar($unknown): void {
        $repo = $unknown ?: new Repo();
        $repo->save();
    }

    public function fromUnknownLiteral(): void {
        $repo = "default" ?: new Repo();
        $repo->save();
    }

    public function fromTernary(bool $flag): void {
        $repo = $flag ? new Repo() : makeRepo();
        $repo->save();
    }

    public function fromCoalesce(): void {
        $repo = makeRepo() ?? new Repo();
        $repo->save();
    }

    public function fromUnion(Repo|AltRepo $union): void {
        $repo = $union ?: new Repo();
        $repo->save();
    }

    public function directUnion(Repo|AltRepo $union): void {
        $union->save();
    }

    public function fromOutsideType(\stdClass $external): void {
        $repo = $external ?: new Repo();
        $repo->save();
    }
}
