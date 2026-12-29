<?php
namespace App\Models;

class Plain {
    protected $table = "users";

    public function table(): string {
        return "users";
    }
}
