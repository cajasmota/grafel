<?php
namespace App\Services;

use App\Models\User;

class RepoService {
    public function save(): void {}
}

class AltService {
    public function save(): void {}
}

function repoProvider(): RepoService {}

function nullableProvider(): ?RepoService {}

function unionProvider(): RepoService|AltService {}

function intersectionProvider(): RepoService&AltService {}

function externalProvider(): \Vendor\RepoProvider {}

function unknownProvider() {}

class ReturnCalls {
    public function run(): void {
        repoProvider()->save();
        nullableProvider()->save();
        unionProvider()->save();
        intersectionProvider()->save();
        externalProvider()->save();
        unknownProvider()->save();
    }
}
