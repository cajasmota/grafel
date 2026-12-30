<?php
namespace App\Tests;

use PHPUnit\Framework\TestCase;

class PriceCheck extends App\LatestPrice {
    public function testShouldNotCount(): void {
    }
}

class Base extends TestCase {
}

class InheritedTest extends Base {
    public function testInherited(): void {
    }
}
