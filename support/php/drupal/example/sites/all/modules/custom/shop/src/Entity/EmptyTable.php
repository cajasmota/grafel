<?php
namespace Drupal\shop\Entity;

use Drupal\Core\Entity\Annotation\ContentEntityType;
use Drupal\Core\Entity\ContentEntityBase;

#[ContentEntityType(id: "empty", base_table: "")]
class EmptyTable extends ContentEntityBase {}

#[ContentEntityType(id: "missing")]
class MissingTable extends ContentEntityBase {}
