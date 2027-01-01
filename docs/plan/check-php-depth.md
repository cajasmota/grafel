# PHP depth check: Laravel, Symfony/Doctrine, Drupal, Composer and PHPUnit

Checked 2026-12-31. No external PHP project is present in the offline corpora and network use is
disabled, so real-project frequencies are **not known** and are not guessed below. Counts are from
the checked-in PHP corpus only: 150 PHP files under `examples/` and `support/php/`, 12 Drupal
`.info`/YAML inputs, and the expected graphs under `support/php/{laravel,drupal}/example` and
`examples/php-*`. A `0` means "not in these fixtures", not "not used in real projects". Ranking
therefore uses fixture evidence first and then the breadth of a wholly unsupported family named by
`docs/plan/expansion.md`; treat it as a planning order, not a measured frequency order.

## Counts

Commands used (run from the repository root):

```sh
find examples support/php rules/php -type f \( -name '*.php' -o -name '*.inc' -o -name '*.module' -o -name '*.install' -o -name '*.theme' \) | wc -l  # 150
find examples support/php -type f \( -name '*.routing.yml' -o -name '*.services.yml' -o -name '*.info.yml' -o -name '*.info' \) | wc -l  # 12
grep -RhoE 'Route::(get|post|put|delete|patch)\(' examples support/php | wc -l  # 15
grep -RhoE 'Route::(resource|apiResource)\(' examples support/php | wc -l  # 7
grep -RhoE 'Route::(group|prefix|middleware)\b' examples support/php | wc -l  # 7
grep -RIlE 'Symfony\\|Doctrine\\' examples support/php | wc -l  # 0
find examples support/php -name composer.json | wc -l  # 0
grep -RIlE --include='*.php' 'extends (\\?PHPUnit\\Framework\\)?TestCase' examples support/php | wc -l  # 3
grep -RhoE --include='*.php' '@test\b' examples support/php | wc -l  # 4
grep -RhoE --include='*.php' '#\[Test\b' examples support/php | wc -l  # 0
grep -RhoE --include='*.php' '@group[[:space:]]' examples support/php | wc -l  # 5
grep -RhoE --include='*.php' '#\[Group[[:space:]]*\(' examples support/php | wc -l  # 0
grep -c ' -IMPLEMENTS-> http:' support/php/laravel/example/expected/graph.txt support/php/drupal/example/expected/graph.txt  # 30, 10
grep -c ' -MAPS_TO-> ' support/php/laravel/example/expected/graph.txt support/php/drupal/example/expected/graph.txt  # 5, 5
grep -c ' -READS-> ' support/php/laravel/example/expected/graph.txt support/php/drupal/example/expected/graph.txt  # 9, 3
grep -c ' -WRITES-> ' support/php/laravel/example/expected/graph.txt support/php/drupal/example/expected/graph.txt  # 10, 2
grep -c 'fact .* hook =' support/php/drupal/example/expected/graph.txt examples/php-hook-dispatch/expected/graph.txt  # 7, 7
grep -c ' -MAY_CALL-> ' examples/php-hook-dispatch/expected/graph.txt  # 9
grep -c 'fact .* test-entry' examples/php-test-groups/expected/graph.txt  # 4
grep -c 'fact .*attribute = group' examples/php-test-groups/expected/graph.txt  # 2
grep -c '^endpoint' examples/php-hook-dispatch/expected/graph.txt  # 1
grep -RhE --include='*.module' --include='*.inc' '^[[:space:]]*(return[[:space:]]+)?module_exists\(' examples support/php | wc -l  # 5
find examples support/php -name '*.info' | wc -l  # 8
find examples support/php -name '*.info.yml' | wc -l  # 2
grep -cE '^  shop\.' support/php/drupal/example/sites/all/modules/custom/shop/shop.services.yml  # 5
grep -c 'fact .* service =' support/php/drupal/example/expected/graph.txt  # 1
```

### Coverage by family

| Family | Forms seen in the offline corpus | Fixture count | Coverage now | Current support folder | First bounded candidate |
|---|---|---:|---|---|---|
| Laravel | explicit route verbs, resources, route groups; Eloquent table, read, write | 15 verb calls, 7 resource calls, 7 groups; graph has 30 `IMPLEMENTS`, 5 `MAPS_TO`, 9 `READS`, 10 `WRITES` | route and Eloquent core covered; relations, query builder, container and dispatch missing | `support/php/laravel/` | Eloquent relations (rank 1) |
| Symfony / Doctrine | Doctrine entity/repository calls; Symfony routes and services YAML | 0 references | none; generic PHP names, attributes and calls only | none for these technologies; new `support/php/symfony/`, `support/php/doctrine/` | Doctrine entity table mapping (rank 5) |
| Drupal 8-10 | `.info.yml`, `.routing.yml`, `.services.yml`, `ContentEntityType`, `FieldType`, storage load/save/delete, database query | 12 YAML/info inputs; graph has 10 `IMPLEMENTS`, 5 `MAPS_TO`, 3 `READS`, 2 `WRITES` | partial | `support/php/drupal/` | Extra entity storage read/write methods (rank 9) |
| Drupal 7 | `.info` metadata/dependencies, canonical hooks, `hook_menu`, `module_exists`, Features roles, literal hook dispatch | 7 hook facts in the Drupal example; 7 hook facts and 9 `MAY_CALL` in the hook-dispatch example | partial | `support/php/drupal/`; `src/languages/php/` | Database API reads/writes (rank 11) |
| Composer / PSR-4 | `composer.json` package metadata, requires, PSR-4 roots, classmap/files | 0 `composer.json` | none; `rules/inputs.json` lists only Drupal inputs for PHP | none; new `support/php/composer/` | Manifest facts and PSR-4 roots (rank 14) |
| PHPUnit | TestCase subclasses in test paths, public `test*`/`@test`, docblock `@group`, impact through helpers | 3 TestCase files; graph has 4 `test-entry` and 2 `group` facts | partial | no support folder; logic in `src/languages/php/{annotations,link_nodes}.blood` and `examples/php-test-groups/` | Attribute parity `#[Test]`/`#[Group]` (rank 15) |

### Laravel forms

| Form | Fixture count | Now | Current place |
|---|---:|---|---|
| `Route::get/post/put/delete/patch` with literal path and handler | 15 calls | covered | `support/php/laravel/rules.yaml`; `src/languages/php/routes/routes.blood` |
| `Route::resource` / `apiResource` with `only`, `except`, `parameters` | 7 calls | covered | `support/php/laravel/rules.yaml`; `src/languages/php/routes/routes_resource.blood` |
| `Route::group` / `prefix` / `middleware` chains | 7 calls | covered | `support/php/laravel/rules.yaml`; `src/languages/php/extract/group_calls.blood` |
| Eloquent `extends Model`, `$table`, plural snake table | 5 `MAPS_TO` in expected graph | covered | `support/php/laravel/rules.yaml`; `src/languages/php/data/tables.blood` |
| Eloquent model and chained reads/writes (`find`, `first`, `all`, `get`, `count`, `where()->get()`, `create`, `save`, `update`, `delete`, `destroy`) | 9 `READS`, 10 `WRITES` in expected graph | covered | `support/php/laravel/rules.yaml`; `src/languages/php/data/model_calls.blood` |
| Eloquent relations (`hasMany`, `belongsTo`, `hasOne`, `belongsToMany`, morph relations) | 0 | gap 1 | `support/php/laravel/` |
| Query builder `DB::table(...)` reads and writes | 0 (`User::where()->get()` is Eloquent and covered) | gap 2 | `support/php/laravel/` |
| Container `app(Class::class)` / `resolve(Class::class)` return types | 0 | gap 3 | `support/php/laravel/` |
| Literal dispatch of jobs/events to handlers | 0 | gap 4 | `support/php/laravel/` |

### Symfony / Doctrine forms

| Form | Fixture count | Now | Current place |
|---|---:|---|---|
| Doctrine `#[ORM\Entity]` / `@ORM\Entity` and literal table mapping | 0 | gap 5 | new `support/php/doctrine/` |
| Doctrine entity-manager and repository reads/writes (`find`, `remove`, `persist`) | 0 | gap 6 | new `support/php/doctrine/` |
| Symfony routes as attributes and `config/routes.yaml` | 0 | gap 7 | new `support/php/symfony/` |
| Symfony `config/services.yaml` service ids to classes | 0 | gap 8 | new `support/php/symfony/` |

### Drupal 8-10 forms

| Form | Fixture count | Now | Current place |
|---|---:|---|---|
| `.info.yml` module name | 2 `.info.yml` inputs | covered | `support/php/drupal/rules.yaml`; `src/languages/php/modules/modules.blood` |
| `.routing.yml` endpoints and `_controller` / `_form` handlers | 10 `IMPLEMENTS` in expected graph | covered | `support/php/drupal/rules.yaml`; `src/languages/php/routes/routing.blood` |
| `.services.yml` service id to class and `\Drupal::service()` calls | 5 `.services.yml` entries, 1 mapped class fact in fixture | covered | `support/php/drupal/rules.yaml`; `src/languages/php/modules/services.blood` |
| `ContentEntityType` `base_table` mapping | 5 `MAPS_TO` in Drupal expected graph | covered | `support/php/drupal/rules.yaml`; `src/languages/php/data/table_facades.blood` |
| `FieldType` fields on entity properties | 7 source annotations/attributes | covered | `support/php/drupal/rules.yaml`; `src/languages/php/types/fields.blood` |
| Entity storage `load` / `save` / `delete` and database `query` reads | 3 `READS`, 2 `WRITES` in expected graph | covered | `support/php/drupal/rules.yaml`; `src/languages/php/data/table_facades.blood` |
| Extra storage methods (`loadMultiple`, `loadByProperties`, `getQuery`, `deleteMultiple`) | 0 | gap 9 | `support/php/drupal/` |
| Event subscriber maps (`getSubscribedEvents` literal arrays) | 0 | gap 10 | shared `support/php/symfony/` rule for Drupal and Symfony |

### Drupal 7 forms

| Form | Fixture count | Now | Current place |
|---|---:|---|---|
| Canonical `<module>_<hook>` facts in `.module` / `.inc` | 7 hook facts in Drupal expected graph | covered | `support/php/drupal/rules.yaml`; `src/languages/php/modules/modules.blood` |
| `.info` module metadata, `core = 7.x`, declared dependencies | 8 `.info` inputs in the two Drupal examples | covered | `support/php/drupal/rules.yaml`; `src/languages/php/modules/module_info.blood` |
| `hook_menu` literal endpoints, callbacks and access arguments | 1 endpoint in hook-dispatch example | covered | `support/php/drupal/rules.yaml`; `src/languages/php/modules/hook_menu.blood` |
| `module_exists` optional module references | 5 source calls | covered | `support/php/drupal/rules.yaml`; `src/languages/php/modules/module_deps.blood` |
| Features permission-to-role exports and `roles` question | fixture Features files | covered | `src/languages/php/modules/features.blood`; `src/questions/` |
| Literal hook dispatch (`module_invoke_all`, `module_invoke`, `user_module_invoke`) | 9 `MAY_CALL` in hook-dispatch example | covered | `support/php/drupal/rules.yaml`; `src/languages/php/modules/hook_dispatch.blood` |
| Database API (`db_query`, `db_select`, `db_insert`, `db_update`, `db_delete`) | 0 | gap 11 | `support/php/drupal/` |
| Form API callbacks (`#submit`, `#validate`, `#element_validate`, `#ajax`) | 0 | gap 12 | `support/php/drupal/` |
| Theme registry and render arrays (`hook_theme`, `#theme`, theme functions) | 0 | gap 13 | `support/php/drupal/` |

### Composer / PSR-4 and PHPUnit forms

| Form | Fixture count | Now | Current place |
|---|---:|---|---|
| `composer.json` package name, `require`, `require-dev`, `autoload.psr-4`, `autoload-dev.psr-4` | 0 `composer.json` | gap 14 | none; new `support/php/composer/` |
| PHPUnit TestCase subclasses in test paths | 3 files | covered as ordinary classes/imports | `src/languages/php/link/link_nodes.blood`; `examples/php-test-groups/` |
| Public `test*` methods and docblock `@test` test entries | 4 `test-entry` facts in expected graph | covered | `src/languages/php/{annotations,link_nodes}.blood` |
| Docblock `@group` tags | 2 group facts from 5 source hits | covered | `src/languages/php/extract/annotations.blood`; `src/questions/show/show_groups.blood` |
| Impact listing public test entries through helpers | 1 example answer set | covered | `examples/php-test-groups/` |
| PHPUnit attributes `#[Test]`, `#[Group]` | 0 | gap 15 | no support folder; `src/languages/php/` |
| Data providers and dependencies (`@dataProvider`/`#[DataProvider]`, `@depends`/`#[Depends]`) | 0 | gap 16 | no support folder; `src/languages/php/` |
| `*Test.php` files outside a `tests/` folder recognized as test code | 0 | gap 17 | `src/core/files/files_ending.blood` |

## Ranked gaps

Every gap below has 0 hits in the offline fixtures; the rank is a planning order from breadth of
use and the gap size, not a measured real-repository frequency. Each task is 10-20 minutes.

1. **Laravel Eloquent relations.** Folder `support/php/laravel/`; code `src/languages/php/{model_calls,receiver_type}.blood`. Goal: a relation method returning `$this->hasMany(Post::class)` gives `Post` as the type of the relation call, so `$user->posts()->get()` links `READS posts`. Proof: add `User::posts()` and `$user->posts()->get()` in the Laravel example -> `UserReader.index -READS-> posts`; `Unknown::class`, a non-model class and `$user->posts` alone give no link.
2. **Laravel query builder.** Folder `support/php/laravel/{rules.yaml,library.yaml}`; reuse `src/languages/php/data/query_builder.blood`. Goal: `DB::table('users')` chains ending in a read/write method link the literal table. Proof: `DB::table('users')->where('active', 1)->get()` -> `READS users`; `...->update([...])` -> `WRITES users`; `DB::table($name)` and `Other::table('users')` give nothing; `User::where()->get()` stays an Eloquent read.
3. **Laravel container return types.** Folder `support/php/laravel/`; code `src/languages/php/types/receiver_type.blood`. Goal: `app(OrderService::class)->place()` and `resolve(OrderService::class)->place()` resolve the project service type. Proof: fixture call gives `CALLS OrderService.place`; `app($class)`, a variable class and an external class give no project link; typed parameters are unchanged.
4. **Laravel literal job/event dispatch.** Folder `support/php/laravel/`; code `src/languages/php/link/callables.blood`. Goal: `dispatch(new SendOrderJob($order))` gives `MAY_CALL` from the caller to `SendOrderJob.handle`; the same literal rule covers a project event listener's `handle` only when the listener is declared in a literal subscriber map. Proof: caller `-MAY_CALL-> SendOrderJob.handle`; `new SendOrderJob()` alone, `dispatch($job)` and a class without `handle` give nothing.
5. **Doctrine entity tables.** Folder new `support/php/doctrine/`; code `src/languages/php/link/class_notes.blood`. Goal: a class with `#[ORM\Entity]` or `@ORM\Entity` and literal `#[ORM\Table(name: 'shop_orders')]` / `@ORM\Table(name="shop_orders")` maps `MAPS_TO shop_orders`. Proof: attribute and annotation classes both map; `#[ORM\Table(name: "x")]` without Entity, an empty name and a non-Doctrine `Table` class give no table.
6. **Doctrine entity-manager calls.** Folder new `support/php/doctrine/{rules.yaml,library.yaml}`; code `src/languages/php/{model_calls,receiver_type}.blood`. Goal: `$em->find(Order::class, 1)` reads `shop_orders`, and `$em->remove($order)` / `$em->persist($newOrder)` write it. Proof: `find` -> `READS shop_orders`; `remove` and `persist` -> `WRITES shop_orders`; `flush()` alone and an unknown class/dynamic variable give no table link.
7. **Symfony routes.** Folder new `support/php/symfony/`; code `src/languages/php/{routing,routes}.blood`; add `config/routes.yaml` to PHP inputs. Goal: method `#[Route('/orders/{id}', methods: ['GET'])]` with optional class-level prefix, and literal YAML `path`/`methods`/`controller` entries, make endpoints with `IMPLEMENTS` to the controller method. Proof: class `#[Route('/orders')]` plus method `#[Route('/{id}', methods: ['GET'])]` -> `http:GET:/orders/{id}`; two methods give two endpoints; dynamic path, non-Route attribute and unknown controller give no guessed link; YAML route gives the same address.
8. **Symfony services YAML.** Folder new `support/php/symfony/`; code `src/languages/php/modules/services.blood`; add `services.yaml` to PHP inputs. Goal: literal `services:` entries with `class:` give the project class its service id fact, and literal `arguments: ['@other']` names a declared service dependency fact. Proof: `shop.order: class: App\OrderService` with `arguments: ['@shop.repo']` gives `OrderService` fact `service = shop.order` and dependency `shop.repo`; factory-only, alias-only and unknown classes give no guessed class; comments and strings give no fact.
9. **Drupal 8-10 storage read/write methods.** Folder `support/php/drupal/`; code `src/languages/php/data/table_facades.blood`. Goal: extend existing `getStorage('id')` handling from `load`/`save`/`delete` to `loadMultiple`, `loadByProperties`, `getQuery()->execute()` (reads) and `deleteMultiple` (writes). Proof: `article` storage calls give `READS articles` and `WRITES articles`; `create()` is not a write; unknown id, variable id and a lookalike static `getStorage` give nothing.
10. **Drupal 8-10 event subscriber maps.** Folder shared `support/php/symfony/` (also used by Drupal); code `src/languages/php/link/link_nodes_facts.blood`. Goal: an `EventSubscriberInterface` class whose `getSubscribedEvents()` returns a literal map records sorted `event = <class>` facts on its handler methods. Proof: `OrderPlaced::class => 'onOrderPlaced'` gives `event = OrderPlaced` on `onOrderPlaced`; array/priority forms work; dynamic event names and a same-named method on a non-subscriber class give no fact.
11. **Drupal 7 database API.** Folder `support/php/drupal/`; code `src/languages/php/data/table_facades.blood`. Goal: literal `db_query` SQL and `db_select` chains read tables; `db_insert`, `db_update`, `db_delete` chains write their literal table. Proof: `db_query("SELECT * FROM {shop_orders} ...")` -> `READS shop_orders`; `db_select('shop_orders', 'o')->fields('o')->execute()` -> `READS shop_orders`; `db_insert/update/delete` -> `WRITES shop_orders`; dynamic table/SQL and `SELECT 1` give nothing.
12. **Drupal 7 Form API callbacks.** Folder `support/php/drupal/`; code `src/languages/php/link/callables.blood`. Goal: literal `#submit`, `#validate`, `#element_validate` callable values and `#ajax['callback']` in `.module` / `.inc` arrays give `MAY_CALL` from the enclosing function to the named project function or method. Proof: `'#submit' => ['shop_order_submit']` -> `shop_order_form -MAY_CALL-> shop_order_submit`; `#validate` and a `Class::method` string work; dynamic callbacks, unknown functions and the same key in a non-module file give nothing.
13. **Drupal 7 theme registry and render arrays.** Folder `support/php/drupal/`; new `src/languages/php/theme_registry.blood`. Goal: literal `hook_theme()` keys give `theme = <name>` facts on the module, and a literal `#theme => 'shop_cart'` render array gives `MAY_CALL` to the project `theme_shop_cart` function when it exists. Proof: `shop_theme()` returns `['shop_cart' => []]` -> fact `theme = shop_cart`; render array in `shop_page()` -> `MAY_CALL theme_shop_cart`; dynamic names, missing functions and non-module files give nothing.
14. **Composer manifest and PSR-4 roots.** Folder new `support/php/composer/`; code new `src/languages/php/manifest.blood`; add `composer.json` to `rules/inputs.json`. Goal: `composer.json` gives sorted facts on its file node for package name, `require`, `require-dev`, `autoload.psr-4` and `autoload-dev.psr-4`. Proof: `show composer.json` prints `composer-package = acme/shop`, `composer-require = laravel/framework`, `psr-4 = App\:app/`; editing the file changes the facts on the next index; malformed JSON, wrong value types and missing keys give no guessed facts.
15. **PHPUnit attributes parity.** No support folder; code `src/languages/php/{annotations,link_nodes}.blood`; example `examples/php-test-groups/`. Goal: `#[Test]` and `#[Group('slow')]` on test methods/classes produce the same `test-entry=phpunit` and `attribute = group(slow)` facts as `@test` and `@group`. Proof: `#[Test] #[Group('slow')] public function itWorks()` in `tests/ShopTest.php` gives both facts; `private #[Test]` gives no test-entry; a class outside a test path gives no test-entry; string and comment lookalikes give nothing.
16. **PHPUnit data providers and dependencies.** No support folder; code `src/languages/php/{annotations,link_nodes}.blood`; example `examples/php-test-groups/`. Goal: literal `#[DataProvider('rows')]`/`@dataProvider rows` and `#[Depends('testInit')]`/`@depends testInit` on test methods give `MAY_CALL` from the test method to the project provider/test method. Proof: `testTotal` -> `MAY_CALL ShopTest.rows`; `testLater` -> `MAY_CALL ShopTest.testInit`; missing method, dynamic value and non-test class give no link.
17. **PHPUnit test file naming.** Folder `src/core/files/files_ending.blood`; example `examples/php-test-groups/`. Goal: PHP test detection also recognizes `*Test.php` and `*Tests.php` outside a `tests/` folder, so public test methods on a TestCase subclass there get `test-entry=phpunit`. Proof: `src/OrderTest.php` with `public function testTotal()` gives the test entry; `src/Contest.php` and a non-TestCase `*Test.php` class give none; helper and non-public methods stay out.

## Open

- The real-repository check remains open: no Laravel, Symfony/Doctrine, Drupal 8-10, Drupal 7, Composer or PHPUnit project is available offline. Re-count the forms above on public repositories before treating any frequency or rank as measured.
- Not in this first batch: Laravel events/jobs queues beyond literal dispatch, validation/policies and Blade templates; Doctrine DQL/query builder and repository generic types; Drupal 8-10 plugins beyond generic `attribute` facts, config schema and `_entity_form` routes; Drupal 7 variables, libraries and entity/field APIs; PHPUnit 10 suite XML, fixtures, `#[CoversClass]` and coverage tags. These need the same bounded count-and-proof pass in a later check.
