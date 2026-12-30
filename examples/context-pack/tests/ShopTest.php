<?php
class ShopTest {
    public function testRun(Shop $shop): void {
        $shop->run($shop);
    }

    public function testSecond(Shop $shop): void {
        $shop->run($shop);
    }
}
