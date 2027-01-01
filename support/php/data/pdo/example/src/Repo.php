<?php

namespace App;

use PDO;

class Repo {
    private PDO $db;

    public function __construct(PDO $db) {
        $this->db = $db;
    }

    public function literalRead(): void {
        $this->db->query("SELECT * FROM users WHERE active = 1");
    }

    public function prepareWrite(): void {
        $sql = "INSERT INTO users (name) VALUES (:name)";
        $this->db->prepare($sql);
    }

    public function execDelete(): void {
        $this->db->exec('DELETE FROM sessions');
    }

    public function heredocRead(): void {
        $sql = <<<SQL
SELECT * FROM orders WHERE id = 1
SQL;
        $this->db->query($sql);
    }

    public function concatRead(int $id): void {
        $this->db->query("SELECT * FROM claims WHERE id = " . $id);
    }

    public function appendRead(): void {
        $sql = "SELECT * FROM accounts";
        $sql .= " WHERE active = 1";
        $this->db->query($sql);
    }

    public function assignedConcat(int $id): void {
        $sql = "SELECT * FROM people WHERE id = " . $id;
        $this->db->query($sql);
    }

    public function nowdocRead(): void {
        $sql = <<<'SQL'
SELECT * FROM reports
SQL;
        $this->db->query($sql);
    }

    public function tableHole(string $table): void {
        $this->db->query("SELECT * FROM " . $table . " WHERE id = 1");
        $this->db->query("SELECT * FROM {$table} WHERE id = 1");
    }

    public function concatWhere(): void {
        $where = " WHERE active = 1";
        $this->db->query("SELECT * FROM frag_tbl" . $where);
    }

    public function appendWhere(): void {
        $where = " WHERE active = 1";
        $sql = "SELECT * FROM frag_tbl_two";
        $sql .= $where;
        $this->db->query($sql);
    }

    public function branchWhere(bool $active): void {
        $where = "";
        if ($active) {
            $where = " WHERE active = 1";
        }
        $this->db->query("SELECT * FROM branch_items" . $where);
    }

    public function gluedHoles(string $year, string $prefix): void {
        $this->db->query("SELECT * FROM log_" . $year);
        $this->db->query($prefix . "users");
    }

    public function executeOnly(): void {
        $stmt = $this->db->prepare("SELECT * FROM jobs");
        $stmt->execute();
    }

    public function unknownReceiver($unknown): void {
        $unknown->exec("DELETE FROM fallback_items");
        $unknown->query("not sql");
        $unknown->query("SELECT 1");
    }
}

class OwnPDO extends PDO {
}

class SubRepo {
    public function load(): void {
        $db = new OwnPDO("sqlite::memory:");
        $db->query("SELECT * FROM subclass_items");
    }
}

class Factory {
    public function connect(): PDO {
        return new PDO("sqlite::memory:");
    }

    public function load(): void {
        $this->connect()->query("SELECT * FROM returned_items");
        $db = $this->connect();
        $db->exec("UPDATE returned_items SET seen = 1");
    }
}

class NotDb {
    public function query(string $sql): void {
    }
}

class NonPdo {
    public function load(NotDb $db): void {
        $db->query("SELECT * FROM ghost_non_pdo");
    }
}
