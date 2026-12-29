<?php
namespace Drupal\shop\Entity;

use Drupal\Core\Entity\Annotation\ContentEntityType;
use Drupal\Core\Entity\ContentEntityBase;

#[ContentEntityType(id: "page_variant", base_table: "pages")]
class PageVariant extends ContentEntityBase {}
