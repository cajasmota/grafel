<?php
class Shop {
    public static function total(): int {
        return 10;
    }

    public static function price(): int {
        return 20;
    }

    public static function label(): string {
        return 'shop';
    }
}

function shop_total(): int {
    return 0;
}
