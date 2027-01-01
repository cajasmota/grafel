<?php
namespace App\Http\Resources;

class UserResource {
    public function __construct($model = null) {}
    public static function collection($items) {
        return $items;
    }
}
