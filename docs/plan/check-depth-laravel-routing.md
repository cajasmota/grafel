# Check on Laravel: routes, middleware, container, facades and service providers

Checked 2026-12-31. This is a bounded depth check, not a full Laravel project
inventory. No representative Laravel application checkout is available in the
workspace and network access is off. The only Laravel source read here is the
repository's own support example: `support/php/laravel/example` (28 PHP files,
`routes/web.php` with 49 lines), its generated `example/expected/graph.txt`
(1019 lines, 40 endpoints, 30 `IMPLEMENTS` links), `support/php/laravel/rules.yaml`
(105 lines, 7 route rules and 4 Eloquent rules), `src/languages/php/routes/routes.blood`,
and `docs/formats.md` (PHP route section).

**Counting limits.** Every frequency below is a count in that support example,
not a count in a real Laravel project. Forms with count `0` are real Laravel API
forms that do not occur in the example; they are listed from the framework's
public API, not measured in a project. Project-wide frequency is **not known**.
Before a large implementation wave, run the same commands against a real Laravel
checkout and replace these fixture counts with project counts. Whether a Laravel
checkout exists outside this folder was not tried.

## Commands used

```sh
. tools/env.sh
E=support/php/laravel/example
find "$E" -name '*.php' | wc -l                         # 28
wc -l < "$E/routes/web.php"                             # 49
grep -c '^endpoint ' "$E/expected/graph.txt"            # 40
grep -c -- '-IMPLEMENTS->' "$E/expected/graph.txt"      # 30
grep -o 'Route::[a-zA-Z]*' "$E/routes/web.php" | sort | uniq -c
#  2 apiResource, 2 delete, 8 get, 3 group, 1 middleware,
#  2 patch, 2 post, 3 prefix, 1 put, 5 resource
grep -cE 'Route::(prefix|middleware|group)|->group\(' "$E/routes/web.php"  # 7
grep -cE 'Route::(get|post|put|delete|patch)\("[^"]*"' "$E/routes/web.php" # 14
grep -cE 'Route::(get|post|put|delete|patch)\(\$' "$E/routes/web.php"      # 1
grep -cE 'Route::(resource|apiResource)\("' "$E/routes/web.php"            # 6
grep -cE 'Route::(resource|apiResource)\(\$' "$E/routes/web.php"           # 1
grep -o 'middleware' "$E/routes/web.php" | wc -l        # 3
grep -o 'prefix' "$E/routes/web.php" | wc -l            # 6 (5 literal, 1 dynamic)
grep -rh 'use Illuminate.Support.Facades' "$E" --include='*.php' | wc -l     # 1 (Route)
grep -rnE 'extends[[:space:]]+ServiceProvider|getFacadeAccessor|->bind\(|->singleton\(|->scoped\(|->instance\(|App::make|\bapp\(|function handle\(' \
  "$E" --include='*.php' | wc -l                        # 0
```

## Counts

### Routes

Fixture total: **40 endpoint nodes, 30 `IMPLEMENTS` links**. All 40 endpoints
and 30 links in the expected graph match the source route calls and controller
methods; there are no wrong fixture links. The 30 links are 11 from explicit
route calls and 19 from resource calls.

| Form | Fixture count | Current coverage | Support folder |
|---|---:|---|---|
| `Route::get/post/put/delete/patch(literal, handler)` | 14 calls (get 8, post 2, put 1, delete 2, patch 2) -> 14 endpoints, 11 `IMPLEMENTS` | Covered. 5 verb rules; `"Controller@method"` and `[Controller::class, "method"]` handlers; missing controller or method still gives the endpoint with no link; unknown namespace/class does not guess | `support/php/laravel` (`rules.yaml`, `example/`) |
| Dynamic path / dynamic handler | 1 dynamic path call -> 0 endpoints; 1 literal path with dynamic handler -> endpoint, no `IMPLEMENTS` | Covered guards. A dynamic path gives no endpoint; a dynamic handler keeps the endpoint without a link | `support/php/laravel` |
| `Route::resource` / `Route::apiResource(literal, controller)` | 7 calls (5 `resource`, 2 `apiResource`): 6 literal calls emit 27 endpoints, 26 new nodes (GET `/missing` overlaps the explicit route), 19 `IMPLEMENTS`; 1 dynamic path gives 0 | Covered. Full resource actions, `apiResource` 5 actions, `only`, `except`, `parameters` and the third options array; 4 resource calls exercise restrictions/parameters; unknown controller keeps endpoints without links | `support/php/laravel` |
| `Route::prefix(...)->group(...)`, `Route::middleware(...)->prefix(...)->group(...)`, `Route::group([...], fn)`, nested groups | 7 group sites (4 chained `->group`, 3 static `Route::group`); 5 literal prefix parts plus 1 dynamic prefix; 2 group `name` options | Covered for paths. Literal `prefix` calls and array `prefix` options join outer to inner; name and middleware options add no path; dynamic prefix adds no prefix (endpoint `/from-variable` is emitted without prefix) | `support/php/laravel` (behavior in `src/languages/php/routes/routes.blood`) |
| Group `name` / middleware options | 2 `name` options and 2 group middleware options plus 1 chained group middleware (see Middleware) | Path only: options are ignored. Route names are not emitted as metadata | `support/php/laravel` for path; none for metadata |
| `Route::match([...], path, handler)` and `Route::any(path, handler)` | 0 | Missing | none |
| `Route::controller(Controller::class)->group(...)` | 0 | Missing | none |
| Invokable controller handler `Route::get(path, Handler::class)` with `__invoke` | 0 | Missing | none |
| Closure handler `Route::get(path, fn() => ...)` | 0 | Missing | none |
| `Route::view`, `Route::redirect`, `Route::fallback`, `Route::domain` | 0 | Missing | none |
| `routes/api.php` implicit `/api` prefix; route loading through `bootstrap/app.php` `withRouting(...)` or `RouteServiceProvider::loadRoutesFrom` | 0 | Missing. Route-file path is not used to add Laravel's implicit prefix | none |
| Single-route `->name(...)`, `->middleware(...)`, `->withoutMiddleware(...)` chains | 0 | Missing as route metadata; a chain on a group only contributes `prefix` today | none |

### Middleware

Genuine middleware code in the fixture: **0** classes with `handle($request,
Closure $next)` and 0 middleware registration entries. Only middleware
*attachment* appears, 3 times, and it is currently visible only by not changing
route paths.

| Form | Fixture count | Current coverage | Support folder |
|---|---:|---|---|
| Group middleware attachment: `Route::middleware("auth")->prefix(...)->group(...)` and group option `"middleware" => "auth"` / `"web"` | 3 declarations (1 chained group, 2 group options) | Path-only: middleware is ignored and no fact, node or link records it | `support/php/laravel` (path); none for middleware |
| Single-route `->middleware("auth")`, `->middleware(["web", "auth"])`, `->withoutMiddleware(...)` | 0 | Missing | none |
| Middleware parameters such as `auth:api`, `throttle:60,1`, `role:admin` | 0 | Missing | none |
| Middleware class `class X { public function handle($request, Closure $next) { return $next($request); } }` | 0 | Missing | none |
| Middleware registration: `app/Http/Kernel.php` `$middleware`, `$middlewareGroups`, `$routeMiddleware`; Laravel 11+ `bootstrap/app.php` `withMiddleware(...)` aliases/groups | 0 | Missing | none |

### Service container

| Form | Fixture count | Current coverage | Support folder |
|---|---:|---|---|
| Typed constructor / property / promoted-property injection to a **project** class (`PropertyCalls`: `callTyped`, `callPromoted`, `callNullable` -> `UserRepository.save`) | 3 resolved calls | Covered as generic PHP type resolution, not as Laravel container binding resolution | none (generic PHP: `src/languages/php/`) |
| `app(Service::class)`, `app()->make(...)`, `App::make(...)`, `Container::getInstance()` | 0 | Missing | none |
| Binding calls `bind`, `singleton`, `scoped`, `instance`, `alias`, `tag`, `extend` on `app()` or `$this->app` | 0 | Missing | none |
| Contextual binding `when(...)->needs(...)->give(...)`; closure factory bindings; resolving an interface to a project class | 0 | Missing | none |

The PHP language already has a Drupal-specific service YAML resolver
(`src/languages/php/modules/services.blood`, `support/php/drupal/rules.yaml`:
`service-yaml`, `service-call`). It is not configured for Laravel and does not
read Laravel provider bindings.

### Facades

| Form | Fixture count | Current coverage | Support folder |
|---|---:|---|---|
| `Illuminate\Support\Facades\Route` | 1 import; 29 `Route::` calls (15 verb calls, 7 resource calls, 3 `Route::group`, 3 `Route::prefix`, 1 `Route::middleware`) | Covered only for route extraction. The rules name this exact type; route handling is in the 7 route rules and `src/languages/php/routes/routes.blood` | `support/php/laravel` |
| Other framework facades (`DB`, `Auth`, `Cache`, `Storage`, `Log`, `Event`, `Queue`, `Config`, `Gate`, `View`, `Mail`, `Http`, `Session`, `Validator`, `Notification`, etc.) | 0 | Missing. No facade table; calls are not mapped to a service or project target | none |
| Custom facade `class X extends Illuminate\Support\Facades\Facade` with literal `getFacadeAccessor()` | 0 | Missing | none |
| Facade accessor -> container binding -> project class/method resolution | 0 | Missing; depends on container binding support | none |

### Service providers

The `*Provider*` classes in `example/app/Services/` (`MethodReturnCalls.php`,
`FunctionPropCalls.php`: `ProviderBase`, `ProviderChild`, `Holder`) are generic PHP resolver fixtures, not Laravel service
providers. Genuine Laravel provider forms in the fixture: **0**.

| Form | Fixture count | Current coverage | Support folder |
|---|---:|---|---|
| `class AppServiceProvider extends ServiceProvider` with `register()` and `boot()` | 0 | Missing | none |
| Binding/registration calls in a provider: `$this->app->bind(...)`, `singleton`, `scoped`, `instance`, `alias`, `tag` | 0 | Missing | none |
| Provider helpers: `loadRoutesFrom`, `loadMigrationsFrom`, `loadViewsFrom`, `loadTranslationsFrom`, `mergeConfigFrom`, `publishes` | 0 | Missing | none |
| Provider discovery: `bootstrap/providers.php` (Laravel 11+), `config/app.php` `providers`, package `extra.laravel.providers` in `composer.json` | 0 | Missing | none |

### Coverage totals in the fixture

| Area | Forms exercised in fixture | Forms covered in graph | Forms missing from graph | Observation |
|---|---:|---:|---:|---|
| Routes | 4 covered form families (explicit verbs, resources, groups/prefixes, dynamic-path guard) | 40 endpoints, 30 `IMPLEMENTS` | 7 zero-count form families | All fixture routes resolve; missing forms are outside fixture |
| Middleware | 1 (attachment) | 0 entities (path ignored) | 1 observed form family + 4 zero-count families | 3 declarations have no representation |
| Service container | 1 (typed PHP property injection) | 3 project calls via generic PHP | 3 zero-count binding families | No Laravel container resolution |
| Facades | 1 (`Route`) | Route calls extracted | 2 zero-count families (other facades, custom facade) | No facade accessor map |
| Service providers | 0 | 0 | 4 zero-count families | No provider support |

## Ranked gaps

**Ranking rule.** Observed missing fixture frequency comes first (middleware
attachment has 3 hits; group `name` route metadata has 2). All other missing forms have fixture count 0, so their
order is a small-task order: first the independent route forms that extend the
existing PHP route reader, then the shared container/provider/facade backbone in
dependency order. This is **not** a measured project ranking; replace it after
counting a real Laravel checkout.

### 1. Middleware attachment facts on endpoints (fixture count: 3)

**Gap.** Literal middleware on `Route::middleware(...)` groups and group option
`"middleware" => ...` is ignored; no endpoint says which middleware wraps it.
Single-route `->middleware(...)` is also ignored.

**Candidate (10-20 min).** Record literal middleware names on each endpoint node
as sorted endpoint facts (existing endpoint fact mechanism; no new link kind).
Folders: `support/php/laravel/rules.yaml`, `src/languages/php/routes/routes.blood`,
`support/php/laravel/example/`.

**Proof sketch.** Example route `Route::get("/me", "UserController@show")->middleware("auth")`
and group `Route::group(["middleware" => ["web", "auth"]], fn)` produce endpoint
`http:GET:/me` with fact `middleware = auth` and a grouped endpoint with
`middleware = auth,web`. Dynamic middleware expression or unknown alias stays as
written or unrecorded (no guessed class). Existing paths and `IMPLEMENTS` links
are unchanged. A route without middleware has no fact. `python3 tools/examples.py`
and `$BLOOD check` pass; inspect the new expected lines.

### 2. Group route-name metadata on endpoints (fixture count: 2)

**Gap.** Group `name` options (`"name" => "admin."`) and single-route `->name(...)`
chains are ignored. Routes get paths but no route name, so later lookups cannot
use the named route.

**Candidate (10-20 min).** Record literal group `name` options and literal
`->name(...)` chains on each endpoint as a sorted endpoint fact, joining nested
group prefixes in outer-to-inner order. Folders: `support/php/laravel/rules.yaml`,
`src/languages/php/routes/routes.blood`, `support/php/laravel/example/`.

**Proof sketch.** Existing `routes/web.php:36,43` group `name` options produce
endpoint facts such as `route-name = ...`; a literal single-route `->name("orders.show")`
produces that name; dynamic names stay unrecorded (no guessed name); existing
paths and `IMPLEMENTS` links unchanged; `python3 tools/examples.py`.

### 3. Middleware class and alias registry (fixture count: 0)

**Gap.** Middleware class methods `handle($request, Closure $next)` and alias
definitions in `app/Http/Kernel.php` or `bootstrap/app.php` `withMiddleware(...)`
are not read. A literal alias such as `auth` cannot be tied to a project class.

**Candidate (10-20 min).** Resolve project middleware aliases and class names
from the literal `routeMiddleware`/`withMiddleware` alias map to the class's
`handle` function, using an index/fact and linking only when the class and
`handle` exist. Folders: `support/php/laravel/rules.yaml`,
`src/languages/php/routes/routes.blood` (or a small provider/config reader),
`support/php/laravel/example/`.

**Proof sketch.** Add `class AuthMiddleware { public function handle($request,
Closure $next) { return $next($request); } }`, alias `auth =>
AuthMiddleware::class`, and a route with `middleware("auth")`. Expected: the
endpoint's `auth` fact resolves to `AuthMiddleware.handle`; an alias with no
class or a class without `handle` stays unresolved; `$next($request)` is not a
middleware call; route paths and `IMPLEMENTS` stay unchanged.

### 4. `Route::match` and `Route::any` (fixture count: 0)

**Gap.** Multi-verb route calls emit no endpoints.

**Candidate (10-20 min).** Add `match` and `any` route rules/shape to the PHP
route reader: literal verb array makes one endpoint per listed verb with the
same handler; `any` makes `ANY`. Folders: `support/php/laravel/rules.yaml`,
`src/languages/php/routes/routes.blood`, `support/php/laravel/example/`.

**Proof sketch.** `Route::match(["get", "post"], "/items", [ItemController::class,
"store"])` gives `http:GET:/items` and `http:POST:/items`, both
`IMPLEMENTS`-linked from `ItemController.store`; `Route::any("/ping", "PingController@ping")`
gives `http:ANY:/ping`; unknown verb string in the array gives no guessed
endpoint; dynamic verb array gives no endpoint; `get`/`post`/resources unchanged.

### 5. `routes/api.php` implicit `/api` prefix and route loading (fixture count: 0)

**Gap.** A route in `routes/api.php` currently gets no `/api` prefix because the
reader only joins explicit `prefix` calls/options. Routes registered through
`bootstrap/app.php` `withRouting(...)` or `RouteServiceProvider::loadRoutesFrom`
are not discovered by file convention.

**Candidate (10-20 min).** Join `/api` for routes in a path ending exactly
`routes/api.php`; ignore `console.php` and `channels.php` for HTTP endpoints; do
not guess a path for a dynamic `withRouting` argument. Folders:
`src/languages/php/routes/routes.blood`, `support/php/laravel/example/routes/api.php`,
`docs/formats.md`.

**Proof sketch.** `routes/api.php` with `Route::get("/users", ...)` gives
`http:GET:/api/users` and `IMPLEMENTS`; the same path in `routes/web.php` gives
`http:GET:/users`; `Route::prefix("v2")->group(...)` inside `api.php` gives
`http:GET:/api/v2/users`; a dynamic prefix adds none; no duplicate endpoint for
the same file/path/verb.

### 6. Invokable controller route handler (fixture count: 0)

**Gap.** `Route::get("/health", HealthController::class)` with a class handler
instead of `"Controller@method"` or `[Controller::class, "method"]` gives no
`IMPLEMENTS` link to `__invoke`.

**Candidate (10-20 min).** In the PHP route handler resolution, a class-only
handler resolves to the class's `__invoke` method when present; otherwise keep
the endpoint with no link. Folders: `src/languages/php/routes/routes.blood`,
`support/php/laravel/example/`.

**Proof sketch.** `class HealthController { public function __invoke() {} }` and
`Route::get("/health", HealthController::class)` produce endpoint
`http:GET:/health` and `HealthController.__invoke -IMPLEMENTS-> http:GET:/health`.
A class without `__invoke`, an unknown class and a dynamic handler give the
endpoint without a guessed link; `"Controller@method"` and array handlers stay
unchanged.

### 7. `Route::controller(...)->group(...)` (fixture count: 0)

**Gap.** Controller route groups name the controller once and routes give only
the method string; those method strings do not resolve to controller functions.

**Candidate (10-20 min).** Carry a literal controller class from
`Route::controller(Controller::class)->group(fn)` into nested route calls so a
literal method name handler resolves to that class method, joining any prefixes.
Folders: `src/languages/php/routes/routes.blood`, `support/php/laravel/example/`.

**Proof sketch.** `Route::controller(UserController::class)->group(function () {
Route::get("/users", "index"); });` gives `http:GET:/users` and
`UserController.index -IMPLEMENTS-> http:GET:/users`; with an enclosing
`prefix("api")`, the address is `/api/users`; a dynamic controller, unknown
method or nested controller group with an unknown class gives no guessed link;
existing `"Controller@method"` and array handlers unchanged.

### 8. Closure route handlers (fixture count: 0)

**Gap.** `Route::get("/health", fn() => ...)` already creates the endpoint, but
creates no handler function or `IMPLEMENTS` link for the closure.

**Candidate (10-20 min).** Give a literal-path closure route one deterministic
handler function node named after verb and full address, and `IMPLEMENTS` it,
following the existing minimal-handler convention if one exists; otherwise keep
the endpoint without a function until that convention is chosen. Folders:
`src/languages/php/routes/routes.blood`, `support/php/laravel/example/`.

**Proof sketch.** `Route::get("/health", fn() => response()->json([]));` gives
endpoint `http:GET:/health` and one handler function with an `IMPLEMENTS` link;
the same closure inside `prefix("api")->group` uses `/api/health`; two closures
at the same path and verb remain one endpoint and one deterministic function; a
dynamic path still gives no endpoint and no function; named handlers unchanged.

### 9. Service provider bindings (fixture count: 0)

**Gap.** `class AppServiceProvider extends ServiceProvider { public function
register() { $this->app->bind(Mailer::class, SmtpMailer::class); } }` is not
read; no mapping exists from interface to implementation.

**Candidate (10-20 min).** Read literal provider binding calls in
`register()`/`boot()` (`bind`, `singleton`, `scoped`, `instance`, aliases) and
record the interface -> concrete-class mapping on project classes; ignore
dynamic values and framework classes. Folders: `support/php/laravel/rules.yaml`,
`src/languages/php/` (small provider reader), `support/php/laravel/example/`.

**Proof sketch.** Add `interface Mailer`, `class SmtpMailer implements Mailer`,
and a provider binding `Mailer::class => SmtpMailer::class`. Expected: the
mapping fact names `Mailer -> SmtpMailer`; a provider binding with a variable
or unknown class gives no mapping; plain classes that do not extend
`ServiceProvider` are not providers; existing PHP links and examples unchanged.

### 10. Service container call resolution (fixture count: 0)

**Gap.** `app(Mailer::class)->send()`, `App::make("mailer")`,
`app()->make(...)`, `Container::getInstance()->make(...)` do not resolve through
the provider binding to the project concrete class; contextual `when()->needs()->give()`
is also absent.

**Candidate (10-20 min).** Resolve a literal `app(Interface::class)` /
`App::make(...)` / `app()->make(...)` through the provider mapping from task 9;
when it maps to a project class, link the call to that class's method; when the
argument is unknown or unbound, keep it unresolved. Folders:
`src/languages/php/` call resolution, `support/php/laravel/rules.yaml`,
`support/php/laravel/example/`.

**Proof sketch.** With the binding from task 9, `$mailer = app(Mailer::class);
$mailer->send();` gives a `CALLS` link from the calling method to
`SmtpMailer.send`; `App::make(Mailer::class)->send()` does too; an unbound
interface, dynamic string, string alias with no mapping and a framework-only
class give no guessed link; existing typed constructor/property resolution
(`PropertyCalls`) unchanged.

### 11. Custom facade accessor resolution (fixture count: 0)

**Gap.** A project facade `class Cache extends Facade { protected static function
getFacadeAccessor() { return "cache"; } }` is not recognized, so
`Cache::get("key")` has no target. Other Laravel facades (`DB`, `Auth`, etc.)
have no table or binding lookup either.

**Candidate (10-20 min).** Read a literal `getFacadeAccessor()` on classes
extending `Illuminate\Support\Facades\Facade` and map that alias through the
provider binding from task 9; resolve static facade calls to the mapped project
class method when known. Folders: `support/php/laravel/rules.yaml`,
`src/languages/php/` facade reader, `support/php/laravel/example/`.

**Proof sketch.** Add a project facade returning `"mailer"` and a provider
binding `"mailer" => SmtpMailer::class`; `MyMailerFacade::send()` links to
`SmtpMailer.send`. A facade whose accessor is a variable, a non-facade class,
an unbound accessor and a framework-only facade stay unresolved; the existing
`Route` facade extraction and all route examples stay byte-for-byte unchanged.

### 12. `Route::view`, `Route::redirect`, `Route::fallback` and `Route::domain` (fixture count: 0)

**Gap.** These route declarations make an endpoint but no controller handler;
none are read, and `domain` is not joined to an address.

**Candidate (10-20 min).** Add literal `view` and `redirect` endpoint rules (path
+ verb, no `IMPLEMENTS`; redirect status/method rules only where literal and
known), `fallback` only for a literal path or as an explicitly unnamed fallback
without guessing a verb, and reject a dynamic domain without guessing a host.
Folders: `support/php/laravel/rules.yaml`, `src/languages/php/routes/routes.blood`,
`support/php/laravel/example/`.

**Proof sketch.** `Route::view("/about", "about")` gives `http:GET:/about` with
no function link; `Route::redirect("/old", "/new")` gives `http:GET:/old`; a
literal `domain("admin.example.com")->group(...)` keeps its host in the
route's existing address/fact form only if one exists, otherwise remains
unresolved rather than inventing a field; dynamic path/domain gives no guessed
endpoint; existing `get`/resources/groups unchanged.

### 13. Non-Route framework facade table (fixture count: 0)

**Gap.** Calls such as `DB::table("users")->get()`, `Auth::user()`,
`Cache::get(...)`, `Storage::disk(...)`, `Event::dispatch(...)` are not mapped
to any framework type or project service. There is no `library.yaml` in
`support/php/laravel/`.

**Candidate (10-20 min).** Add a small `support/php/laravel/library.yaml` only
for facades with a project-visible target (for example a project class bound to
an accessor, or the existing Eloquent/table behavior where `DB::table` has a
literal table). Do not add a broad facade name list without a project link
target. Folders: `support/php/laravel/library.yaml`,
`support/php/laravel/rules.yaml`, `support/php/laravel/example/`.

**Proof sketch.** After tasks 9-11, a bound project service called through its
framework facade resolves to the project method; a literal `DB::table("users")->get()`
either gives the existing `READS users` link or, if that needs more than this
task, stays unresolved with no wrong link; an unknown facade or dynamic accessor
stays outside; `Route::` behavior and all existing graph lines are unchanged.

## Open

- No representative Laravel project was available in the workspace, so all
  frequencies are fixture counts. A real-project check is required before
  implementation is called complete; the commands above can be rerun on a
  checkout to replace them.
- Laravel Blade, events/jobs/queues, validation/policies, routes through
  `RouteServiceProvider`, package auto-discovery, and middleware route-model
  binding are outside this bounded check.
- The expected graph already shows 40 endpoints and 30 links with no wrong
  fixture link; no program, support rule or example was changed by this check.
