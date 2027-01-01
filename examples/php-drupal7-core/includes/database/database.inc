<?php
function db_query($query, array $args = array(), array $options = array()) { return 1; }
function db_select($table, $alias = NULL, array $options = array()) { return new SelectQuery($table); }
function db_insert($table, array $options = array()) { return 1; }
function db_update($table, array $options = array()) { return 1; }

class SelectQuery {
  public function __construct($table) {}
  public function join($table, $alias = NULL, $condition = NULL) { return $this; }
  public function execute() { return 1; }
}
