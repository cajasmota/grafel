<?php
namespace App\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;

class BaseReq extends FormRequest {
    public function authorize(): bool {
        return $this->user() !== null;
    }
}
