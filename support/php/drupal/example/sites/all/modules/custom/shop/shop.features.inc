<?php
/**
 * @file
 * shop.features.inc
 */

/**
 * Implements hook_user_default_permissions().
 */
function shop_user_default_permissions() {
  $permissions = array();

  // Exported permission: 'manage shop orders'.
  $permissions['manage shop orders'] = array(
    'name' => 'manage shop orders',
    'roles' => array(
      'editor' => 'editor',
      'admin' => 'admin',
    ),
    'module' => 'shop',
  );

  // Variable role names give no grant.
  $permissions['manage dynamic orders'] = array(
    'name' => 'manage dynamic orders',
    'roles' => array(
      $role => $role,
    ),
    'module' => 'shop',
  );

  $permission_name = 'manage variable orders';
  $permissions[$permission_name] = array(
    'name' => $permission_name,
    'roles' => array(
      'editor' => 'editor',
    ),
    'module' => 'shop',
  );

  return $permissions;
}

/**
 * Implements hook_user_default_roles().
 */
function shop_user_default_roles() {
  $roles = array();

  // Exported role: editor.
  $roles['editor'] = array(
    'name' => 'editor',
    'weight' => 0,
    'permissions' => array(
      'view shop orders',
    ),
  );

  // Exported role: admin.
  $roles['admin'] = array(
    'name' => 'admin',
    'weight' => 1,
    'permissions' => array(
      'view shop orders',
    ),
  );

  // Variable permission names give no grant.
  $roles['dynamic role'] = array(
    'name' => 'dynamic role',
    'permissions' => array(
      $permission => 'manage dynamic orders',
      'manage shop orders' . $suffix,
    ),
  );

  return $roles;
}

/**
 * Implements hook_user_default_permissions() with short array syntax.
 */
function shop_short_user_default_permissions() {
  $permissions = [
    'sell short items' => [
      'name' => 'sell short items',
      'roles' => [
        'editor' => 'editor',
      ],
      'module' => 'shop',
    ],
  ];

  // Entry-by-entry short array syntax.
  $permissions['ship short items'] = [
    'name' => 'ship short items',
    'roles' => ['admin'],
  ];

  return $permissions;
}

/**
 * Implements hook_user_default_roles() with short array syntax.
 */
function shop_short_user_default_roles() {
  $roles = [
    'packer' => [
      'name' => 'packer',
      'permissions' => [
        'view shop orders',
        'scan packed items' => 'scan packed items',
        'count packed items' => 1,
        'const packed items' => SHOP_PACKED_PERM,
      ],
    ],
  ];

  // Entry-by-entry short array syntax.
  $roles['shipper'] = [
    'name' => 'shipper',
    'permissions' => [
      'ship short items' => 1,
    ],
  ];

  return $roles;
}
