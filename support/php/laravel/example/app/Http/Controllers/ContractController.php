<?php
namespace App\Http\Controllers;

use App\Http\Requests\UserRequest;
use App\Http\Requests\TwoRequest;
use App\Http\Requests\PlainRules;
use App\Http\Resources\UserResource;
use App\Http\Resources\VetResource;
use Illuminate\Support\Facades\Validator;
use Illuminate\Routing\Middleware\ThrottleRequests;

class ContractController {
    public function __construct() {
        $this->middleware('auth')->only(['show']);
        $this->middleware('throttle:60,1')->except('show');
    }

    public function show(UserRequest $request, TwoRequest $two): UserResource {
        return new UserResource($request);
    }

    #[Middleware('verified')]
    public function update(UserRequest $request) {
        $request->validate(['title' => 'required|string'], ['title.required' => 'Title needed']);
        return UserResource::collection([]);
    }

    public function store() {
        $this->validate($request, ['age' => ['required', 'integer']], ['age.required' => 'Age needed']);
        Validator::make($request->all(), ['code' => $rules], ['code.required' => 'Code needed'])->validate();
        Options::validate($x);
        parent::validate($a, $b);
        return new UserResource();
    }

    public function index(TwoRequest $two): UserResource {
        return UserResource::collection([]);
    }

    public function destroy() {
        return new VetResource();
    }

    public function plain(PlainRules $plain): UserResource {
        return new UserResource($plain);
    }
}
