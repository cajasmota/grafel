# Check: Drupal 8–10 services, plugins, routes, entity hooks and event subscribers

Checked 2026-12-31. This is a bounded inventory for the Drupal 8–10 expansion in
`docs/plan/expansion.md`, not a full-repository measurement.

**Status: blocked, needs a public Drupal 8–10 corpus.** No Drupal 8–10 checkout is present
in the workspace corpora, so real-repository frequency is **unknown** and these fixture
counts cannot justify opening implementation tasks until a real repository is indexed.

**Evidence and limit.** No Drupal 8–10 checkout is present in the workspace corpora.
The only Drupal 8–10 tree available is the support fixture `support/php/drupal/example`
(36 PHP/module/inc files, one `.services.yml`, one `.routing.yml`, expected graph and
answers). All numbers below are counts from that fixture, read with the commands under
"Commands (every number)" and from `support/php/drupal/example/expected/graph.txt`.
Real-repository frequencies are **not measured**; zero in the fixture means absent from
that fixture, not absent from real Drupal sites. Re-measure these forms on a public
Drupal 8–10 project before using the numbers as implementation targets.

## Commands (every number)

```sh
. tools/env.sh
find support/php/drupal/example -type f \( -name '*.php' -o -name '*.module' -o -name '*.inc' \) | wc -l          # 36 PHP/module/inc files
grep -rhE '^function [A-Za-z0-9_]+' support/php/drupal/example --include='*.module' --include='*.inc' | wc -l       # 30 top-level module/inc functions
grep -cE '^  [A-Za-z0-9_.]+:$' support/php/drupal/example/sites/all/modules/custom/shop/shop.services.yml            # 5 service entries
grep -cE '^[A-Za-z0-9_.]+:$' support/php/drupal/example/sites/all/modules/custom/shop/shop.routing.yml              # 4 route entries
grep -c ' hook = ' support/php/drupal/example/expected/graph.txt                                                   # 7 hook facts
grep -E ' hook = (entity_|node_)' support/php/drupal/example/expected/graph.txt | wc -l                            # 2 entity-specific hook facts
grep -rhoE '#\[[A-Za-z_]+' support/php/drupal/example | sort | uniq -c                                             # 6 ContentEntityType grep hits (5 real attributes), 5 FieldType attributes
grep -c 'ContentEntityType' support/php/drupal/example/expected/graph.txt                                          # annotation/attribute and import mentions, read below
grep -c ' -MAPS_TO-> ' support/php/drupal/example/expected/graph.txt                                               # 5 entity table maps
grep -rnE 'EventSubscriberInterface|getSubscribedEvents|event_subscriber|AsEventListener' support/php/drupal/example | wc -l  # 0
```

Read by hand from the fixture sources: 7 `ContentEntityType` classes (5 with a non-empty
literal `base_table`, 1 empty, 1 missing), 5 `FieldType` fields on entities, 4 route
entries producing 5 endpoints and 4 handler links, 1 service id resolved to a project
class, 1 service call linked, 2 entity-specific hook facts and 0 event subscribers.

## Counts

Support for all five areas lives in `support/php/drupal/` (`rules.yaml`, `about.yaml`,
`example/`); the generated table is `rules/php/drupal.json` (never edited by hand). PHP
linking code lives in `src/languages/php/modules/services.blood`, `routing.blood`,
`modules.blood` and `table_facades.blood`.

### 1. Services YAML

Support folder: `support/php/drupal/` (`rules.yaml` ids `drupal-service`,
`drupal-service-call`; code `src/languages/php/modules/services.blood`).

| Form | Fixture frequency | Current coverage |
|---|---:|---|
| `services:` entry with `class: 'Drupal\\module\\Class'` matching a project class | 3 non-empty `class` entries; 1 resolved (`shop.cart` → `ShopCart`) | Covered: emits a `service` fact on the class; service id is usable by `\Drupal::service()` |
| `\Drupal::service('id')->method()` to a project class method | 1 resolved call; 1 unknown id stays outside | Covered: links call to the resolved class method |
| `factory:` entry with no `class:` | 1 | Not covered: no guessed class (correct); no factory target fact |
| Empty `class: ''` | 1 | Not covered: no fact (correct) |
| Unqualified `class: 'ShopCart'` (no namespace) | 1 | Not covered: not resolved; stays unresolved |
| `arguments: ['@service.id']`, service tags, `parent:`, `alias:`, `decorates:`, `calls:`, `autowire:` | 1 `arguments` example in the fixture; other keys 0 | Not covered: ignored by `services.blood` |
| Injected container calls (`$this->container->get('id')`, `\Drupal::getContainer()->get('id')`, `ContainerInjectionInterface::create()`) | 0 | Not covered |
| `\Drupal::service('id')` stored in a variable, then method called | 0 | Not covered |

### 2. Plugins and attributes

Support folder: `support/php/drupal/` (`rules.yaml` ids `drupal-content-entity`,
`drupal-field-type`). PHP attribute/docblock extraction is shared in
`src/languages/php/`; only these two annotation names have rules.

| Form | Fixture frequency | Current coverage |
|---|---:|---|
| `@ContentEntityType(...)` docblock or `#[ContentEntityType(...)]` class attribute with literal `base_table` | 7 classes; 5 non-empty table maps | Covered: class `MAPS_TO` table named by `base_table`; empty/missing gives no map |
| `@FieldType("type")` docblock or `#[FieldType("type")]` property attribute on a `ContentEntityType` class or `ContentEntityBase` child | 5 fields on entities | Covered: emits `field = name: type` on the entity |
| `@ConfigEntityType` / `#[ConfigEntityType]` (config entities: `config_prefix`, `id`, keys) | 0 | Not covered |
| Other plugin annotations/attributes: `@Block`, `@FieldFormatter`, `@FieldWidget`, `@QueueWorker`, `@Action`, `@Condition`, `@ViewsField`, etc. and `#[Plugin(...)]` | 0 | Not covered: plugin id/type/deriver facts not emitted |
| Non-entity class with `#[FieldType]` or a class property named `base_table` | 1 lookalike class (`PlainLookalike`) | Correctly ignored |

### 3. Routing YAML

Support folder: `support/php/drupal/` (`rules.yaml` id `drupal-route`; code
`src/languages/php/routes/routing.blood`).

| Form | Fixture frequency | Current coverage |
|---|---:|---|
| `path:` + `methods: [GET, POST]` (list) | 1 route → 2 endpoints | Covered: one endpoint per method |
| `path:` + `methods:` scalar | 0 | Covered by code (`route_verbs`) |
| `path:` with no `methods:` | 1 route → 1 GET endpoint | Covered: defaults to GET |
| `defaults._controller: 'Class::method'` | 2 routes | Covered: `IMPLEMENTS` link to project method; leading `\\` stripped |
| `defaults._form: 'Class'` | 1 route | Covered: `IMPLEMENTS` link to project form class |
| `_controller` pointing at a missing class/method | 1 route (`shop.missing`) | Covered as endpoint with no handler link (correct) |
| `_controller: 'service_id:method'` service controller syntax | 0 | Not covered: requires service-id resolution, currently stays unlinked |
| `_entity_form:`, `_entity_view:`, `_content:`, `_title_callback:` defaults | 0 | Not covered |
| `requirements:` (`_permission`, `_access`, `_role`, `_format`) and `options:` | 0 | Not covered: access facts/links not emitted |

### 4. Entity hooks

Support folder: `support/php/drupal/` (`rules.yaml` id `drupal-hook` with the canonical
hook suffix list; code `src/languages/php/modules/modules.blood`, `hook_dispatch.blood`).

| Form | Fixture frequency | Current coverage |
|---|---:|---|
| Top-level `<module>_<suffix>` function in `<module>.module` or module `.inc` where suffix is canonical (including `entity_insert`, `entity_presave`, `entity_save`, `entity_update`, `entity_delete`, `entity_view`, `entity_access`, `node_insert`, …) | 30 functions; 7 hook facts; 2 entity-specific (`shop_entity_insert`, `shop_node_insert`) | Covered: records `hook = <suffix>` fact on the function; non-module names and comments ignored |
| Literal `module_invoke_all('hook')` / `module_invoke()` / `user_module_invoke()` dispatch to hook implementations | 0 | Covered for Drupal 7 literal dispatch (`MAY_CALL`); Drupal 8–10 core dispatch is outside the project |
| OO hook classes with `#[Hook('entity_insert')]` methods (Drupal 10.3+) | 0 | Not covered |
| Per-entity-type dynamic suffix `<module>_<entity_type>_<hook>` for custom entity types (for example `mymodule_article_insert`) | 0 | Not covered: suffix table is fixed canonical list, so custom entity-type suffixes give no fact |
| Hooks in `.theme` or non-module files / `hook_update_N` install functions | 0 | Not covered (out of this entity-hook scope) |

### 5. Event subscribers

Support folder: `support/php/drupal/` (no rule for events today; no PHP linker path in
`src/languages/php/` reads `EventSubscriberInterface`).

| Form | Fixture frequency | Current coverage |
|---|---:|---|
| Class implementing `Symfony\Component\EventDispatcher\EventSubscriberInterface` with `public static function getSubscribedEvents()` returning `[EventClass::class => 'method']` or `[EventClass::class => ['method', priority]]` | 0 | Not covered: no subscriber fact, no links from handler methods to event classes/names |
| Service registration in `*.services.yml`: `tags: [{ name: event_subscriber }]` | 0 | Not covered: tags are ignored by `services.blood` |
| Multiple events per subscriber / multiple handlers per event | 0 | Not covered |
| `#[AsEventListener(...)]` attribute form (Symfony-style) | 0 | Not covered |
| Non-subscriber class that happens to define `getSubscribedEvents()` | 0 | Correctly ignored only because nothing is emitted; no positive rule exists yet |

## Ranked gaps

**Not ranked by frequency:** real use is unknown and fixture counts are not real
frequencies, so the candidates are listed in provisional order 1-5 only; re-rank them
after indexing a real Drupal 8–10 repository. Counts in parentheses are fixture counts.

1. **Event subscribers are completely missing (probe fixture: 0; real use unknown).**
   Goal: a project class implementing `EventSubscriberInterface` gets a subscriber fact
   and links from each `getSubscribedEvents()` handler method to the event class/name,
   with priority and multiple-event forms; a class that only mentions
   `getSubscribedEvents` or a dynamic event key gives no guessed link. Folders:
   `support/php/drupal/rules.yaml`, `support/php/drupal/example/`, and the PHP event
   extraction/linking path in `src/languages/php/` (shared with Symfony event
   subscribers when present). Bounded task candidate: **Drupal: event subscriber facts
   and event handler links**. Proof sketch: add a subscriber class with two events, one
   `[method, priority]` entry, one string event name, one dynamic event expression, and
   one non-subscriber lookalike to the Drupal example; assert the two event links with
   correct methods and no link for the lookalike; check the edit/fresh graph comparison.

2. **Services YAML only maps `class`; tags, arguments and aliases are ignored (fixture
   5 entries, 1 resolved class, 1 `arguments` sample).**
   Goal: emit facts for service tags (at least `event_subscriber`), `@service.id`
   arguments, `parent:`/`alias:` pointers and factory targets so later call/event rules
   can use them; a factory-only or alias entry without a project class still must not
   invent a class. Folders: `support/php/drupal/rules.yaml`, `support/php/drupal/example/`,
   `src/languages/php/modules/services.blood` and the YAML literal reader. Bounded task
   candidate: **Drupal: services YAML tags, arguments and aliases**. Proof sketch: add
   services with tags, `@service` arguments, alias and parent entries to
   `shop.services.yml`; assert one fact per tag/argument/pointer, assert unknown ids
   stay unresolved, and assert the existing one-class mapping is unchanged.

3. **Plugins and attributes beyond entities (fixture 0 for plugins, 7 entity classes,
   5 `FieldType` fields).**
   Goal: recognize `@ConfigEntityType`/`#[ConfigEntityType]` (config entity id and config
   prefix) and emit a generic plugin fact with plugin id/type from class annotations or
   attributes such as `Block`, `FieldFormatter`, `FieldWidget`, `QueueWorker`, `Action`,
   `Condition`; non-plugin attributes and non-literals give nothing. Folders:
   `support/php/drupal/rules.yaml`, `support/php/drupal/example/`, plus any needed PHP
   annotation/attribute fact key in `src/languages/php/`. Bounded task candidate:
   **Drupal: ConfigEntityType and generic plugin class facts**. Proof sketch: add one
   `@ConfigEntityType` docblock class, one `#[Block]` attribute class, one lookalike
   class with a `base_table` property and one attribute with a dynamic id; assert the
   config entity fact and plugin id facts, and assert no map or plugin fact for the
   lookalikes.

4. **Routing YAML controllers are only `Class::method` / `_form` (fixture 4 routes,
   5 endpoints, 4 handler links).**
   Goal: resolve `_controller: 'service.id:method'` through services YAML and handle
   `_entity_form`, `_entity_view`, `_content` and `_title_callback` with the same
   bounded resolution rule; missing classes/services stay unlinked, and unknown
   defaults are not guessed. Folders: `support/php/drupal/rules.yaml`,
   `support/php/drupal/example/`, `src/languages/php/routes/routing.blood` (uses the services
   map already built by `services.blood`). Bounded task candidate: **Drupal: routing
   YAML service controllers and entity form handlers**. Proof sketch: add a route with
   `_controller: 'shop.cart:add'`, one with `_entity_form`, one with an unknown service
   and one lookalike `path:` route without defaults; assert the two new
   `IMPLEMENTS` links and no guessed handler for the unknown service or lookalike.

5. **Entity hooks miss Drupal 8–10 OO hooks and per-entity-type suffix hooks (fixture
   2 entity hook facts out of 7 hook facts).**
   Goal: recognize `#[Hook('entity_insert')]` methods on Project hook classes (Drupal
   10.3+ OO hooks) and `<module>_<entity_type>_<canonical entity hook>` when the
   entity type is a known `ContentEntityType` id; unknown entity types and non-hook
   methods give no fact. Folders: `support/php/drupal/rules.yaml`,
   `support/php/drupal/example/`, `src/languages/php/modules/modules.blood` (and the PHP
   attribute reader). Bounded task candidate: **Drupal: `#[Hook]` attribute methods and
   entity-type-specific hook suffixes**. Proof sketch: add a class with `#[Hook]` on an
   entity hook method, a module function `<module>_<known_entity>_insert`, a function
   with an unknown entity type and a plain method named `insert`; assert exactly the
   two new hook facts and no lookalike fact.

Open: blocked on a public Drupal 8–10 repository; no checkout is present in the
workspace, so real forms and frequencies for all five areas are unmeasured. The fixture
counts and provisional candidates must be rechecked and ranked on one before opening
implementation tasks.
