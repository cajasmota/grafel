<?php
// A non-export config array in a Features file must give no role facts.
function extra_features_config() {
  $config = array(
    'name' => 'other thing',
    'roles' => array(
      'editor' => 'editor',
    ),
  );
  $short = [
    'name' => 'short thing',
    'permissions' => [
      'lookalike permission' => 'lookalike permission',
    ],
  ];
  return $config;
}
