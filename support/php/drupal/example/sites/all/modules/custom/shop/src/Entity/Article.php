<?php
namespace Drupal\shop\Entity;

use Drupal\Core\Entity\Annotation\ContentEntityType;
use Drupal\Core\Entity\ContentEntityBase;

#[ContentEntityType(id: "article", base_table: "articles")]
class Article extends ContentEntityBase {}
