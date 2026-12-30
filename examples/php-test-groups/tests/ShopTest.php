<?php
namespace App\Tests;

use App\Shop;
use PHPUnit\Framework\TestCase;

/** @group web-libraries */
class ShopTest extends TestCase {
    /** @group web-libraries */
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
        $groupLookalike = "@group string-noise";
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

    // @test @group line-noise
    public function afterLineComment(): void {
    }

    /* @test @group plain-noise */
    public function afterPlainComment(): void {
    }
}
