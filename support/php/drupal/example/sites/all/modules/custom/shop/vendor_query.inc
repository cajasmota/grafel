<?php
// The name comes from a package: no table.
use function Vendor\Lib\db_query;

function shop_vendor_query() { return db_query("SELECT * FROM {shadow_two}"); }
