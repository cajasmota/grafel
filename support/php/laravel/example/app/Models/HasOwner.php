<?php
namespace App\Models;


trait HasOwner {

    public function traitOwner() {
        return $this->belongsTo(User::class);
    }
}
