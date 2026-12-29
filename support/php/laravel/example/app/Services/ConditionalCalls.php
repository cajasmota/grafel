<?php
namespace App\Conditional;

class Repo {
    public function save(): void {}
}

class AltRepo {
    public function save(): void {}
}

class ConditionalCalls {
    public function sameType(bool $ok): void {
        $repo = $ok ? new Repo() : new Repo();
        $repo->save();
    }

    public function mixedType(bool $ok): void {
        $repo = $ok ? new Repo() : new AltRepo();
        $repo->save();
    }

    public function unknownBranch(bool $ok, $unknown): void {
        $repo = $ok ? new Repo() : $unknown;
        $repo->save();
    }

    public function shortUntyped(bool $ok): void {
        $repo = $ok ?: new Repo();
        $repo->save();
    }

    public function shortTyped(Repo $fallback): void {
        $repo = $fallback ?: new Repo();
        $repo->save();
    }

    public function directNew(): void {
        $repo = new Repo();
        $repo->save();
    }

    public function directVariable(Repo $repo): void {
        $repo->save();
    }

    public function reassignedBranch(bool $ok): void {
        $x = new AltRepo();
        $y = $ok ? $x : new Repo();
        $x = new Repo();
        $y->save();
    }

    public function shortUnknownReassigned(bool $ok, $x): void {
        $y = $x ?: new Repo();
        $x = new Repo();
        $y->save();
    }

    public function parenthesizedNested(bool $ok, bool $k): void {
        $y = $ok ? ($k ? new Repo() : new Repo()) : new Repo();
        $y->save();
    }
}
