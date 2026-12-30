<?php
class Shop {
    public function run(Shop $self): void {
        $total = 0;
        $total += 1;
        $total += 2;
        $total += 3;
        $total += 4;
        $total += 5;
        $total += 6;
        $total += 7;
        $total += 8;
        $total += 9;
        $total += 10;
        $total += 11;
        $total += 12;
        $total += 13;
        $total += 14;
        $total += 15;
        $total += 16;
        $total += 17;
        $total += 18;
        $total += 19;
        shop_step();
        $this->save();
        strlen("x");
        return;
    }

    public function save(): void {
        $this->run($this);
    }

    public function many(): void {
        return;
    }
}
