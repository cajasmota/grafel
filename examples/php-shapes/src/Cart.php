<?php
namespace App\Shop;
use App\Util\Money as M;
trait T {}
trait U {}
interface I {}
class Base {}
enum Kind: string {
    case A = "a";
    case B = "b";
}
// #[Route("/ignored")]
#[Route("/users")]
#[Tag("shop")]
class Cart extends Base implements I {
    use T;
    use U;
    #[Column]
    public ?string $name = null;
    #[Id]
    public int $count = 0;
    public function total(int $x): int {
        return $x;
    }
    #[Handler, Logged]
    public function save(#[Input] int|string $id, ?array $opts = null): ?Cart {
        return null;
    }
    public function noReturn(int|string $id) {}
}
function helper(): void {}
