<?php
namespace App;

function here(): void {}

function namespaced_string(): void {
    call_user_func('here');
    $fn = 'here';
    $fn();
}
