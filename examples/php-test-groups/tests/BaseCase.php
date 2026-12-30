<?php
namespace App\Tests;

use App\Shop;
use PHPUnit\Framework\TestCase;

abstract class BaseCase extends TestCase {
    protected function sharedHelper(): void {
        $shop = new Shop();
        $shop->check();
    }
}
