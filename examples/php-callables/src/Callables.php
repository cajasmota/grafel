<?php
function by_literal(): void {
    call_user_func('shop_total');
}

function by_literal_array(): void {
    call_user_func_array('shop_total', array());
}

function by_class_array(): void {
    call_user_func(array(Shop::class, 'total'));
}

function by_short_array(): void {
    call_user_func([Shop::class, 'price']);
}

function by_class_call_array(): void {
    call_user_func_array([Shop::class, 'label'], []);
}

function by_variable(): void {
    $fn = 'shop_total';
    $fn();
}

function run_unknown($name, $shop, $method, $fn): void {
    call_user_func($name);
    call_user_func([$shop, 'total']);
    call_user_func([$shop, $method]);
    call_user_func([Shop::class, $method]);
    $cb = $name;
    $cb();
    $fn();
}

function run_fixture(): void {
    call_user_func('test_only_helper');
    call_user_func('example_helper');
}
