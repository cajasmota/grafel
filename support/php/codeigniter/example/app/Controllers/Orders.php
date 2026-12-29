<?php

namespace App\Controllers;

class Orders {
    public function index(): void {
        $db = db_connect();
        $db->table("orders")->get();
    }

    public function store($row): void {
        $db = \Config\Database::connect();
        $db->table("orders")->insert($row);
    }

    public function updateOrder($row): void {
        $db = db_connect();
        $db->table("orders")->where("status = 'paid'")->update($row);
    }

    public function deleteOrder(): void {
        $db = db_connect();
        $db->table("orders")->delete();
    }

    public function typed(\CodeIgniter\Database\BaseConnection $db): void {
        $db->table("typed_orders")->get();
    }

    public function lookup($name): void {
        $db = db_connect();
        $db->table($name)->get();
    }

    public function plain(): void {
        $plain = new \stdClass();
        $plain->table("lookalike")->get();
    }

    public function unknown($db): void {
        $db->table("ghosts")->get();
    }
}
