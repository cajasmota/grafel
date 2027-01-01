<?php
namespace App\Http\Requests;

class PlainRules {
    public function rules(): array {
        return ['plain' => 'required|string'];
    }
}
