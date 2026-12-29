<?php

namespace App\Controllers;

class StaticBuilder {
    public function withName(): static {
        return $this;
    }

    public function saveStatic(): void {}
}

class SelfBuilder {
    public function selfCopy(): self {
        return $this;
    }

    public function saveSelf(): void {}
}

class UnknownBuilder {
    public function unknownReturn() {
        return $this;
    }

    public function saveUnknown(): void {}
}

class UnionBuilder {
    public function unionReturn(): UnionBuilder|\stdClass {
        return $this;
    }

    public function saveUnion(): void {}
}

class ReturnedBuilder {
    public function selfCopy(): self {
        return $this;
    }

    public function saveReturned(): void {}
}

trait SoloFluent {
    public function me(): self {
        return $this;
    }
}

class SoloUser {
    use SoloFluent;

    public function saveSolo(): void {}

    public function runSelf(): void {
        $this->me()->saveSolo();
    }
}

trait SharedFluent {
    public function sharedMe(): self {
        return $this;
    }

    public function sharedStatic(): static {
        return $this;
    }
}

class SharedUser {
    use SharedFluent;

    public function saveShared(): void {}

    public function runStatic(): void {
        $this->sharedStatic()->saveShared();
    }
}

class OtherSharedUser {
    use SharedFluent;
}

class SharedCaller {
    public function runSelf(SharedUser $u): void {
        $u->sharedMe()->saveShared();
    }
}

class FluentCalls {
    public function builder(): ReturnedBuilder {
        return new ReturnedBuilder();
    }

    public function staticChain(): void {
        (new StaticBuilder())->withName()->saveStatic();
    }

    public function selfChain(): void {
        (new SelfBuilder())->selfCopy()->saveSelf();
    }

    public function builderChain(): void {
        $this->builder()->selfCopy()->saveReturned();
    }

    public function unknownChain(): void {
        (new UnknownBuilder())->unknownReturn()->saveUnknown();
    }

    public function unionChain(): void {
        (new UnionBuilder())->unionReturn()->saveUnion();
    }
}
