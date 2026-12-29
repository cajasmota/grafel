<?php
namespace App\Services;

class RepoService {
    public function save(): void {}
}

class ProviderBase {
    public function provider(): RepoService {}

    public function maybe(): ?RepoService {}

    public function union(): RepoService|ProviderBase {}

    public function intersection(): RepoService&ProviderBase {}

    public function emptyReturn() {}

    public function external(): \DateTimeInterface {}

    public function unknown(): void {}
}

class ProviderChild extends ProviderBase {}

class MethodReturnCalls extends ProviderBase {
    public function run(): void {
        $this->provider()->save();
        $this->unknown()->save();
    }

    public function inherited(ProviderChild $provider): void {
        $provider->provider()->save();
    }

    public function nullable(): void {
        $this->maybe()->save();
    }

    public function lookalikes($untyped): void {
        $this->union()->save();
        $this->intersection()->save();
        $this->emptyReturn()->save();
        $this->external()->save();
        $untyped->provider()->save();
    }
}

class ExtraBase {
    public function save(): void {}
    public function staticMake(): static { return $this; }
}

class ExtraChild extends ExtraBase {
    public function save(): void {}
    public function lateBinding(): void {
        $this->staticMake()->save();
    }
}
