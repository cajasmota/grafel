<?php

namespace App\Controllers\Coalesce;

class Repo {
    public function save(): void {}
}

class AltRepo {
    public function save(): void {}
}

class CoalesceCalls {
    public function fromNew($maybe): void {
        $repo = $maybe ?? new Repo();
        $repo->save();
    }

    public function fromAlt($maybe): void {
        $other = $maybe ?? new AltRepo();
        $other->save();
    }

    public function fromFallback($maybe, ?Repo $fallback): void {
        $repo = $maybe ?? $fallback;
        $repo->save();
    }

    public function fromAgree(?Repo $fallback): void {
        $repo = $fallback ?? new Repo();
        $repo->save();
    }

    public function fromConflict(?Repo $known): void {
        $repo = $known ?? new AltRepo();
        $repo->save();
    }

    public function fromUnknown($maybe, $fallback): void {
        $repo = $maybe ?? $fallback;
        $repo->save();
    }

    public function fromDirectCoalesce($maybe): void {
        ($maybe ?? new Repo())->save();
    }

    public function fromNestedConflict(?AltRepo $known, ?Repo $other): void {
        $repo = $known ?? ($other ?? new Repo());
        $repo->save();
    }

    public function fromChainConflict(?AltRepo $known, ?Repo $other): void {
        $repo = $known ?? $other ?? new Repo();
        $repo->save();
    }
}
