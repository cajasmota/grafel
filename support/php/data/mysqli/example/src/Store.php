<?php

namespace App;

use mysqli;
use function mysqli_query as mq;

class Store {
    private mysqli $db;

    public function __construct(mysqli $db) {
        $this->db = $db;
    }

    public function literalRead(): void {
        $this->db->query("SELECT * FROM customers");
    }

    public function heredocWrite(): void {
        $sql = <<<SQL
INSERT INTO audit_log (msg) VALUES ('x')
SQL;
        $this->db->query($sql);
    }

    public function concatRead(int $id): void {
        $this->db->query("SELECT * FROM invoices WHERE id = " . $id);
    }

    public function appendWrite(): void {
        $sql = "UPDATE accounts";
        $sql .= " SET seen = 1";
        $this->db->query($sql);
    }

    public function prepareRead(): void {
        $stmt = $this->db->prepare("SELECT * FROM prepared_rows");
        $stmt->execute();
    }
}

function procedural($conn): void {
    mysqli_query($conn, "DELETE FROM old_rows");
    mysqli_query($conn, <<<SQL
SELECT * FROM procedural_items
SQL);
}

function aliased($conn): void {
    mq($conn, "SELECT * FROM alias_items");
}

function created(): void {
    $db = new mysqli("localhost", "u", "p", "app");
    $db->query("SELECT * FROM created_items");
}

function unknownReceiver($unknown): void {
    $unknown->query("SELECT * FROM fallback_rows");
    $unknown->query("plain text");
    $unknown->query("SELECT 1");
}

class Searcher {
    public function query(string $sql): void {
    }
}

function wrongType(Searcher $s): void {
    $s->query("SELECT * FROM ghost_mysqli");
}

class Overwritten
{
    private mysqli $db;

    public function change()
    {
        $sql = "SELECT * FROM first_tbl";
        $this->db->query($sql);
        $sql = "UPDATE second_tbl SET a = 1";
        $this->db->query($sql);
    }
}
