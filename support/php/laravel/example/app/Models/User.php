<?php
namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class User extends Model {
    protected $table = "app_users";

    public function posts() {
        return $this->hasMany(BlogPost::class)->orderBy('id');
    }

    public function literalOwner() {
        return $this->belongsTo('App\Models\Giraffe');
    }

    public function dynamicOwner() {
        $class = BaseModel::class;
        return $this->belongsTo($class);
    }
}
