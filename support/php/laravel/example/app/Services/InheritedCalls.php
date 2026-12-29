<?php
namespace App\Services;

class BaseService {
    public function save(): void {}
}

class ChildService extends BaseService {
    public function run(ChildService $child): void {
        $this->save();
        $child->save();
    }
}

trait SaveTrait {
    public function save(): void {}
}

class TraitChild extends BaseService {
    use SaveTrait;

    public function run(): void {
        $this->save();
    }
}

class TraitOwn extends BaseService {
    use SaveTrait;

    public function save(): void {}

    public function run(): void {
        $this->save();
    }
}

trait NestedTrait {
    use SaveTrait;
}

class TraitViaTrait extends BaseService {
    use NestedTrait;

    public function run(): void {
        $this->save();
    }
}

trait FirstTrait {
    public function save(): void {}
}

trait SecondTrait {
    public function save(): void {}
}

class AmbiguousTraits extends BaseService {
    use FirstTrait;
    use SecondTrait;

    public function run(): void {
        $this->save();
    }
}

class MissingTraitChild extends BaseService {
    use \Outside\MissingTrait;

    public function run(): void {
        $this->save();
    }
}

class OverridingService extends BaseService {
    public function save(): void {}

    public function run(ChildService $child): void {
        $this->save(); $child->save();
    }
}

class MidService extends BaseService {
}

class LeafService extends MidService {
    public function run(): void {
        $this->save();
    }
}

class OverrideBase extends BaseService {
    public function save(): void {}
}

class OverrideLeaf extends OverrideBase {
    public function run(): void {
        $this->save();
    }
}

class OutsideService extends UnknownBase {
    public function run(): void {
        $this->save();
    }
}
