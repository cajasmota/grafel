<?php

namespace Other;

function mysqli_query($conn, string $sql): void {
}

function lookalike($conn): void {
    mysqli_query($conn, "SELECT * FROM ghost_lookalike");
}
