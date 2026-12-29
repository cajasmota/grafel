<?php
namespace App\Services;

use App\Services\Factory as Maker;
use App\Services\ChainService as Repo;

class ChainService {
    public function save(): void {}
    public function saveAlias(): void {}
    public function saveImport(): void {}
    public function saveVoid(): void {}
    public function saveUnion(): void {}
    public function saveIntersection(): void {}
    public function saveExternal(): void {}
    public function saveUnknown(): void {}
}

class AltChainService {
    public function save(): void {}
    public function saveVoid(): void {}
    public function saveUnion(): void {}
    public function saveIntersection(): void {}
    public function saveExternal(): void {}
    public function saveUnknown(): void {}
}

class Factory {
    public static function make(): ChainService {}
    public static function build(): Repo {}
    public static function failed(): void {}
    public static function fluent(): static {}
    public static function either(): ChainService|AltChainService {}
    public static function both(): ChainService&AltChainService {}
    public static function outside(): \Vendor\Repo {}
    public static function unknown() {}
    public function save(): void {}
}

class Builder {
    public static function start(): static {}
    public function save(): void {}
}

class ChainBase {
    public static function make(): static {}
    public function saveBase(): void {}
}

class ChainChild extends ChainBase {
    public function saveChild(): void {}
    public function run(): void {
        ChainChild::make()->saveChild();
    }
}

class SelfMaker {
    public static function make(): self {}
    public function saveSelf(): void {}
}

trait ChainFactory {
    public static function makeSelf(): self {}
    public static function makeStatic(): static {}
}

class TraitFactoryUser {
    use ChainFactory;
    public function saveTraitSelf(): void {}
    public function saveTraitStatic(): void {}
    public function runSelf(): void {
        TraitFactoryUser::makeSelf()->saveTraitSelf();
    }
    public function runStatic(): void {
        TraitFactoryUser::makeStatic()->saveTraitStatic();
    }
}

class StaticChainCalls {
    public function run(): void {
        Factory::make()->save();
        Maker::make()->saveAlias();
        Factory::build()->saveImport();
        Factory::fluent()->fluent()->save();
        Builder::start()->save();
        Factory::failed()->saveVoid();
        Factory::either()->saveUnion();
        Factory::both()->saveIntersection();
        Factory::outside()->saveExternal();
        Factory::unknown()->saveUnknown();
        SelfMaker::make()->saveSelf();
    }
}
