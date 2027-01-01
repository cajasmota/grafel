<?php
namespace App\Http\Controllers;

class InvokableBase {
    public function __invoke(): void {}
}
