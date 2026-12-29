<?php
namespace Drupal\shop;

class Repo {
    public function save() {}
}

class Plain {
    public function save() {}
}

class NewChainCalls {
    public function run() {
        (new Repo())->save();
        (new Repo())->missing();
        (new Plain())->save();
        (new Missing())->save();
    }
}
