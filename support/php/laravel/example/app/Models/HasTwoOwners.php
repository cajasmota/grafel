<?php
namespace App\Models;

trait HasTwoOwners {
    public function author() {
        return $this->belongsTo(User::class);
    }

    public function editor() {
        return $this->belongsTo(User::class);
    }
}
