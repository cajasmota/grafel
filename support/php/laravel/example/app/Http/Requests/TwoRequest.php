<?php
namespace App\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;

class TwoRequest extends FormRequest {
    public function authorize(): bool {
        return true;
    }

    public function rules(): array {
        return ['team' => ['required', 'string']];
    }
}
