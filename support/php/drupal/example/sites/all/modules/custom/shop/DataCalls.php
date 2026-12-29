<?php
namespace Drupal\shop;

class DataCalls {
    public function read() {
        \Drupal::entityTypeManager()->getStorage("article")->load(1);
    }

    public function connectionArg() {
        \Drupal::database('default')->query("select * from pages");
    }

    public function write($entity) {
        \Drupal::entityTypeManager()->getStorage("article")->save($entity);
    }

    public function remove($entity) {
        \Drupal::entityTypeManager()->getStorage("article")->delete($entity);
    }

    public function unknown($id, $sql) {
        \Drupal::entityTypeManager()->getStorage("missing")->load(1);
        \Drupal::entityTypeManager()->getStorage($id)->load(1);
        \Drupal::database()->query("select * from articles");
        \Drupal::database()->query($sql);
    }

    public function lookalike() {
        StorageLookalike::entityTypeManager();
        StorageLookalike::entityTypeManager()->getStorage("article")->load(1);
        StorageLookalike::getStorage("article")->load(1);
        $store = new StorageLookalike();
        $store->getStorage("article")->load(1);
        DatabaseLookalike::database("default")->query("select * from pages");
    }
}

class StorageLookalike {
    public static function entityTypeManager() {}
    public static function getStorage($id) {}
    public function load($id) {}
}

class DatabaseLookalike {
    public static function database($connection) {}
    public function query($sql) {}
}
