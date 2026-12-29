<?php
namespace Drupal\shop;

class ServiceCalls {
    public function run($id) {
        \Drupal::service("shop.cart")->add("item");
        \Drupal::service("missing")->go();
        \Drupal::service("shop.cart")->unknown();
        \Drupal::service($id)->add("item");
        DrupalDemo::service("shop.cart")->add("item");
    }
}

class DrupalDemo {
    public static function service($id) {}
    public function go() {}
    public function unknown() {}
}
