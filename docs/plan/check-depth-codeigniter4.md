# Check: CodeIgniter 4 routes, controllers, models/query builder and migrations

Checked 2026-12-31. This is a bounded depth check, not a full CodeIgniter 4
project inventory. No representative CodeIgniter 4 application checkout is
available in this offline workspace. The only CodeIgniter source read here is
the repository's own support example: `support/php/codeigniter/example`
(29 PHP files, `app/Config/Routes.php` with 40 lines, generated
`expected/graph.txt` with 946 lines, 66 endpoints, 38 `IMPLEMENTS` links and 4
table nodes), `support/php/codeigniter/rules.yaml` (99 lines),
`support/php/codeigniter/library.yaml` (18 lines), `src/languages/php/routes/routes.blood`,
the PHP query-builder path, and the CodeIgniter sections of `docs/formats.md`.

**Counting limits.** Every frequency below is a count in that support example,
not a count in a real CodeIgniter 4 project. Forms with count `0` are real
CodeIgniter 4 API forms absent from the example; they are listed from the
framework's public API, not measured in a project. Project-wide frequency is
**not known**. A real-project checkout is required before a large implementation
wave; replace these fixture counts after indexing one. Some controller files in
the example are generic PHP resolver fixtures (`CoalesceCalls`, `FluentCalls`,
`TraitCalls`, etc.); they are not counted as CodeIgniter forms except where a
real route or model example uses them.

## Commands used

```sh
. tools/env.sh
E=support/php/codeigniter/example

find "$E" -name '*.php' | wc -l                                  # 29
wc -l < "$E/app/Config/Routes.php"                              # 40
wc -l < "$E/expected/graph.txt"                                 # 946
grep -c '^endpoint ' "$E/expected/graph.txt"                    # 66
grep -c -- '-IMPLEMENTS->' "$E/expected/graph.txt"              # 38
grep -c '^table ' "$E/expected/graph.txt"                       # 4
grep '^endpoint ' "$E/expected/graph.txt" |
  sed 's/.*\[\(.*\)\]/\1/' | sort | uniq -c                      # 54 codeigniter-resource, 12 codeigniter-route
grep -o '\$routes->[a-zA-Z]*' "$E/app/Config/Routes.php" |
  sort | uniq -c
#  1 add, 1 delete, 11 get, 1 patch, 2 post, 1 presenter, 1 put, 11 resource
grep -- '-READS->\|-WRITES->\|-MAPS_TO->' "$E/expected/graph.txt" |
  grep -E 'orders|photos|users|typed_orders'
# 3 model MAPS_TO, 2 model READS + 1 model WRITES,
# 2 query-builder READS + 3 query-builder WRITES
grep -nE 'table\(|->(get|insert|update|delete)\(' \
  "$E/app/Controllers/Orders.php"                                # 8 table calls
find "$E" -path '*/Migration*' -name '*.php' | wc -l             # 0
wc -l support/php/codeigniter/rules.yaml support/php/codeigniter/library.yaml
# 99 rules.yaml, 18 library.yaml
```

## Counts

### Routes

Fixture total: **66 endpoint nodes, 38 `IMPLEMENTS` links** (12 endpoints from
the five explicit route verbs, 54 endpoints from resource/presenter calls; 10
links from explicit routes, 28 from resource calls). Every fixture link matches
a source route handler; there are no wrong fixture links. Literal routes with a
known controller link; unknown controllers or methods keep the endpoint without
a link. Unknown/guarded call sites emit no endpoint.

#### Covered forms

| Form | Fixture count | Current coverage | Support folder |
|---|---:|---|---|
| `$routes->get/post/put/delete/patch(literal path, literal "Controller::method")` | 12 calls emitting (GET 7, POST 2, PUT 1, DELETE 1, PATCH 1) -> 12 endpoints, 10 `IMPLEMENTS` | Covered. Five verb rules; literal handler string; missing controller or method keeps endpoint without link | `support/php/codeigniter` (`rules.yaml`, `example/`) |
| Known placeholders `(:num)`, `(:any)`, `(:segment)`, `(:hash)` and positional `/$1` handler suffix | 7 calls emitting (4 `(:num)`, 1 each `(:any)`, `(:segment)`, `(:hash)`) -> 7 endpoints, 7 links; 1 `(:bogus)` call -> 0 endpoints | Covered. Normalizes known placeholders to `{id}`, `{path}`, `{segment}`, `{hash}`; strips leading/trailing slash; unknown placeholder rejected | `support/php/codeigniter` (`rules.yaml`, `example/`) |
| Literal path with unknown controller or method | 2 calls (`Missing::go`, `Users::nope`) -> 2 endpoints, 0 links | Covered guard. Endpoint kept, no guessed `IMPLEMENTS` | `support/php/codeigniter` (`example/`) |
| Guards: dynamic path, dynamic handler, wrong receiver, comment, string lookalike, calls outside `Routes.php` | 1 dynamic path, 1 dynamic handler, 1 wrong receiver, 1 comment, 1 string lookalike, 2 calls in `Other.php` -> 0 endpoints | Covered guards. Only `$routes` in `Routes.php` with literal path and handler makes an endpoint | `support/php/codeigniter` (`example/`) |
| `$routes->add($from, $to, ?array $options = null)` | 1 fixture call (`add('not-a-verb', ...)`) -> 0 endpoints | Missing. Treated as a non-verb guard; `add` is a real CodeIgniter route method | none (gap #1) |
| `$routes->resource` / `$routes->presenter(literal name, options)` | 13 resource/presenter calls total: 8 literal calls emit 54 endpoints, 28 links; 4 calls on `$routes` (1 dynamic name, 3 non-literal filters) and 1 wrong receiver emit 0 | Covered. Full resource/presenter actions, literal `only`/`except` filters, literal `controller` string or `Class::class`, default controller inference; dynamic name/filter guards | `support/php/codeigniter` (`rules.yaml`, `example/`) |
| Resource `controller` option dynamic or unknown | 1 dynamic option (`rctrl`) -> 8 endpoints, 0 links; default-inferred missing controllers (`ghosts`, `lookalike`) -> endpoints, 0 links; `items`/`zebras` `Class::class` -> 12 links | Covered guards. Non-literal controller keeps endpoints without handlers; unknown controller/method no link | `support/php/codeigniter` (`rules.yaml`, `example/`) |

#### Missing route forms

| Form | Fixture count | Current coverage | Support folder |
|---|---:|---|---|
| `$routes->add(literal path, handler)` | 1 (deliberate "not-a-verb" lookalike) | Missing (gap #1) | none |
| Route groups and path modifiers: `group`, `prefix`, `domain`, `subdomain`, `hostname`, `namespace`, `environment`, `filter`; nested closures | 0 | Missing (gap #2) | none |
| Route options/metadata: `name`, `filter`, `websafe`, `priority`, `translate`, `offset`, `placeholder`, `addPlaceholder`; group options | 0 | Missing (gap #2) | none |
| `$routes->view`, `redirect`, `permanentRedirect` | 0 | Missing (gap #3) | none |
| `$routes->match`, `any`, `options`, `head`, `cli`; explicit verb-array routes | 0 | Missing (gap #3) | none |
| Legacy auto-routing (`Config\Routing::$autoRoute` / improved auto-routing) | 0 | Missing (gap #4) | none |

### Controllers

The fixture has 21 PHP files under `app/Controllers/`, but most are generic
PHP resolver fixtures. Route-referenced project controller classes are `Users`,
`Files`, `Posts`, `Health`, `ItemController`, `Photos`, `Tags`, `Rctrl` and
`Zebra`; `Missing`, `Ghosts` and `Lookalike` are route targets with no project
class.

| Form | Fixture count | Current coverage | Support folder |
|---|---:|---|---|
| Controller class and public method extraction | 21 PHP files under `example/app/Controllers/`; 9 route-referenced existing controller classes | Generic PHP class/function extraction, not a CodeIgniter controller role or fact | none for CodeIgniter controller role; generic PHP in `src/languages/php/` |
| Route handler string `"Controller::method"` and `"Controller::method/$1"` linked by `IMPLEMENTS` | 10 explicit route links; 28 resource-derived links | Covered through the route rules and PHP linker | `support/php/codeigniter` (`rules.yaml`, `example/`) |
| `[$controller, "method"]` / `[Controller::class, "method"]` array handlers; invokable controller `__invoke` | 0 | Missing. Only handler strings are read | none (gap #5) |
| `BaseController` subclass, `initController(...)`, `$this->request`, `$this->response`; `$this->model(...)` helper | 0 | Missing as CodeIgniter controller conventions. Generic PHP resolves some typed calls but emits no controller/helper facts | none (gap #6) |
| `Config\Filters` aliases/globals/before/after and `filter` route option | 0 | Missing; no filter graph | none (gap #2 for route option, gap #6 for registry) |
| Legacy auto-routing controller lookup | 0 | Missing (gap #4) | none |

### Models and query builder

#### Models

| Form | Fixture count | Current coverage | Support folder |
|---|---:|---|---|
| Class extending `CodeIgniter\Model` with literal non-empty `$table` | 3 models mapped (`UserModel` -> `users`, `PhotoModel` and `LegacyPhotoModel` share `photos`) -> 3 `MAPS_TO`, 2 table nodes | Covered. Explicit `$table` required; shared table node by name | `support/php/codeigniter` (`rules.yaml`, `example/`) |
| Model guards: empty `$table`, missing `$table`, non-Model class with `$table` | 3 files (`EmptyModel`, `MissingModel`, `Fake`) -> 0 table nodes | Covered guard. No table and no class-name guess | `support/php/codeigniter` (`example/`) |
| Model reads `find`, `first`, `all` | 5 calls (4 in `readOne`, 1 static in `staticRead`) -> 2 `READS` links (one per caller/table/kind) | Covered. Model instance and static model calls; absent method in `MissingModel`/`Fake` guard | `support/php/codeigniter` (`rules.yaml`, `example/`) |
| Model writes `save`, `insert`, `update`, `delete` | 4 calls in `writeMany` -> 1 `WRITES` link | Covered. One link per caller/table/kind | `support/php/codeigniter` (`rules.yaml`, `example/`) |
| Model guards: unknown model, non-Model class, dynamic method/receiver, model without table | 8 calls (`Fake` 4, dynamic 2, `MissingModel` 1, `GhostModel` 1) -> 0 links | Covered guard. No guessed links | `support/php/codeigniter` (`example/`) |
| Model configuration properties and callbacks: `$primaryKey`, `$allowedFields`, `$returnType`, `$useTimestamps`, `$useSoftDeletes`, `$validationRules`, `$casts`, `$beforeInsert`/`$afterFind` etc. | 0 | Missing. Only `$table` is read | none (gap #7) |
| Other model read/write/helper methods: `paginate`, `findColumn`, `countAll`, `countAllResults`, `insertBatch`, `updateBatch`, `replace`, `withDeleted`, `onlyDeleted`, `builder`, chained `where(...)->findAll()` | 0 | Missing. Only `find,first,all` reads and `save,insert,update,delete` writes are listed | none (gap #8) |

#### Query builder

| Form | Fixture count | Current coverage | Support folder |
|---|---:|---|---|
| Connections: `db_connect()`, `Config\Database::connect()`, typed `CodeIgniter\Database\BaseConnection` (and listed MySQLi/Postgre/SQLite3 subtypes) | 6 recognized sites (4 `db_connect`, 1 `Config\Database::connect`, 1 typed parameter) + 2 guards (wrong receiver, unknown connection) | Covered. Connection rules and `library.yaml` connection types | `support/php/codeigniter` (`rules.yaml`, `library.yaml`, `example/`) |
| `->table(literal)->read/write` on a known connection | 8 table calls: 5 literal on known connection -> 5 links (2 `READS` on `orders`/`typed_orders`, 3 `WRITES` on `orders`), 2 table nodes (`orders`, `typed_orders`); 3 guarded (dynamic table, wrong receiver, unknown connection) -> 0 | Covered. Literal table, chain terminal read/write, intermediate `where` ignored, guards for non-connection/non-literal | `support/php/codeigniter` (`rules.yaml`, `library.yaml`, `example/`) |
| Other builder methods already named in rules: `getWhere`, `first`, `find`, `findAll`, `countAll`, `countAllResults` reads; `insertBatch`, `updateBatch`, `replace`, `upsert`, `truncate` writes | 0 in fixture | Rule table lists them as read/write terminals, but `library.yaml` only declares `get/insert/update/delete` on `BaseBuilder`; untested by the fixture | `support/php/codeigniter` (`rules.yaml`, `library.yaml`) |
| Connection receivers through typed property `$this->db`, model `builder()`, `service('database')` | 0 | Missing. Only local assigned connection call/new, typed parameter/local, and static call are known | none (gap #9) |
| Raw SQL `$db->query("SELECT ...")` / `query("INSERT ...")` and joined/subquery tables (`join`, `fromSubquery`) | 0 | Missing. Literal SQL strings in PHP calls produce no table links | none (gap #10) |

### Migrations

There are **0 migration PHP files** and 0 migration facts/links in the fixture.
Every migration form below is missing; `support/data/sql/` reads `.sql` scripts
only, not CodeIgniter PHP migrations.

| Form | Fixture count | Current coverage | Support folder |
|---|---:|---|---|
| `app/Database/Migrations/*.php` migration class extending `CodeIgniter\Database\Migration`, with `up()` and `down()` | 0 | Missing. Generic PHP would index the class/methods only | none (gap #11) |
| Forge table operations: `addField(...)`, `createTable(literal)`, `dropTable(literal)` | 0 | Missing; no table node or `CREATES`/write link from migrations | none (gap #11) |
| Forge schema operations: `addKey`, `addPrimaryKey`, `addUniqueKey`, `addForeignKey`, `dropColumn`, `modifyColumn`, `addColumn`, `renameTable` | 0 | Missing; no column/key/index/foreign-key facts | none (gap #12) |
| Raw SQL or query builder inside migration `up()`/`down()` | 0 | Missing (gap #10 if `$this->db->query()`, gap #11 for migration linkage) | none |
| Migration configuration/runner: `Config\Migrations` paths, `DatabaseMigrator` | 0 | Missing | none (gap #11) |

### Coverage totals in the fixture

| Area | Forms exercised in fixture | Forms covered in graph | Forms missing from graph | Observation |
|---|---:|---:|---:|---|
| Routes | 6 covered families (explicit verbs, placeholders, no-handler guard, lookalike guards, resources/presenters, dynamic-option guards) | 66 endpoints, 38 `IMPLEMENTS`, 12 explicit + 54 resource | `add` (1 lookalike), groups/prefixes/options, view/redirect, extra verbs, auto-routing (all 0) | All fixture route/handler links are correct; missing forms are outside fixture |
| Controllers | 2 (generic PHP class/method indexing, route handler links) | 9 route-referenced classes, 38 handler links | array/invokable handlers, BaseController/helpers, filters, auto-routing (0) | No CodeIgniter controller role or helper graph |
| Models | 4 covered families (table mapping, mapping guards, reads, writes + call guards) | 3 `MAPS_TO`, 2 table nodes, 2 `READS`, 1 `WRITES` | model config facts, extra methods/chains (0) | No model configuration beyond `$table` |
| Query builder | 3 covered families (connections, literal table chain, guards) | 5 links (2 `READS`, 3 `WRITES`), 2 table nodes | typed property/builder receivers, raw SQL/joins, untested terminal methods | Only literal table chains from known connections |
| Migrations | 0 | 0 | 5 form families (all 0) | Complete gap; no migration reader |

## Ranked gaps

**Ranking rule.** Observed missing fixture frequency comes first (`$routes->add`
appears once as a deliberate non-verb lookalike). All other missing forms have
fixture count 0, so their order is a small-task order by expected real-project
use and boundedness: existing route-reader extensions first, then model and
query-builder extensions, then migrations and the shared controller/filter
conventions. This is **not** a measured project ranking.

### 1. `$routes->add` literal GET route (fixture count: 1)

**Gap.** `$routes->add($from, $to, ?array $options = null)` is a CodeIgniter
route method that registers a GET route; the fixture's one call is deliberately
treated as a non-verb guard and makes no endpoint.

**Candidate (10-20 min).** Add a literal `add` route form to the CodeIgniter
rules/PHP route reader: literal path and handler, same GET endpoint, placeholder
and `IMPLEMENTS` resolution as `get`; route options stay out of scope (gap #2)
and a non-literal path or handler gives no guessed endpoint. Folders:
`support/php/codeigniter/rules.yaml`, the PHP route linker,
`support/php/codeigniter/example/` (update its expected graph after review).

**Proof sketch.** `$routes->add("legacy", "Users::index")` gives
`http:GET:/legacy` and `Users.index -IMPLEMENTS-> http:GET:/legacy`; a
dynamic path (`$path`) or handler gives nothing; existing five verb forms and
guards are byte-for-byte unchanged.

### 2. Route groups, prefixes and route metadata (fixture count: 0)

**Gap.** `$routes->group("admin", ["namespace" => ..., "filter" => ...], fn)`,
`prefix`, `domain`, `subdomain`, `hostname`, `namespace`, `environment` and
nested groups are not read, so grouped routes get no joined path and group
metadata is lost. `name`, `filter`, `websafe`, `priority`, `translate`,
`offset`, `placeholder` and `addPlaceholder` options are ignored too.

**Candidate (10-20 min).** Carry literal group prefixes and supported literal
path modifiers into nested route calls in `Routes.php`, joining outer-to-inner
and rejecting dynamic prefix parts without guessing. Record literal route
`name` and `filter` values as sorted endpoint facts if the existing endpoint
fact form can say it; otherwise leave metadata unrecorded rather than inventing
a field. Folders: `support/php/codeigniter/rules.yaml`, PHP route linker,
`support/php/codeigniter/example/`.

**Proof sketch.** `$routes->prefix("api")->group(function ($routes) {
$routes->get("users", "Users::index"); });` gives `http:GET:/api/users` with
`Users.index` linked; nested `group("admin", ...)` + `prefix("v1")` gives
`/admin/v1/...`; `$routes->get("me", ...)->name("me")` records name `me` and a
group `filter` records its literal alias, while dynamic `prefix($p)`/`name($n)`
give no guessed path/name; routes outside `Routes.php` and wrong receivers stay
ignored.

### 3. Route view, redirect and extra HTTP verbs (fixture count: 0)

**Gap.** `$routes->view(path, view)`, `redirect`/`permanentRedirect`,
`match([verbs], path, handler)`, `any`, `options`, `head` and `cli` are not
read; no endpoint is emitted for these declarations.

**Candidate (10-20 min).** Add literal rules/shapes: `view` gives a GET endpoint
with no handler link, `redirect`/`permanentRedirect` give a GET endpoint (keep
status as a fact only if an existing fact form says it), `options`/`head` give
their verb, `any` gives `ANY`, `match` makes one endpoint per literal verb
array entry with the same handler; dynamic path/verb array gives no guessed
endpoint. Folders: `support/php/codeigniter/rules.yaml`, PHP route linker,
`support/php/codeigniter/example/`.

**Proof sketch.** `$routes->view("about", "pages/about")` gives
`http:GET:/about` with no function link;
`$routes->match(["get", "post"], "items", "Items::save")` gives
`http:GET:/items` and `http:POST:/items`, both linked to `Items.save`;
`$routes->options("items", ...)` gives `http:OPTIONS:/items`; `any("ping", ...)`
gives `http:ANY:/ping`; a dynamic verb array gives no endpoint; existing five
verbs/resources unchanged.

### 4. Legacy auto-routing and routing configuration (fixture count: 0)

**Gap.** CodeIgniter's legacy auto-routing (`Config\Routing::$autoRoute` /
improved auto-routing) can serve controller methods by path convention; the
graph indexes controller classes but emits no auto-routed endpoints and does not
read routing config.

**Candidate (10-20 min).** Read a literal `Config\Routing` `$autoRoute` /
`$defaultNamespace` setting and emit auto-routed endpoints only for a small
literal controller/method set if the convention can be bounded; otherwise add a
fact that auto-routing is enabled without guessing endpoints. Folders:
`support/php/codeigniter/rules.yaml`, PHP route linker,
`support/php/codeigniter/example/`.

**Proof sketch.** A config with `$autoRoute = true` and controller
`App\Controllers\Blog` with `index()` records the auto-route fact and, for the
bounded first slice, `GET /blog` linked to `Blog.index`; `$autoRoute = false` or
a missing controller gives no guessed endpoint; explicit `Routes.php` endpoints
remain unchanged.

### 5. Controller array handlers and invokable controllers (fixture count: 0)

**Gap.** A route handler written as `[Controller::class, "method"]` or
`"Controller::method"` is covered, but an array handler `[Controller::class,
"method"]` and an invokable controller class `Handler::class` with `__invoke`
are not; only string handlers link controllers.

**Candidate (10-20 min).** Extend the PHP handler reader so a literal
`[Controller::class, "method"]` resolves exactly like `"Controller::method"`,
and a class-only handler links `__invoke` when present; unknown class/method
keeps the endpoint without a guessed link. Folders:
`support/php/codeigniter/rules.yaml`, PHP route linker,
`support/php/codeigniter/example/`.

**Proof sketch.** `$routes->get("health", [Health::class, "check"])` gives
`http:GET:/health` and `Health.check -IMPLEMENTS-> http:GET:/health`;
`class Ping { public function __invoke() {} }` with
`$routes->get("ping", Ping::class)` links `Ping.__invoke`; a class without
`__invoke`, a dynamic array and an unknown class give the endpoint with no
guessed link; existing string handlers and resources unchanged.

### 6. Controller base class, helper and filter registry (fixture count: 0)

**Gap.** `class Home extends BaseController` with `initController(...)`,
`$this->request`, `$this->response`, `$this->model(UserModel::class)` and
`Config\Filters` aliases/globals/before/after are not recognized as
CodeIgniter controller/filter forms; only generic PHP calls are indexed.

**Candidate (10-20 min).** Emit a small controller fact for classes extending
`BaseController` / defining `initController`, and resolve a literal
`$this->model(Model::class)` helper to the model class (and its table when
mapped); read a literal `Config\Filters` alias map into filter facts without
linking routes until route `filter` metadata exists. Folders:
`support/php/codeigniter/rules.yaml`, `support/php/codeigniter/library.yaml`,
PHP linker support, `support/php/codeigniter/example/`.

**Proof sketch.** `class Home extends BaseController { public function
index() { $this->model(UserModel::class)->findAll(); } }` yields a controller
fact on `Home` and a call/read link from `Home.index` to `UserModel` (or its
`users` table) without guessing; `initController` presence is recorded;
a non-`BaseController` class named `Home` gets no controller fact; a dynamic
`$this->model($name)` gives no model link; `Config\Filters` with literal
`"auth" => AuthFilter::class` records the alias and ignores dynamic entries.

### 7. Model configuration facts beyond `$table` (fixture count: 0)

**Gap.** Only `$table` is read from a model. `$primaryKey`, `$allowedFields`,
`$returnType`, `$useTimestamps`, `$useSoftDeletes`, `$validationRules`,
`$casts`, and callbacks (`$beforeInsert`, `$afterFind`, etc.) are invisible in
the graph.

**Candidate (10-20 min).** On a class extending `CodeIgniter\Model`, emit sorted
model facts for literal scalar/list properties and callback method names using
the existing class/table fact mechanism; ignore dynamic or non-literal values
and classes that do not extend the model base. Folders:
`support/php/codeigniter/rules.yaml`, existing PHP fact emission,
`support/php/codeigniter/example/`.

**Proof sketch.** A model with `$primaryKey = "id"`, `$allowedFields =
["name", "email"]`, `$useTimestamps = true` and `protected function
beforeInsert() {}` gets facts `primary-key = id`, `allowed-fields =
email,name`, `use-timestamps = true`, `callback = beforeInsert` on its model
class/table; an empty `$allowedFields` or dynamic expression gives no guessed
fact; `Fake` with `$table` but not extending Model gets nothing; existing
`MAPS_TO`/reads/writes unchanged.

### 8. Model remaining read/write methods and chains (fixture count: 0)

**Gap.** Model calls are limited to reads `find`, `first`, `all` and writes
`save`, `insert`, `update`, `delete`. Model helpers such as `paginate`,
`findColumn`, `countAll`, `countAllResults`, `insertBatch`, `updateBatch`,
`replace`, `withDeleted`, `onlyDeleted`, `builder`, and builder chains
`$model->where(...)->findAll()` emit no table link.

**Candidate (10-20 min).** Extend the existing model read/write method lists
(and allow recognized intermediate builder methods like `where`, `select`,
`join`, `orderBy`) so the terminal call links the model table; keep the guard
that unknown receivers/non-models/dynamic methods give no link. Folders:
`support/php/codeigniter/rules.yaml`, PHP query/model linker,
`support/php/codeigniter/example/`.

**Proof sketch.** `$m = new UserModel(); $m->paginate(10);` and
`$m->where("active", 1)->findAll();` each give a `READS users` link from the
caller; `$m->insertBatch($rows)` / `$m->replace($row)` give `WRITES users`;
a non-Model class or dynamic `$m->$method()` still gives no link; existing
fixture links stay identical.

### 9. Query builder receivers through typed properties and model builders (fixture count: 0)

**Gap.** A query builder is known only from a local connection call/new, a
typed parameter/local, or a static connect call. `$this->db->table("orders")`,
`$model->builder()->table("orders")`, a typed connection property
`CodeIgniter\Database\BaseConnection $db` and `service("database")` produce no
table link.

**Candidate (10-20 min).** Resolve literal property receiver types (from
declared property type or constructor assignment) and `$model->builder()` to a
known connection/builder, then feed the existing `table()->read/write` chain;
untyped properties, external classes and dynamic service names give no guessed
table. Folders: `support/php/codeigniter/rules.yaml`,
`support/php/codeigniter/library.yaml`, PHP query linker,
`support/php/codeigniter/example/`.

**Proof sketch.** `class A { protected BaseConnection $db; function run() {
$this->db->table("orders")->get(); } }` gives `READS orders`; a model method
using `$this->builder()->table("orders")->update($row)` gives `WRITES orders`;
an untyped `$this->db` or `service($name)` gives no table link; existing
`db_connect()` / `Database::connect()` links unchanged.

### 10. Raw SQL and joined table references in query calls (fixture count: 0)

**Gap.** `$db->query("SELECT ...")`, `$db->query("INSERT ...")`, and secondary
table arguments such as `->join("orders", ...)` or `fromSubquery(...)` are not
read; only the primary `table(literal)` argument becomes a table link.

**Candidate (10-20 min).** Route literal SQL string arguments of
`$db->query(...)` through the existing SQL table-use parser
(`src/documents/sql/`) and emit the same table `READS`/`WRITES` links; read a
literal table argument in `join(...)` on a builder chain as a secondary read.
Dynamic/interpolated strings, non-connection receivers and lookalike strings
give no table. Folders: `support/php/codeigniter/rules.yaml`,
`src/languages/php/` query linker (reuse SQL parser), example.

**Proof sketch.** `$db->query("SELECT * FROM orders JOIN users ON ...")` gives
`READS orders` and `READS users` from the caller;
`$db->query("INSERT INTO orders ...")` gives `WRITES orders`;
`$db->table("items")->join("orders", "orders.id = items.order_id")->get()`
gives `READS items` and `READS orders`; `$db->query($sql)` and `"SELECT ..."`
inside a non-query call give nothing; existing query-builder fixture links
unchanged.

### 11. Migration classes and Forge create/drop tables (fixture count: 0)

**Gap.** CodeIgniter PHP migrations under `app/Database/Migrations/` are not
read. A class extending `CodeIgniter\Database\Migration` with `up()`/`down()` and Forge
`createTable("users")` / `dropTable("users")` contributes no table node or
migration link.

**Candidate (10-20 min).** Read migration files by path and base class, and
emit an existing table node plus `CREATES` link from the migration class/file
for literal `$this->forge->createTable("name")` calls in `up()`; ignore `down()`
for creation and never delete or guess a table from dynamic names. Add
migration path/config facts only when literal. Folders:
`support/php/codeigniter/rules.yaml`, `src/languages/php/` migration reader,
`support/php/codeigniter/example/`.

**Proof sketch.** `class CreateUsers extends Migration { public function up() {
$this->forge->addField(["id" => ["type" => "INT"]]);
$this->forge->createTable("users"); } public function down() {
$this->forge->dropTable("users"); } }` gives table `users` with a `CREATES`
link from the migration and no link from `down()`; two migrations creating one
table share the table node; `createTable($name)`, a non-migration class with
`$this->forge`, and a create in a comment give nothing; model `MAPS_TO users`
and query-builder links to `users` stay.

### 12. Migration columns, keys, indexes and foreign keys (fixture count: 0)

**Gap.** Even with migration table creation, Forge schema calls `addField`,
`addKey`, `addPrimaryKey`, `addUniqueKey`, `addForeignKey`, `dropColumn`,
`modifyColumn`, `addColumn` and `renameTable` produce no column/key/index/
foreign-key facts, so table shape cannot be queried.

**Candidate (10-20 min).** After gap #11, emit sorted table facts from a
literal `addField([...])` array (`column name:type,constraint,...`), literal
`addPrimaryKey`/`addKey`/`addUniqueKey`, and a bounded `addForeignKey`
(target table) fact; ignore dynamic arrays/names and `drop`/alter operations in
the first slice. Folders: `support/php/codeigniter/rules.yaml`,
`src/languages/php/` migration reader, example.

**Proof sketch.** A migration `up()` with
`$this->forge->addField(["id" => ["type" => "INT", "auto_increment" => true],
"email" => ["type" => "VARCHAR", "constraint" => 120]]);
$this->forge->addKey("id", true); $this->forge->createTable("users");` gives
table `users` facts for columns `id`, `email` and primary key `id`; a dynamic
field array or missing `addField` gives no guessed column; a non-migration
`addField` call gives nothing; existing table links unchanged.

## Open

- No representative CodeIgniter 4 project was available in the workspace, so
  all frequencies are fixture counts. A real-project check must replace the
  zero counts and confirm form frequency before implementation is called
  complete; the commands above can be rerun on a checkout.
- Forms outside this bounded check: views/templates, validation and rules,
  entities and casts runtime behavior, model events beyond callback names,
  seeders, database testing, queue/events, and full migration rollback state.
  Migration column/index support is split into a follow-up gap #12; broad
  auto-routing is deliberately bounded in gap #4.
- The support example already has 66 endpoints, 38 `IMPLEMENTS`, 3 model
  `MAPS_TO`, 2 model `READS`, 1 model `WRITES`, and 5 query-builder links with
  no wrong fixture link. No program, support rule or example was changed by
  this check.
