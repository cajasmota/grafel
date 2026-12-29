<?php
namespace Drupal\shop\Entity;

/**
 * A plain class that mentions base_table = "lookalike" in a docblock.
 */
// #[ContentEntityType(id: "commented", base_table: "commented")]
class PlainLookalike {
    public string $base_table = "lookalike";

    #[FieldType("string")]
    public $wrong_field;
}

/** @ContentEntityType(id = "first", base_table = "first_table") */
/* plain */
class FalseDoc {}

/** @ContentEntityType(id = "concat", base_table = "art" . "icles") */
class NonLiteralTable {}

/** @ContentEntityType(id = "iface", base_table = "iface_table") */
interface AnnotatedInterface {}

/** @ContentEntityType(id = "trait", base_table = "trait_table") */
trait AnnotatedTrait {}

/** @ContentEntityType(id = "misplaced", base_table = "misplaced_table") */
function misplaced() {}

class MisplacedDoc {}
