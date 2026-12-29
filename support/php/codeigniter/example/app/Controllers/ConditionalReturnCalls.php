<?php

namespace App\Controllers\Conditional;

class Repo {
    public function save(): void {}
}

class AltRepo {
    public function save(): void {}
    public static function make(): AltRepo {}
    public static function build(): AltRepo {}
}

trait ProviderTrait {
    public function fromTrait(): Repo {}
}

class BaseProvider {
    public function baseOne(): Repo {}
}

class Provider extends BaseProvider {
    use ProviderTrait;

    public function one(): Repo {}
    public function two(): Repo {}
    public function alt(): AltRepo {}
    public function none(): void {}
    public function next(): Provider {}
    public function done(): Repo {}
    public static function fixed(): Repo {}
}

class ConditionalReturnCalls extends Provider {
    public function agree(bool $flag): void {
        $repo = $flag ? $this->one() : $this->two();
        $repo->save();
    }

    public function inheritedTrait(bool $flag): void {
        $repo = $flag ? $this->baseOne() : $this->fromTrait();
        $repo->save();
    }

    public function differ(bool $flag): void {
        $repo = $flag ? $this->one() : $this->alt();
        $repo->save();
    }

    public function voidBranch(bool $flag): void {
        $repo = $flag ? $this->one() : $this->none();
        $repo->save();
    }

    public function staticAgree(bool $flag): void {
        $repo = $flag ? Provider::fixed() : $this->one();
        $repo->save();
    }

    public function staticBoth(bool $flag): void {
        $repo = $flag ? AltRepo::make() : AltRepo::build();
        $repo->save();
    }

    public function staticDiffer(bool $flag): void {
        $repo = $flag ? Provider::fixed() : AltRepo::make();
        $repo->save();
    }

    public function deepChain(): void {
        $this->next()->next()->next()->next()->next()->next()->next()->next()->next()->done()->save();
    }
}
