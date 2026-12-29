<?php
namespace App\Shop;

use App\Services\Greeter as G;
use App\Services\Other;
use function App\Services\greeting as greet;

class Runner {
    public function helper(): void {}

    public function run(G $g): void {
        $g->hello();
        G::make();
        $made = new \App\Services\Greeter();
        $made->hello();
        $this->helper();
        $g->helper();
        greet();
        helper();
        $missing = new \App\Services\Missing();
    }
}
