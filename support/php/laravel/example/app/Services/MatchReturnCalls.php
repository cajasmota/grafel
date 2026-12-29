<?php
namespace App\Services;

class MatchRepo {
    public MatchRepo $p;
    public function save(): void {}
}

class MatchAltRepo {
    public function save(): void {}
}

class Provider {
    public function one(): MatchRepo {}
    public function two(): MatchRepo {}
    public function alt(): MatchAltRepo {}
    public function none(): void {}
}

trait RepoArms {
    public function one(): MatchRepo {}
    public function two(): MatchRepo {}
}

class TraitProvider {
    use RepoArms;
}

class BaseProvider {
    public function one(): MatchRepo {}
}

class ChildProvider extends BaseProvider {
    public function two(): MatchRepo {}
}

class MatchReturnCalls {
    public function agree(Provider $provider, $key): void {
        $repo = match ($key) {
            1 => $provider->one(),
            2 => $provider->two(),
        };
        $repo->save();
    }

    public function differ(Provider $provider, $key): void {
        $repo = match ($key) {
            1 => $provider->one(),
            2 => $provider->alt(),
        };
        $repo->save();
    }

    public function voidArm(Provider $provider, $key): void {
        $repo = match ($key) {
            1 => $provider->one(),
            2 => $provider->none(),
        };
        $repo->save();
    }

    public function inherited(ChildProvider $provider, $key): void {
        $repo = match ($key) {
            1 => $provider->one(),
            2 => $provider->two(),
        };
        $repo->save();
    }

    public function traitArm(TraitProvider $provider, $key): void {
        $repo = match ($key) {
            1 => $provider->one(),
            default => $provider->two(),
        };
        $repo->save();
    }

    public function directNew($key): void {
        $repo = match ($key) {
            1 => new MatchRepo(),
            default => new MatchRepo(),
        };
        $repo->save();
    }

    public function methodResult(Provider $provider): void {
        $provider->one()->save();
    }

    public function longChain(MatchRepo $q): void {
        $q->p->p->p->p->p->p->p->p->p->p->p->p->p->p->p->p->p->p->save();
    }
}
