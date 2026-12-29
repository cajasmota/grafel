<?php
namespace Drupal\shop;

class Repo {
    public function save(): void {}
}

class StaticPropHolder {
    private static Repo $repo;
    private static $plain;

    public function run(): void {
        self::$repo->save();
    }

    public function plain(): void {
        self::$plain->save();
    }
}

class StaticPropChild extends StaticPropHolder {
    public function run(): void {
        self::$repo->save();
    }
}

class ExtraBase {
    public function shared(): void {}
}

class TypedStaticHolder extends ExtraBase {
    private static Repo $repo;
    private static $plain;
    private static self $selfp;
    private static static $staticp;
    private Repo $instance;

    public function selfType(): void { self::$selfp->shared(); }
    public function staticType(): void { static::$staticp->shared(); }
    public function instanceLookalike(): void { self::$instance->save(); }
    public function unionLookalike(): void { self::$union->save(); }
    private static Repo|OtherRepo $union;
}
