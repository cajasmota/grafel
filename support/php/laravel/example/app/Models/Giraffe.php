<?php
namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class Giraffe extends Model {
    use HasOwner;

    public function indirects() {
        return $this->belongsToMany(Indirect::class)->withPivot('role')->orderBy('name');
    }

    public function morphManyIndirects() {
        return $this->morphMany(Indirect::class, 'owner');
    }

    public function member() {
        return $this->belongsTo(Member::class);
    }
}
