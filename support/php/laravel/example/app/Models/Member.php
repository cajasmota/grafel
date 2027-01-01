<?php
namespace App\Models;

use Illuminate\Foundation\Auth\User as Authenticatable;

class Member extends Authenticatable {
    use HasNestedOwners;

    public function favoriteGiraffe() {
        return $this->belongsTo(Giraffe::class);
    }

    public function variableOwner() {
        $relation = $this->belongsTo(User::class);
        return $relation;
    }

    public function ignored() {
        $this->belongsTo(Giraffe::class);
        return 1;
    }

    public function anonymousOwner() {
        return new class {
            public function owner() {
                return $this->belongsTo(Giraffe::class);
            }
        };
    }

    public function literalSelf() {
        return $this->belongsTo('self');
    }

    public function literalStatic() {
        return $this->belongsTo('static');
    }
}
