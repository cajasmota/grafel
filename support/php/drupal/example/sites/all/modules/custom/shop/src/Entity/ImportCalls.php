<?php
namespace Drupal\shop\Entity;

use function Drupal\shop\Helper\format_text as fmt;
use Drupal\shop\Entity\Article as Target;
use function Drupal\shop\Helper\format_text as Target;
use function Drupal\shop\Helper\format_text;
use Drupal\shop\Helper\Plain;
use const Drupal\shop\Helper\format_text as const_fmt;

class ImportCalls {
    public function importedAlias() {
        fmt("a");
    }

    public function sameAliasFunction() {
        Target("b");
    }

    public function sameAliasClass() {
        Target::ignored();
    }

    public function importedPlain() {
        format_text("c");
    }

    public function plainClassLookalike() {
        Plain();
    }

    public function constLookalike() {
        const_fmt("d");
    }
}
