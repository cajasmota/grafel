<?php
// A function of the same name in a namespace of the project: no table.
namespace Other\Lib;

function db_query($text) { return $text; }

function own_query() { return db_query("SELECT * FROM {shadow_one}"); }
