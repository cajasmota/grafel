<?php
namespace App\Http\Controllers;

use App\Http\Requests\UserRequest;
use App\Http\Resources\UserResource;

class PlainInvoke {
    public function __invoke(UserRequest $request) {
        return new UserResource($request);
    }
}
