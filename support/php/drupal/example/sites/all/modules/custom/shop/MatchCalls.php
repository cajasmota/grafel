<?php
namespace Drupal\shop;

class Repo {
    public function save() {}
}

class AltRepo {
    public function save() {}
}

class MatchCalls {
    public function sameType($k) {
        $repo = match($k) {
            1 => new Repo(),
            default => new Repo(),
        };
        $repo->save();
    }

    public function mixed($k) {
        $repo = match($k) {
            1 => new Repo(),
            default => new AltRepo(),
        };
        $repo->save();
    }

    public function unknown($k, $unknown) {
        $repo = match($k) {
            1 => new Repo(),
            default => $unknown,
        };
        $repo->save();
    }

    public function nullArm($k) {
        $repo = match($k) {
            1 => new Repo(),
            default => null,
        };
        $repo->save();
    }

    public function nonProject($k) {
        $repo = match($k) {
            1 => new Repo(),
            default => new MissingRepo(),
        };
        $repo->save();
    }
}
