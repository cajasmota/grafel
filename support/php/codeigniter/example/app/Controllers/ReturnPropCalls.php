<?php

namespace App\Returns;

class Repo {
    public function save(): void {}
}

class AltRepo {
    public function save(): void {}
}

class Holder {
    private Repo $repo;
    private ?Repo $nullable;
    private Repo|AltRepo $union;
    private Repo&AltRepo $intersection;
    private \stdClass $external;
    private $untyped;

    public function repo(): Repo {}
    public function nullableRepo(): ?Repo {}
    public function unionRepo(): Repo|AltRepo {}
    public function externalRepo(): \stdClass {}
    public function missingReturn() {}
}

class ChildHolder extends Holder {
}

class BaseHolder {
    private Repo $repo;
}

class UntypedChild extends BaseHolder {
    private $repo;
}

class UnionChild extends BaseHolder {
    private Repo|AltRepo $repo;
}

class StaticBase {
    private Repo $repo;

    public function selfHolder(): self {}
    public function staticHolder(): static {}
}

class StaticChild extends StaticBase {
    private AltRepo $repo;
}

trait SelfHolderTrait {
    public function traitHolder(): self {}
}

class TraitHolder {
    use SelfHolderTrait;

    private Repo $repo;
}

class Provider {
    public function holder(): Holder {}
    public function nullableHolder(): ?Holder {}
    public function childHolder(): ChildHolder {}
    public function unknown() {}
    public function holderUnion(): Holder|AltRepo {}
}

class BaseProvider {
    public function inheritedHolder(): Holder {}
}

class ChildProvider extends BaseProvider {
}

class ReturnPropCalls {
    public function provider(): Provider {}
    public function childProvider(): ChildProvider {}
    public function directHolder(): Holder {}
    public function baseHolder(): BaseHolder {}
    public function untypedChild(): UntypedChild {}
    public function unionChild(): UnionChild {}
    public function staticBase(): StaticBase {}
    public function staticChild(): StaticChild {}
    public function traitHolderProvider(): TraitHolder {}

    public function run(): void {
        $this->provider()->holder()->repo->save();
        $this->provider()->unknown()->repo->save();
    }

    public function fromHolder(): void {
        $this->directHolder()->repo->save();
    }

    public function selfReturns(): void {
        $this->staticBase()->selfHolder()->repo->save();
        $this->staticChild()->selfHolder()->repo->save();
    }

    public function staticReturns(): void {
        $this->staticBase()->staticHolder()->repo->save();
        $this->staticChild()->staticHolder()->repo->save();
    }

    public function traitSelf(): void {
        $this->traitHolderProvider()->traitHolder()->repo->save();
    }

    public function baseShadow(): void {
        $this->baseHolder()->repo->save();
    }

    public function untypedShadow(): void {
        $this->untypedChild()->repo->save();
    }

    public function unionShadow(): void {
        $this->unionChild()->repo->save();
    }

    public function nullableProperty(): void {
        $this->provider()->holder()->nullable->save();
    }

    public function otherProperties(): void {
        $this->provider()->holder()->union->save();
        $this->provider()->holder()->intersection->save();
        $this->provider()->holder()->external->save();
        $this->provider()->holder()->untyped->save();
        $this->provider()->holder()->missing->save();
    }

    public function repoReturn(): void {
        $this->provider()->holder()->repo()->save();
    }

    public function nullableReturn(): void {
        $this->provider()->holder()->nullableRepo()->save();
    }

    public function otherReturns(): void {
        $this->provider()->holder()->unionRepo()->save();
        $this->provider()->holder()->externalRepo()->save();
        $this->provider()->holder()->missingReturn()->save();
    }

    public function nullableHolder(): void {
        $this->provider()->nullableHolder()->repo->save();
    }

    public function unionHolder(): void {
        $this->provider()->holderUnion()->repo->save();
    }

    public function inheritedProperty(): void {
        $this->provider()->childHolder()->repo->save();
    }

    public function inheritedReturn(): void {
        $this->childProvider()->inheritedHolder()->repo->save();
    }
}
