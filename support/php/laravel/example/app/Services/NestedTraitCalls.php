<?php
namespace App\Services;

trait InnerTrait {
    public function helper(): void {}
}

trait OuterTrait {
    use InnerTrait;
}

class NestedTraitCalls {
    use OuterTrait;

    public function run(): void {
        $this->helper();
    }
}

class OwnNested {
    use OuterTrait;

    public function helper(): void {}

    public function run(): void {
        $this->helper();
    }
}

trait OtherInnerTrait {
    public function helper(): void {}
}

trait OtherOuterTrait {
    use OtherInnerTrait;
}

class AmbiguousNested {
    use OuterTrait;
    use OtherOuterTrait;

    public function run(): void {
        $this->helper();
    }
}

trait CycleA {
    use CycleB;
}

trait CycleB {
    use CycleA;
}

class CycleNested {
    use CycleA;

    public function run(): void {
        $this->cycleHelper();
    }
}

class UsesMissingTrait {
    use OuterTrait;
    use \Vendor\UnknownTrait;

    public function run(): void {
        $this->helper();
    }
}

class PoisonedClass {
    use MixedMissing;
    use \Vendor\UnknownTrait;

    public function run(): void {
        $this->helper();
    }
}

trait MixedMissing {
    use OtherOuterTrait;
}

trait OtherDiamondOuter {
    use InnerTrait;
}

class DiamondClass {
    use OuterTrait;
    use OtherDiamondOuter;
    public function run(): void {
        $this->helper();
    }
}
