<?php
namespace App\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;
use Illuminate\Validation\Rule;

class UserRequest extends FormRequest {
    public function authorize(): bool {
        return $this->user()->id === $this->route('user')->id;
    }

    public function rules(): array {
        $mailRule = 'email';
        return [
            'email' => 'required|email|max:255',
            'name' => ['required', 'string', 'max:100'],
            'password' => ['required', 'confirmed', new Unique('users')],
            'role' => $mailRule,
            'code' => [Rule::string()->max(500)],
            'amount' => [Rule::numeric()->integer()],
            'own' => [MyRules::check()],
        ];
    }
}
