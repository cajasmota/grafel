<?php
namespace Drupal\shop\Entity;

use Drupal\Core\Entity\Annotation\ContentEntityType;
use Drupal\Core\Field\FieldType;

#[ContentEntityType(id: "attr", base_table: "attrs")]
class AttrEntity {
    #[FieldType("integer")]
    public $count;

    public function __construct(
        #[FieldType("string")]
        public string $name
    ) {}
}
