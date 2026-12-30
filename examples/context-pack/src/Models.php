<?php
interface Named {}
class Base implements Named {
    public function __construct() {}
    public function name(): void {}
}
class Derived extends Base {
    public function __construct() {}
}
