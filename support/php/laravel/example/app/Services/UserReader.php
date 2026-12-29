<?php
namespace App\Services;

use App\Models\Plain;
use App\Models\User;

class UserReader {
    public function findStatic(): void {
        User::find(1);
    }

    public function listAll(): void {
        User::all();
    }

    public function firstStatic(): void {
        User::first();
    }

    public function activeQuery(): void {
        User::where("active", 1)->get();
    }

    public function activeCount(): void {
        User::where("active", 1)->count();
    }

    public function fromInstance(User $user): void {
        $user->find(1);
    }

    public function fromNew(): void {
        $user = new User();
        $user->find(1);
    }

    public function lookalike(): void {
        Plain::find(1);
    }

    public function unknown($var): void {
        $var->get();
    }
}
