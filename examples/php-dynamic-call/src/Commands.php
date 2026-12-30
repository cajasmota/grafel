<?php
namespace App\Shop;

interface ShopCommand {
    public function execute(): void;
}

class RunJob implements ShopCommand {
    public function execute(): void {}
}

interface FirstAction {
    public function run(): void;
}

interface SecondAction {
    public function run(): void;
}

class FirstJob implements FirstAction {
    public function run(): void {}
}

class SecondJob implements SecondAction {
    public function run(): void {}
}

class PlainWorker {
    public function work(): void {}
}
