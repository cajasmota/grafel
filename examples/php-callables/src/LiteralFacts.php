<?php
function reassigned_literal($other): void {
    $cb = 'shop_total';
    $cb = $other;
    $cb();
}

function compound_assigned(): void {
    $cb = 'shop_total';
    $cb .= '_suffix';
    $cb();
}

function latest_literal(): void {
    $cb = 'shop_total';
    $cb = 'by_literal';
    $cb();
}

function other_assignment_between(): void {
    $cb = 'shop_total';
    $other = 1;
    $cb();
}
