<?php
namespace App\Services;

class Repo {
    public function save(): void {}
}

class OtherRepo {
    public function save(): void {}
}

class BaseHolder {
    protected Repo $repo;
    protected $plain;
}

class ChildHolder extends MidHolder {
    public function run(): void {
        $this->repo->save();
        $this->plain->save();
    }
}

class OverridingHolder extends BaseHolder {
    protected OtherRepo $repo;

    public function run(): void {
        $this->repo->save();
    }
}

class MidHolder extends BaseHolder {}

class GrandBase {
    protected Repo $repo;
}

class DeepChild extends MidHolder {
    public function run(): void {
        $this->repo->save();
    }
}

class ConstShadow extends BaseHolder {
    const string repo = 'x';

    public function run(): void {
        $this->repo->save();
    }
}

class OutsideHolder extends \Vendor\OutsideBase {
    public function run(): void {
        $this->repo->save();
    }
}
