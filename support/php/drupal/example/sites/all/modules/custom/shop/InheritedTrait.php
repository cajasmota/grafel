<?php
namespace Drupal\shop;

trait BaseTrait {
    public function helper() {}
}

class BaseWithTrait {
    use BaseTrait;
}

class ChildTraitUser extends BaseWithTrait {
    public function run() {
        $this->helper();
        $this->missing();
    }
}

class OwnChildTraitUser extends BaseWithTrait {
    public function helper() {}
    public function run() {
        $this->helper();
    }
}

class BaseOwnAndTrait {
    use BaseTrait;
    public function helper() {}
}

class OwnWinsChild extends BaseOwnAndTrait {
    public function run() {
        $this->helper();
    }
}

trait OtherTraitA { public function helper() {} }
trait OtherTraitB { public function helper() {} }

class BaseAmbiguousTraits {
    use OtherTraitA;
    use OtherTraitB;
}

class AmbiguousChildTraitUser extends BaseAmbiguousTraits {
    public function run() {
        $this->helper();
    }
}

class BaseOutsideTrait {
    use \Vendor\UnknownTrait;
}

class OutsideChildTraitUser extends BaseOutsideTrait {
    public function run() {
        $this->helper();
    }
}
