<?php
function handle($worker): void {
    $worker->run();
}

function loose($unknown): void {
    $unknown->used();
    $unknown->save();
}

function one($unknown): void {
    $unknown->only();
}
