<?php

namespace App\Controllers;

trait StaticTrait {
    public static function helper(): void {}
}

trait OtherStaticTrait {
    public static function helper(): void {}
}

class StaticTraitHolder {
    use StaticTrait;

    public static function one(): void {
        self::helper();
    }

    public static function two(): void {
        static::helper();
    }
}

class OwnStaticTrait {
    use StaticTrait;

    public static function helper(): void {}

    public static function run(): void {
        self::helper();
    }
}

class ConflictStaticTrait {
    use StaticTrait, OtherStaticTrait;

    public static function run(): void {
        self::helper();
    }
}
