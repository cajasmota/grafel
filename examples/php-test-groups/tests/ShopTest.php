<?php
namespace App\Tests;

use App\Shop;
use PHPUnit\Framework\TestCase;

class ShopTest extends TestCase {
    public function testRun(): void {
        $this->assertOk();
    }

    private function assertOk(): void {
        $shop = new Shop();
        $shop->check();
    }

    public function helper(): void {
        // public function testCommented(): void {}
        $lookalike = "public function testInString(): void {}";
        $this->helperOnly();
    }

    private function helperOnly(): void {
        $shop = new Shop();
        $shop->check();
        $shop->helperOnly();
    }

    protected function testProtected(): void {
    }

    private function testPrivate(): void {
    }

    /** @test */
    public function itChecksShop(): void {
        $this->assertOk();
    }

    /** @test */
    private function hiddenTest(): void {
    }

    // @test
    public function afterLineComment(): void {
    }

    /* @test */
    public function afterPlainComment(): void {
    }
}
