<?php

namespace Config;

use App\Controllers\Users;

$routes->get('users', 'Users::index');
$routes->post('users', 'Users::create');
$routes->get('users/(:num)', 'Users::show/$1');
$routes->put('users/(:num)', 'Users::update/$1');
$routes->delete('users/(:num)', 'Users::delete/$1');
$routes->patch('users/(:num)', 'Users::patch/$1');
$routes->get('files/(:any)', 'Files::view/$1');
$routes->get('posts/(:segment)', 'Posts::one/$1');
$routes->get('hashes/(:hash)', 'Users::hash/$1');
$routes->get('health', 'Health::check');
$routes->get('ghosts/(:bogus)', 'Users::ghost/$1');
// $routes->get('commented/(:num)', 'Users::show/$1');
$label = 'not-a-route/(:num)';
$routes->get($dynamic, 'Users::index');
$routes->get('missing', 'Missing::go');
$routes->post('unknown', 'Users::nope');
$routes->get('lookalike', $handler);
$other->get('wrong-receiver', 'Users::index');
$routes->add('not-a-verb', 'Users::index');
