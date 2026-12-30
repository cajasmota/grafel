<?php
class Entry {
    public function start(Shop $shop): void {
        $shop->used();
    }
}
