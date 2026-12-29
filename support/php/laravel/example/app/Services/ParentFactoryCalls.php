<?php
namespace App\Services\Factory;

class Repo {
    public function save(): void {}
}

class FactoryBase {
    public static function make(): Repo { return new Repo(); }
    public static function unknown(): void {}
}

class FactoryMid extends FactoryBase {}

class FactoryChild extends FactoryBase {
    public function run(): void {
        parent::make()->save();
        parent::unknown()->save();
    }
}

class FactoryLeaf extends FactoryMid {
    public function run(): void {
        parent::make()->save();
    }
}

class OutsideChild extends \Vendor\FactoryBase {
    public function run(): void {
        parent::make()->save();
    }
}

class LateBase {
    public static function make(): static { return new static(); }
    public function save(): void {}
}

trait LateTrait {
    public function run(): void {
        parent::make()->save();
    }
}

class LateChild extends LateBase {
    use LateTrait;
    public function save(): void {}
}

class LateSibling extends LateBase {
    public function save(): void {}
    public function run(): void {
        parent::make()->save();
    }
}
