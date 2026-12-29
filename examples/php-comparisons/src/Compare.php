<?php
class Compare {
    public function same($a, $b) {
        return $a == $b;
    }
    public function differs($a, $b) {
        return $a != $b;
    }
    public function alternate($a, $b) {
        return $a <> $b;
    }
    public function ordered($a, $b) {
        return $a <=> $b;
    }
    public function twice($a, $b) {
        return $a == $b && $a != $b;
    }
    public function strict($a, $b) {
        return $a === $b && $a !== $b;
    }
    public function closure($xs) {
        $f = function ($x) use ($xs) {
            // $x == $xs in a comment
            return $x == $xs;
        };
        $s = "a == b";
        return $f(1) . $s;
    }
}
function top_level($a, $b) {
    return $a == $b + 1;
}
$outside = 1 == 2;
$outside_two = 1 != 2;
