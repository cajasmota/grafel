<?php
function heredoc_lookalike(): void {
    $fn = 'shop_total';
    echo <<<HTML
$fn()
HTML;
}

function nowdoc_lookalike(): void {
    $fn = 'shop_total';
    echo <<<'NOW'
$fn()
NOW;
}
