<?php
namespace App\Services;

use App\Models\Plain;
use App\Models\User;

class UserWriter {
    public function createStatic(): void {
        User::create(["name" => "a"]);
    }

    public function saveFetched(): void {
        $user = User::find(1);
        $user->save();
    }

    public function saveTyped(User $user): void {
        $user->save();
    }

    public function updateTyped(User $user): void {
        $user->update(["name" => "b"]);
    }

    public function deleteTyped(User $user): void {
        $user->delete();
    }

    public function destroyStatic(): void {
        User::destroy(1);
    }

    public function updateNew(): void {
        $user = new User();
        $user->update(["name" => "c"]);
    }

    public function constructOnly(): void {
        $user = new User();
    }

    public function lookalike(): void {
        Plain::create([]);
        $plain = new Plain();
        $plain->save();
        $plain->update([]);
        $plain->delete();
        $plain->destroy();
    }

    public function unknown($var): void {
        $var->save();
        $var->delete();
    }

    public function countOnly(): void {
        $x = User::count();
        $x->save();
    }

    public function closureUser(): void {
        $x = new Plain();
        $fn = function () {
            $x = new User();
        };
        $x->save();
    }

    public function closurePlain(): void {
        $x = new User();
        $fn = function () {
            $x = new Plain();
        };
        $x->save();
    }

    public function arrowPlain(): void {
        $x = new User();
        $fn = fn () => $x = new Plain();
        $x->save();
    }

    public function saveAliased(User $u): void {
        $v = $u;
        $v->save();
    }
}
