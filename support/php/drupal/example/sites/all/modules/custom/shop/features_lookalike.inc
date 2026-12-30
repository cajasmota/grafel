<?php
// Not a Features export: these arrays must give no role facts.
function shop_lookalike_permission_roles() {
  $permissions = array();
  $permissions['lookalike permission'] = array(
    'name' => 'lookalike permission',
    'roles' => array(
      'editor' => 'editor',
    ),
  );
  $roles = array(
    'editor' => array(
      'name' => 'editor',
      'permissions' => array('lookalike permission'),
    ),
  );
  return $permissions;
}
