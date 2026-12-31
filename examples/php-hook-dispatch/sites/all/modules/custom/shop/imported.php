<?php
namespace ShopImport;

use function Lib\module_invoke_all;

function shop_alias_trigger() {
  module_invoke_all('help');
}

function shop_alias_upper_trigger() {
  MODULE_INVOKE_ALL('help');
}
