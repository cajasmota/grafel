<?php
namespace App\Services;

class StaticBase {
    public static function save(): void {}
}

class StaticChild extends StaticBase {
    public function run(): void {
        StaticChild::save();
        self::save();
    }
}

class StaticOverride extends StaticBase {
    public static function save(): void {}

    public function run(): void {
        StaticOverride::save();
    }
}

class StaticLeaf extends StaticBase {
    public function run(): void {
        StaticLeaf::missing();
    }
}

class StaticSelfCall extends StaticBase {
    public function runSelf(): void { self::save(); }
}

trait StaticTrait {
    public static function save(): void {}
}

class StaticTraitChild {
    use StaticTrait;
    public function run(): void { StaticTraitChild::save(); }
}
