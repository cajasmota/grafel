<?php

namespace App\Controllers;

class Repo {
    public function save(): void {}
}

class OtherRepo {
    public function save(): void {}
}

trait RepoHolder {
    private Repo $repo;
}

trait PlainHolder {
    private $plain;
}

trait NestedHolder {
    use RepoHolder;
}

trait OtherHolder {
    private OtherRepo $repo;
}

trait ExternalHolder {
    private \DateTimeInterface $external;
}

class TraitPropHolder {
    use RepoHolder;

    public function run(): void {
        $this->repo->save();
    }
}

class OwnPropHolder {
    use RepoHolder;

    private OtherRepo $repo;

    public function run(): void {
        $this->repo->save();
    }
}

class PlainPropHolder {
    use PlainHolder;

    public function run(): void {
        $this->plain->save();
    }
}

class NestedPropHolder {
    use NestedHolder;

    public function run(): void {
        $this->repo->save();
    }
}

class AmbiguousHolder {
    use RepoHolder;
    use OtherHolder;

    public function run(): void {
        $this->repo->save();
    }
}

class ExternalPropHolder {
    use ExternalHolder;

    public function run(): void {
        $this->external->save();
    }
}
