<?php
namespace App\Services;
use function App\Services\holderProvider as hp;

class ResultRepo {
    public function save(): void {}
}

class AltResultRepo {
    public function save(): void {}
}

class Holder {
    private ResultRepo $repo;
    private $untyped;
    private ResultRepo|AltResultRepo $union;
    private ResultRepo&AltResultRepo $intersection;
    private ?ResultRepo $nullable;
}

class PropBase {
    protected ResultRepo $baseRepo;
    protected $baseUntyped;
    protected ResultRepo|AltResultRepo $baseUnion;
}

class PropChild extends PropBase {
    public function inheritedProperty(): void {
        $this->baseRepo->save();
    }
}

class PropOverride extends PropBase {
    private AltResultRepo $baseRepo;

    public function overriddenProperty(): void {
        $this->baseRepo->save();
    }
}

class PropUntypedOverride extends PropBase {
    private $baseRepo;

    public function untypedOverrideProperty(): void {
        $this->baseRepo->save();
    }
}

class PropUnionOverride extends PropBase {
    private ResultRepo|AltResultRepo $baseRepo;

    public function unionOverrideProperty(): void {
        $this->baseRepo->save();
    }
}

function holderProvider(): Holder {}
function childHolderProvider(): PropChild {}
function overrideHolderProvider(): PropOverride {}
function nullableHolderProvider(): ?Holder {}
function unionHolderProvider(): Holder|AltResultRepo {}
function intersectionHolderProvider(): Holder&AltResultRepo {}
function externalHolderProvider(): \Vendor\OutsideHolder {}
function unknownProvider() {}

class FunctionPropCalls {
    public function run(): void {
        holderProvider()->repo->save();
        unknownProvider()->repo->save();
    }

    public function imported(): void {
        hp()->repo->save();
    }

    public function nullable(): void {
        nullableHolderProvider()->repo->save();
    }

    public function nullableProperty(): void {
        holderProvider()->nullable->save();
    }

    public function inherited(): void {
        childHolderProvider()->baseRepo->save();
    }

    public function overridden(): void {
        overrideHolderProvider()->baseRepo->save();
    }

    public function lookalikes(): void {
        unionHolderProvider()->repo->save();
        intersectionHolderProvider()->repo->save();
        externalHolderProvider()->repo->save();
        holderProvider()->union->save();
        holderProvider()->intersection->save();
        holderProvider()->untyped->save();
        holderProvider()->missing->save();
        childHolderProvider()->baseUntyped->save();
        childHolderProvider()->baseUnion->save();
    }
}
