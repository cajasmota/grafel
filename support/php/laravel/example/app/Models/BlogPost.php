<?php
namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class BlogPost extends Model {
    use HasOwner;

    public function author() {
        return $this->belongsTo(User::class);
    }

    public function base() {
        return $this->hasOne(BaseModel::class);
    }

    public function morphedGiraffe() {
        return $this->morphOne(Giraffe::class, 'owner');
    }
}
