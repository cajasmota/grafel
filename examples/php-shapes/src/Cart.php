<?php
namespace App\Shop;
use App\Util\Money as M;
trait T {}
interface I {}
enum Kind: string { case A = "a"; }
class Cart extends Base implements I {
    use T;
    public int $count = 0;
    public function total(int $x): int {
        return $x;
    }
}
function helper(): void {}
