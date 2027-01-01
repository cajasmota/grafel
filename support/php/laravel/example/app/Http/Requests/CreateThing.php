<?php
namespace App\Http\Requests;

use Illuminate\Validation\Rule as R;

class CreateThing extends BaseReq {
    public function rules(): array {
        return [
            'title' => 'required|string',
            'alias' => [R::string()->max(20)],
        ];
    }
}
