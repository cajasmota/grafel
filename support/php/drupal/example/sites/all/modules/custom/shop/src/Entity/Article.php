<?php
namespace Drupal\shop\Entity;

use Drupal\Core\Entity\Annotation\ContentEntityType;
use Drupal\Core\Entity\ContentEntityBase;
use Drupal\Core\Field\FieldType;

#[ContentEntityType(id: "article", base_table: "articles")]
class Article extends ContentEntityBase {
    #[FieldType("string")]
    public $title;

    /**
     * @FieldType("entity_reference")
     */
    public $author;

    public $body;

    #[FieldType("ignored_on_method")]
    public function ignored(): void {}
}
