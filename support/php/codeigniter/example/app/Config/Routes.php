<?php

namespace Config;

use App\Controllers\Users;

$routes->get('users', 'Users::index');
$routes->post('users', 'Users::create');
$routes->put('users/(:num)', 'Users::update/$1');
$routes->delete('users/(:num)', 'Users::delete/$1');
$routes->patch('users/(:num)', 'Users::patch/$1');
$routes->get($dynamic, 'Users::index');
$routes->get('missing', 'Missing::go');
$routes->post('unknown', 'Users::nope');
$routes->get('lookalike', $handler);
$other->get('wrong-receiver', 'Users::index');
$routes->add('not-a-verb', 'Users::index');
