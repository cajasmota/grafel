<?php
namespace App\Http\Controllers;

use App\Http\Requests\CreateThing;
use App\Http\Resources\UserResource;

class ThingEntry {
    public function store(CreateThing $request): UserResource {
        return new UserResource($request);
    }
}
