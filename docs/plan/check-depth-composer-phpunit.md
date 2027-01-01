# Check: Composer/PSR-4, PHPUnit groups/fixtures, shared PHP

Checked 2026-12-31. No public PHP checkout is available in this offline workspace, so no
external repository was indexed. Counts are measured over the 150 tracked PHP files in
`examples/` and `support/php/` (`.php`, `.inc`, `.module`, `.install`, `.theme`). Forms with
count 0 are absent from those fixtures; their real-project frequency is **not known** and
must be measured before implementation tasks are opened.

Read coverage checked: `src/languages/php/`, `src/questions/show/`, `src/questions/flow/`,
`examples/php-test-groups/`, and `support/php/{laravel,drupal,codeigniter}/`. There is no
`support/php/composer/` or `support/php/phpunit/` folder, and no `composer.json` or
`phpunit.xml` reader.

## Counts

### Composer autoload / PSR-4

| Form | Count in tracked PHP fixtures | Current coverage / support folder |
|---|---:|---|
| `composer.json` files | 0 | none; not read as an input file |
| `autoload.psr-4` map | 0 | none |
| `autoload-dev.psr-4` map | 0 | none |
| `classmap`, `files`, `psr-0` autoload entries | 0 | none |
| `require 'vendor/autoload.php'` | 0 | none; counted under include/require |
| Namespace declarations | 98 in 98 files | core PHP, `src/languages/php/link/imports.blood`; no support folder |
| `use` imports resolved by namespace/alias | 133 imports in 46 files | core PHP, `src/languages/php/link/imports.blood`; no support folder |

The covered namespace/use form links project classes without consulting a Composer map;
external imports stay `outside ext:<name>`. Composer PSR-4 mapping itself is unused, so a
project does not need `composer.json` for current project-class links.

### PHPUnit groups and fixtures

| Form | Count in tracked PHP fixtures | Current coverage / support folder |
|---|---:|---|
| Test classes extending `TestCase` or a project test base | 5 classes (3 direct `TestCase`, 2 derived) | core PHP, `src/languages/php/link/link_nodes.blood`; `examples/php-test-groups/`; no support folder |
| Public test entry (`test*` or docblock `@test`) | 4 `test-entry = phpunit` facts | core PHP plus `src/questions/flow/impact.blood`; no support folder |
| Docblock `@group` on class or method | 2 facts (one class, one method) | core PHP, `src/languages/php/extract/annotations.blood`; `show`, `src/questions/show/show_groups.blood`; no support folder |
| Class-level `@group` visible on a test method | 0 | not covered; show reads only the node's own group fact |
| PHP 8 `#[Group('...')]` attribute | 0 | not covered; attribute rows are not mapped to the `group(...)` fact |
| Fixture lifecycle methods (`setUp`, `tearDown`, `setUpBeforeClass`, `tearDownAfterClass`) | 0 | methods and their calls are indexed, but no fixture role/fact is emitted |
| `@dataProvider` / `#[DataProvider]` / `@depends` / `#[Depends]` | 0 | not covered; no provider relation/fact |

`@group` lookalikes in strings, line comments, plain block comments and markdown are
already rejected by `examples/php-test-groups/`; they are not counted.

### Shared PHP include/require and superglobals

| Form | Count in tracked PHP fixtures | Current coverage / support folder |
|---|---:|---|
| `include`, `include_once`, `require`, `require_once` | 0 | none |
| `__DIR__` or `dirname(__FILE__)` path pieces | 0 | none |
| `$_GET`, `$_POST`, `$_REQUEST`, `$_SERVER`, `$_COOKIE`, `$_SESSION`, `$_FILES`, `$_ENV`, `$GLOBALS` | 0 | none |
| `filter_input(...)` or `getenv(...)` | 0 | none |

Include/require statements produce no file edge; each included PHP file is still indexed on
its own. Superglobal reads produce no fact or link. The Drupal, Laravel and CodeIgniter
support folders do not add rules for these forms.

## Ranked gaps

Ranking is by expected blast radius and likelihood of use in real PHP projects, not by the
fixture counts above (all missing forms are 0 here).

1. **Static include/require file edges.** Missing form: literal
   `include`/`include_once`/`require`/`require_once`, including `__DIR__ . '/x.php'` and
   `dirname(__FILE__) . '/x.php'`. Candidate: resolve a literal project-relative target in
   PHP extraction/linking and emit an existing `IMPORTS` link from the including file to the
   target file at the statement line; dynamic paths and missing files emit nothing.
   Folders: `src/languages/php/extract/extract.blood`, `src/languages/php/link/link_nodes.blood`,
   `examples/php-includes/`. Proof sketch: `require __DIR__ . '/helper.php';` gives
   `consumer.php -IMPORTS-> helper.php :line`; `include $path;` and `include 'missing.php';`
   give no link; helper calls keep resolving as before.

2. **PHPUnit fixture lifecycle roles.** Missing form: `setUp`, `tearDown`,
   `setUpBeforeClass`, `tearDownAfterClass` on PHPUnit test classes. Candidate: record one
   `phpunit-fixture` fact per lifecycle method (`setUp`, `tearDown`, `beforeClass`,
   `afterClass`) without changing its normal `CALLS`. Folders: `src/languages/php/link/link_nodes.blood`,
   `examples/php-test-groups/`. Proof sketch: a `TestCase` subclass with `setUp()` and
   `tearDown()` gets both fixture facts; a non-test class or lookalike `setup()` gets none;
   `test-entry` facts and calls stay unchanged.

3. **PHPUnit PHP 8 group/test attributes.** Missing form: `#[Group('name')]`,
   `#[Test]` (and namespaced `PHPUnit\Framework\Attributes\...` forms). Candidate: map
   imported or full PHPUnit `Group` attributes to the same `group(...)` attribute fact as
   `@group`, and `Test` attributes to the same public test-entry decision as `@test`.
   Folders: `src/languages/php/extract/annotations.blood`, `src/languages/php/link/link_nodes.blood`,
   `examples/php-test-groups/`. Proof sketch: `#[Group('slow')] public function testA()`
   gives `group(slow)` and a test-entry fact; an unrelated `#[Other\Group('no')]` and a
   private `#[Test]` method give none; docblock cases do not change.

4. **PHPUnit data provider and dependency references.** Missing form: `@dataProvider x`,
   `@depends x`, `#[DataProvider('x')]`, `#[Depends('x')]`. Candidate: for a test method on a
   PHPUnit test class, resolve the literal provider/dependency name in the same class and
   record a bounded relation fact (or existing `CALLS` to the provider method), with no guess
   for dynamic, missing or inherited-ambiguous names. Folders:
   `src/languages/php/link/link_nodes.blood`, `examples/php-test-groups/`. Proof sketch:
   `/** @dataProvider rows */` on `testOne` links/records `rows`; a missing method or
   `@dataProvider $name` gives nothing; lookalike strings and plain comments give nothing.

5. **Composer autoload/PSR-4 map facts.** Missing form: `composer.json` `autoload.psr-4`,
   `autoload-dev.psr-4`, and `files`/`classmap` entries. Candidate: read `composer.json` as a
   small input file, record its declared package name/dependencies and PSR-4 prefix-to-folder
   facts, without changing existing namespace/use links. Folders:
   `src/languages/php/`, `rules/inputs.json`, `examples/php-composer/`. Proof sketch: a manifest with
   `"App\\": "src/"` and `"App\\Tests\\": "tests/"` yields those two roots; malformed,
   missing or unrelated keys yield no facts; existing project class links stay identical.

6. **Class-level PHPUnit groups on methods.** Missing form: a `@group` written only on a test
   class and read from one of its test methods. Candidate: make `show` of a method include the
   classes' `@group` facts it inherits, keeping node facts unchanged. Folders:
   `src/questions/show/show_groups.blood`, `examples/php-test-groups/`. Proof sketch: a class
   with `/** @group db */` and method `testQuery` shows `db` for both class and method; a
   method-only group shows once; a non-test class or lookalike gets nothing.

7. **PHP superglobal reads.** Missing form: literal `$_GET['x']`, `$_POST['x']`,
   `$_REQUEST['x']`, `$_SERVER['KEY']`, `$_COOKIE['x']`, `$_SESSION['x']`,
   `$_FILES['x']`, `$_ENV['x']` and `$GLOBALS['x']`. Candidate: emit one literal
   `superglobal` fact per function (for example `GET:x`), sorted and deduplicated, and emit
   none for dynamic keys or lookalike strings. Folders: `src/languages/php/extract/extract.blood`,
   `examples/php-superglobals/`. Proof sketch: `$_GET['page']` and `$_SERVER['HTTP_HOST']`
   yield two facts; `$_GET[$name]` yields none; a string `'$_GET[x]'` and a comment yield none.
