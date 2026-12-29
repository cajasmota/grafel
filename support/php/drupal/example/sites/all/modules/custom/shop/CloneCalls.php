<?php
namespace Drupal\shop;

class CloneRepo {
    public function save() {}
    public function propSave() {}
    public function newSave() {}
}

class ClonePlain {
    private CloneRepo $repo;
    public function plainSave() {}
}

class CloneBase {
    public function me(): static { return $this; }
    public function target() {}
}

class CloneChild extends CloneBase {
    public function go() {
        (clone $this->me())->target();
    }

    public function target() {}
}

class CloneCalls {
    private CloneRepo $repo;

    public function run(CloneRepo $repo, $unknown) {
        (clone $repo)->save();
        (clone $this->repo)->propSave();
        (clone $unknown)->save();
        $plain = new ClonePlain();
        (clone $plain)->plainSave();
        (clone (new CloneRepo()))->newSave();
    }
}
