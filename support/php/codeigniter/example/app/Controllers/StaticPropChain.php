<?php

namespace App\StaticPropChain;

class Repo {
    public function save(): void {} public function persist(): void {}
}

class Holder {
    private Repo $repo;

    public static function makeHolder(): Holder {}
}

class Factory {
    public static function make(): Holder {}
    public static function empty(): void {}
}

trait SingleFactory {
    public static function makeSelf(): self {}
    public static function makeStatic(): static {}
}

class SingleTraitHolder {
    use SingleFactory;
    private Repo $own;

    public function run(): void {
        SingleTraitHolder::makeSelf()->own->save();
        SingleTraitHolder::makeStatic()->own->persist();
    }
}

trait SharedFactory {
    public static function makeSelf(): self {}
}

class SharedTraitA {
    use SharedFactory;
    private Repo $own;
}

class SharedTraitB {
    use SharedFactory;
}

class SharedTraitCaller {
    public function run(): void {
        SharedTraitA::makeSelf()->own->save();
    }
}

class StaticPropChain {
    public function run(): void {
        Factory::make()->repo->save();
        Holder::makeHolder()->repo->persist();
        Factory::empty()->repo->save();
    }
}
