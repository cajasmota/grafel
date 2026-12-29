<?php
namespace Drupal\shop;

class ParentCtor {
    public function __construct() {}
}

class ChildWithParentCtor extends ParentCtor {
}

class OverridingCtor extends ParentCtor {
    public function __construct() {}
}

class OutsideCtor extends UnknownBase {
}

function create_inherited_ctors() {
    new ChildWithParentCtor();
    new OverridingCtor();
    new OutsideCtor();
}
