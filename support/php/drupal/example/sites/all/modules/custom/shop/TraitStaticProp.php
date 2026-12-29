<?php
namespace Drupal\shop\TraitStatic;

class Repo {
    public function save(): void {}
}

class OtherRepo {
    public function save(): void {}
}

trait StaticRepoHolder {
    private static Repo $repo;
}

class TraitStaticPropHolder {
    use StaticRepoHolder;
    public function run(): void {
        self::$repo->save();
    }
}

class OwnStaticPropHolder {
    use StaticRepoHolder;
    private static OtherRepo $repo;
    public function run(): void {
        self::$repo->save();
    }
}

trait PlainStaticHolder {
    private static $plain;
}

class PlainStaticPropHolder {
    use PlainStaticHolder;
    public function run(): void {
        self::$plain->save();
    }
}

trait ConflictingRepoA {
    private static Repo $repo;
}

trait ConflictingRepoB {
    private static OtherRepo $repo;
}

class ConflictingStaticPropHolder {
    use ConflictingRepoA;
    use ConflictingRepoB;
    public function run(): void {
        self::$repo->save();
    }
}

trait NestedStaticBase {
    private static Repo $repo;
}

trait NestedStaticUser {
    use NestedStaticBase;
}

class NestedStaticPropHolder {
    use NestedStaticUser;
    public function run(): void {
        self::$repo->save();
    }
}

trait OutsideStaticHolder {
    use \Vendor\UnknownTrait;
}

class OutsideStaticPropHolder {
    use OutsideStaticHolder;
    public function run(): void {
        self::$repo->save();
    }
}

class MissingStaticPropHolder {
    use StaticRepoHolder;
    public function run(): void {
        self::$missing->save();
    }
}

class OwnUntypedStaticPropHolder {
    use StaticRepoHolder;
    private static $repo;
    public function run(): void {
        self::$repo->save();
    }
}

trait MixedStaticHolder {
    private static $repo;
}

class MixedConflictStaticPropHolder {
    use StaticRepoHolder;
    use MixedStaticHolder;
    public function run(): void {
        self::$repo->save();
    }
}
