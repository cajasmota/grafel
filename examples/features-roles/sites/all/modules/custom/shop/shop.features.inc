<?php
/**
 * @file
 * Shop Features permissions and roles.
 */

function shop_user_default_permissions() {
  $permissions = array();

  $permissions['manage shop orders'] = array(
    'name' => 'manage shop orders',
    'roles' => array(
      'editor' => 'editor',
      'admin' => 'admin',
    ),
    'module' => 'shop',
  );

  $permissions['view shop orders'] = array(
    'name' => 'view shop orders',
    'roles' => array(
      'editor' => 'editor',
    ),
    'module' => 'shop',
  );

  $permissions['use: shop'] = array(
    'name' => 'use: shop',
    'roles' => array(
      'editor' => 'editor',
    ),
    'module' => 'shop',
  );

  $permissions['semi;colon'] = array(
    'name' => 'semi;colon',
    'roles' => array(
      'admin' => 'admin',
    ),
    'module' => 'shop',
  );

  $permissions['empty shop orders'] = array(
    'name' => 'empty shop orders',
    'roles' => array(),
    'module' => 'shop',
  );

  return $permissions;
}
