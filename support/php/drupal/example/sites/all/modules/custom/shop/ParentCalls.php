<?php
namespace Drupal\shop;

class ParentBase {
    public function __construct() {}
    public function save() {}
    public function work() {}
}

class ParentChild extends ParentBase {
    public function __construct() {
        parent::__construct();
        parent::save();
        parent::missing();
        $this->save();
    }

    public function save() {
        self::save();
    }

    public function staticSave() {
        static::save();
    }
}

class ParentExternal extends \Vendor\OutsideBase {
    public function run() {
        parent::save();
    }
}

class GrandBase {
    public function __construct() {}
    public function work() {}
}

class MidBase extends GrandBase {
    public function own() {}
}

class LeafChild extends MidBase {
    public function go() {
        parent::work();
        parent::__construct();
        parent::missing();
    }
}

class CaseChild extends ParentBase {
    public function save() {}

    public function go() {
        PARENT::save();
    }

    public function goMixed() {
        Parent::save();
    }

    public function own() {
        SELF::save();
    }

    public function ownStatic() {
        Static::save();
    }
}

trait CallsParent {
    public function viaTrait() {
        parent::save();
    }
}

class TraitUser extends ParentBase {
    use CallsParent;
}

trait SharedParent {
    public function viaShared() {
        parent::save();
    }
}

class SharedUserA extends ParentBase {
    use SharedParent;
}

class SharedUserB extends ParentBase {
    use SharedParent;
}

class OuterBase2 {
    public function __construct() {}
    public function save() {}
}

class Outer2 extends OuterBase2 {
    public function make() {
        return new class extends ParentBase {
            public function go() {
                parent::save();
            }
        };
    }
}
