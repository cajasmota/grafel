<?php
namespace App\Services;

class Greeter {
    public function __construct() {}

    public function hello(): void {}

    public static function make(): Greeter {
        return new self();
    }
}

class Other {
    public function hello(): void {}
}

function greeting(): void {}
