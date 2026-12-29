<?php

namespace App\Controllers;

trait HelperTrait {
    public function helper(): void {
        $this->shared();
    }

    public function shared(): void {}
}

trait OtherTrait {
    public function shared(): void {}
}

class TraitCalls {
    use HelperTrait;

    public function run(): void {
        $this->helper();
        $this->missing();
    }
}

class OwnWins {
    use HelperTrait;

    public function helper(): void {}

    public function run(): void {
        $this->helper();
    }
}

class Conflict {
    use HelperTrait, OtherTrait;

    public function run(): void {
        $this->shared();
    }
}

class Resolved {
    use HelperTrait, OtherTrait {
        HelperTrait::shared insteadof OtherTrait;
    }

    public function go(): void {
        $this->shared();
    }
}

class Aliased {
    use HelperTrait {
        helper as h;
    }

    public function go(): void {
        $this->h();
    }
}
