<?php
namespace Imported;

use function Lib\helper;

function imported_string(): void {
    call_user_func('helper');
    $fn = 'helper';
    $fn();
}

function imported_direct(): void {
    helper();
}
