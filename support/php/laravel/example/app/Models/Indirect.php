<?php
namespace App\Models;

class Indirect extends BaseModel {
    public function hasOneIndirect() {
        return $this->hasOneThrough(Giraffe::class, BlogPost::class);
    }

    public function hasManyIndirect() {
        return $this->hasManyThrough(User::class, BaseModel::class);
    }

    public function morphToManyPosts() {
        return $this->morphToMany(BlogPost::class, 'owner', 'owners');
    }

    public function morphedByManyUsers() {
        return $this->morphedByMany(User::class, 'owner', 'owners');
    }

    public function parent() {
        return $this->belongsTo(self::class);
    }

    public function staticParent() {
        return $this->belongsTo(static::class);
    }

    public function morphOwner() {
        return $this->morphTo();
    }
}
