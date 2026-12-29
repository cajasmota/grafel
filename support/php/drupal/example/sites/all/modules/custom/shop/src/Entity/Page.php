<?php
namespace Drupal\shop\Entity;

use Drupal\Core\Entity\ContentEntityBase;

/**
 * @ContentEntityType(
 *   id = "page",
 *   base_table = "pages",
 * )
 */
class Page extends ContentEntityBase {
    /** @FieldType("text") */
    public $summary;

    /** FieldType("wrong") in text is not an annotation */
    public $plain;
}
