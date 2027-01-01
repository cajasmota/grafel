# Check on Laravel: auth middleware, Sanctum/Passport, Fortify and testing

Checked 2026-12-31. This is a bounded depth check, not a full Laravel project
inventory. No representative Laravel application checkout is available in the
workspace and network access is off. Frequencies are counts in the repository's
own fixtures: `support/php/laravel/example` (28 PHP files, `routes/web.php` 49
lines, `expected/graph.txt` 1019 lines) and, for generic PHPUnit forms,
`examples/php-test-groups` (5 PHP files). Read coverage checked:
`support/php/laravel/{about.yaml,rules.yaml,example/}`,
`src/languages/php/{routes.blood,annotations.blood,link_nodes.blood,model_rules.blood,table_facades.blood}`,
`examples/php-test-groups/`, `docs/plan/checks/php/laravel-routing.md`, and
`docs/plan/checks/php/composer-phpunit.md`. There is no Laravel auth,
Sanctum, Passport, Fortify or PHPUnit rules file in `support/php/laravel/`, and
no `support/php/{sanctum,passport,fortify,phpunit}/` folder.

**Counting limits.** Every frequency below is a count in those support
examples, not a count in a real Laravel project. Forms with count `0` are real
Laravel API forms absent from the fixtures; they are listed from the framework's
public API, not measured in a project. Project-wide frequency is **not known**.
Before a large implementation wave, run the same commands against a real Laravel
checkout and replace these fixture counts with project counts.

## Commands used

```sh
. tools/env.sh
E=support/php/laravel/example
T=examples/php-test-groups
find "$E" -name '*.php' | wc -l                         # 28
wc -l < "$E/routes/web.php"                             # 49
wc -l < "$E/expected/graph.txt"                         # 1019
grep -cE 'Route::middleware|"middleware" =>' "$E/routes/web.php"  # 3
grep -o 'Route::middleware' "$E/routes/web.php" | wc -l # 1
grep -o '"middleware" =>' "$E/routes/web.php" | wc -l   # 2
grep -oE 'middleware(\(|" => )"auth"' "$E/routes/web.php" | wc -l  # 2
grep -oE 'middleware(\(|" => )"web"' "$E/routes/web.php" | wc -l   # 1
grep -oE -- '->middleware\(' "$E/routes/web.php" | wc -l           # 0
grep -oE 'auth:[A-Za-z0-9_,]+' "$E/routes/web.php" | wc -l         # 0
grep -rnE 'function[[:space:]]+handle\(' "$E" --include='*.php' | wc -l  # 0
grep -rnE 'Illuminate\\Support\\Facades\\Auth|Auth::' "$E" --include='*.php' | wc -l  # 0
grep -rnE 'Auth::guard|->guard\(|config/auth\.php|auth:[A-Za-z0-9_]+' "$E" --include='*.php' | wc -l  # 0
grep -rnEi 'Gate::|Policy|authorize\(|can:|policies' "$E" --include='*.php' | wc -l  # 0
grep -rnE 'HasFactory|::factory\(|Illuminate\\Database\\Eloquent\\Factories|database/factories' "$E" --include='*.php' | wc -l  # 0
grep -rnE '^class[[:space:]]+Factory([[:space:]]|$)' "$E" --include='*.php' | wc -l  # 1 lookalike
grep -rnEi 'Sanctum|HasApiTokens|createToken|PersonalAccessToken|Passport|Fortify' "$E" --include='*.php' | wc -l  # 0
find "$E" -path '*test*' -name '*.php' | wc -l          # 0
grep -rnE 'extends[[:space:]]+TestCase|Tests\\TestCase' "$E" --include='*.php' | wc -l  # 0
find "$T" -name '*.php' | wc -l                         # 5
grep -rnE 'extends TestCase' "$T" --include='*.php' | wc -l  # 3 direct
grep -rnE 'extends (BaseCase|Base)\b' "$T" --include='*.php' | wc -l  # 2 derived
grep -c 'test-entry = phpunit' "$T/expected/graph.txt"  # 4
grep -c 'attribute = group(' "$T/expected/graph.txt"     # 2
grep -rnE 'Tests\\TestCase|RefreshDatabase|DatabaseMigrations|actingAs|Sanctum::actingAs|assertDatabase|assertJson|assertRedirect|getJson|postJson' "$T" --include='*.php' | wc -l  # 0
```

## Counts

### Auth middleware

Fixture total: **3 middleware attachments and 0 middleware classes or
registrations**. The three attachments are two literal `auth` values and one
`web` value; route paths are extracted, but middleware names produce no fact,
node or link in `expected/graph.txt`.

| Form | Fixture count | Current coverage | Support folder |
|---|---:|---|---|
| Group middleware attachment: `Route::middleware("auth")->prefix(...)->group(...)` and group option `"middleware" => "auth"` / `"web"` | 3 declarations (2 `auth`, 1 `web`) | Path-only: group prefixes are joined; middleware is ignored and not recorded | `support/php/laravel` (`rules.yaml`, `example/`) for paths only; none for middleware |
| Single-route `->middleware(...)`, `->middleware([...])`, `->withoutMiddleware(...)` chains | 0 | Missing | none |
| Middleware parameters such as `auth:api`, `throttle:60,1`, `role:admin`, `can:update,post` | 0 | Missing | none |
| Middleware class with `public function handle($request, Closure $next)` | 0 | Missing | none |
| Middleware registration: `app/Http/Kernel.php` `$middleware`, `$middlewareGroups`, `$routeMiddleware`; Laravel 11+ `bootstrap/app.php` `withMiddleware(...)` aliases/groups | 0 | Missing | none |

### Sanctum and Passport

Fixture total: **0** mentions of Sanctum, Passport, `HasApiTokens`, token
creation or token models.

| Form | Fixture count | Current coverage | Support folder |
|---|---:|---|---|
| Sanctum `Laravel\Sanctum\HasApiTokens` on a project model | 0 | Missing (generic trait-use fact `uses = HasApiTokens` only) | none |
| Sanctum `$user->createToken(...)`, `PersonalAccessToken`, token abilities/scopes and expiry | 0 | Missing | none |
| Sanctum route middleware `auth:sanctum`, guard `sanctum`, `config/sanctum.php`, `personal_access_tokens` migration | 0 | Missing | none |
| Sanctum test helper `Sanctum::actingAs($user, [...])` | 0 | Missing | none |
| Passport `Laravel\Passport\HasApiTokens`, `Passport::routes(...)`, `Passport::tokensCan(...)`, scope definitions | 0 | Missing (generic trait-use fact only) | none |
| Passport token creation, `oauth_*` migrations, `config/passport.php`, guard driver `passport` | 0 | Missing | none |
| Passport test helper `Passport::actingAs($user, [...])` | 0 | Missing | none |

### Fortify

Fixture total: **0** mentions of Fortify, its config, actions, views or feature
flags.

| Form | Fixture count | Current coverage | Support folder |
|---|---:|---|---|
| Fortify provider/config: `config/fortify.php` features, guards, passwords, views, actions | 0 | Missing | none |
| Fortify callbacks/views: `Fortify::loginView(...)`, `Fortify::registerView(...)`, `Fortify::authenticateUsing(...)` | 0 | Missing | none |
| Fortify action classes such as `App\Actions\Fortify\CreateNewUser`, `UpdateUserPassword`, `PasswordResetLinkRequest`, `LoginRequest` | 0 | Missing | none |
| Fortify features: registration, reset passwords, email verification, two-factor authentication, profile updates | 0 | Missing | none |

### Guards

Fixture total: **0** `Auth::` calls, guard references, guard parameters, or
`config/auth.php` files.

| Form | Fixture count | Current coverage | Support folder |
|---|---:|---|---|
| `config/auth.php` `defaults.guard`, `guards` (session/token/passport/sanctum drivers), `providers` and Eloquent model mapping | 0 | Missing | none |
| `Auth::guard("web")`, `Auth::check()`, `Auth::user()`, `Auth::attempt(...)`, `auth()->user()`, `$request->user()` | 0 | Missing | none |
| Custom guard registration `Auth::extend(...)`, `Auth::viaRequest(...)`, custom guard class | 0 | Missing | none |
| Route middleware guard parameter `auth:api`, `auth:web`, or `middleware("auth:api")` | 0 | Missing | none |

### Policies and authorization

Fixture total: **0** policies, gates, authorization calls, `can:` middleware or
Blade authorization directives.

| Form | Fixture count | Current coverage | Support folder |
|---|---:|---|---|
| Policy class `app/Policies/<Model>Policy.php` with ability methods `view`, `viewAny`, `create`, `update`, `delete`, `restore`, `forceDelete` | 0 | Missing | none |
| Policy discovery/mapping: `$policies` map in `AuthServiceProvider`, `Gate::policy(Model::class, ModelPolicy::class)` | 0 | Missing | none |
| Gate definitions/callbacks: `Gate::define(...)`, `Gate::before(...)`, `Gate::after(...)` | 0 | Missing | none |
| Authorization calls: `$this->authorize("update", $post)`, `Gate::allows(...)`, `Gate::denies(...)`, `Gate::authorize(...)`, `$user->can(...)` | 0 | Missing | none |
| Authorization middleware `can:update,post`, controller `AuthorizesRequests` trait, policy `before` | 0 | Missing | none |
| Blade `@can` / `@cannot` / `@canany` | 0 | Missing (no Blade reader) | none |

### Model factories

Fixture total: **0** Laravel factories, `HasFactory` traits, `Model::factory()`
chains or `database/factories` files. The single project `class Factory` in
`app/Services/StaticChainCalls.php` is a generic PHP test fixture lookalike,
not a Laravel model factory, and is not counted.

| Form | Fixture count | Current coverage | Support folder |
|---|---:|---|---|
| `database/factories/*Factory.php` class extending `Illuminate\Database\Eloquent\Factories\Factory` | 0 | Missing | none |
| Model trait `use HasFactory` and `protected $model = Post::class` on a factory | 0 | Missing (generic trait-use fact for `use HasFactory` only) | none |
| `Post::factory()`, `->create()`, `->make()`, `->state(...)`, `->count(...)`, `->has(...)`, `->for(...)` | 0 | Missing | none |
| Factory `definition()`, `configure()`, named state methods and callbacks | 0 | Missing | none |
| Generic lookalike `class Factory` in `app/Services/StaticChainCalls.php` | 1 (not a Laravel form) | Generic PHP class/call resolution only | none |

### Testing

Laravel fixture total: **0 test files, 0 test classes, 0 test methods, 0
Laravel test helpers**. Generic PHPUnit fixture `examples/php-test-groups` has
**5 PHP files, 5 test classes (3 direct `TestCase`, 2 derived), 4
`test-entry = phpunit` facts and 2 direct `@group` facts**. Those generic forms
are covered by core PHP, not by a Laravel test rule; no Laravel support folder
exists for them.

| Form | Fixture count | Current coverage | Support folder |
|---|---:|---|---|
| Test class extending `PHPUnit\Framework\TestCase` or a project test base | Laravel 0; `php-test-groups` 5 classes (3 direct, 2 derived) | Covered as generic PHP: `src/languages/php/link/link_nodes.blood`, `src/languages/php/link/callables.blood`; fixture `examples/php-test-groups/` | none; core PHP (`examples/php-test-groups/` fixture) |
| Public `test*()` method or docblock `@test` entry on a test class | Laravel 0; generic 4 `test-entry = phpunit` facts | Covered core PHP: `src/languages/php/link/link_nodes.blood`, `annotations.blood`, `src/questions/flow/impact.blood`; fixture `examples/php-test-groups/` | none; core PHP |
| Docblock `@group` on class or method; PHP 8 `#[Group]`; class-level group visible on methods | Laravel 0; generic 2 direct facts (1 class, 1 method); 0 inherited/attribute | Direct docblock facts covered in core PHP (`annotations.blood`, `show_groups.blood`); inherited class-level group and PHP 8 attributes are missing (see `docs/plan/checks/php/composer-phpunit.md`) | none; core PHP (`examples/php-test-groups/` fixture) |
| Laravel test base `Tests\TestCase` / `Illuminate\Foundation\Testing\TestCase`, test directories `tests/Unit` and `tests/Feature` | 0 | Missing | none |
| Laravel database lifecycle: `RefreshDatabase`, `DatabaseMigrations`, `DatabaseTransactions`, `DatabaseTruncation`, seeders | 0 | Missing | none |
| Laravel HTTP test helpers: `$this->get()`, `post()`, `put()`, `patch()`, `delete()`, `getJson()`, `postJson()`, `json()`, `followingRedirects()` | 0 | Missing | none |
| Laravel auth test helpers: `$this->actingAs($user)`, `$this->be($user)`, `Sanctum::actingAs(...)`, `Passport::actingAs(...)` | 0 | Missing | none |
| Laravel response/database assertions: `assertStatus()`, `assertOk()`, `assertJson()`, `assertJsonPath()`, `assertRedirect()`, `assertDatabaseHas()`, `assertDatabaseMissing()`, `assertDatabaseCount()`, `assertViewIs()` | Laravel 0; generic fixture has a user-defined `ShopTest::assertOk()` lookalike, not a framework assertion | Missing | none |
| Laravel fakes/mocks: `Mockery`, `$this->mock()`, `partialMock()`, `spy()`, `Event::fake()`, `Queue::fake()`, `Bus::fake()`, `Notification::fake()`, `Mail::fake()`, `Storage::fake()` | 0 | Missing | none |
| PHPUnit fixture lifecycle `setUp`, `tearDown`, `setUpBeforeClass`, `tearDownAfterClass` | 0 | Methods and calls are indexed, but no fixture role fact is emitted | none |
| PHPUnit data providers/dependencies `@dataProvider`, `@depends`, `#[DataProvider]`, `#[Depends]` | 0 | Missing | none |

### Coverage totals in the fixtures

| Area | Forms exercised in fixture | Forms covered in graph | Forms missing from graph | Observation |
|---|---:|---:|---:|---|
| Auth middleware | 1 observed form family (group attachment) | 0 middleware facts; route paths only | 1 observed family + 4 zero-count families | 3 attachments have no representation; no auth alias/class table |
| Sanctum / Passport | 0 | 0 | 7 zero-count form families | No support folder or rules |
| Fortify | 0 | 0 | 4 zero-count form families | No support folder or rules |
| Guards | 0 | 0 | 4 zero-count form families | No `config/auth.php` reader or guard map |
| Policies / authorization | 0 | 0 | 6 zero-count form families | No policy or Gate support |
| Model factories | 0 Laravel forms; 1 generic lookalike | 0 | 4 zero-count form families | Lookalike is not a Laravel factory |
| Testing | Generic PHPUnit 3 covered form families; 0 Laravel test forms | 4 `test-entry` facts, 2 direct `@group` facts | 8 zero-count Laravel/PHPUnit families | Generic PHP coverage exists; Laravel test rules missing |

## Ranked gaps

**Ranking rule.** Observed missing fixture frequency comes first: auth
middleware attachment has 3 hits (2 `auth`, 1 `web`) that produce no endpoint
fact. All other missing auth, Sanctum/Passport, Fortify, guard, policy, factory
and Laravel test forms have fixture count 0, so their order is a small-task
order: middleware/guard backbone first, then token auth, authorization,
factories, tests and Fortify. This is **not** a measured project ranking;
replace it after counting a real Laravel checkout.

### 1. Auth middleware attachment facts on endpoints (fixture count: 3: 2 `auth`, 1 `web`)

**Gap.** Middleware on `Route::middleware("auth")->prefix(...)->group(...)`
and group option `"middleware" => "auth"` / `"web"` is ignored. Single-route
`->middleware(...)` and `->withoutMiddleware(...)` chains are also ignored. No
endpoint says which literal middleware wraps it.

**Candidate (10-20 min).** Record literal middleware names on each endpoint node
as sorted endpoint facts, joining outer-to-inner group options and single-route
chains; a dynamic middleware expression or unknown alias stays unrecorded and is
never guessed as a class. Folders: `support/php/laravel/rules.yaml`,
`src/languages/php/routes/routes.blood`, `support/php/laravel/example/`.

**Proof sketch.** Existing `routes/web.php:33-34,36-37,47-48` produce endpoint
`http:GET:/api/me` with fact `middleware = auth`, endpoint
`http:POST:/v1/orders` with fact `middleware = auth`, and endpoint
`http:PATCH:/plain` with fact `middleware = web`; a literal single-route
`Route::get("/admin", ...)->middleware(["web", "auth"])` gives sorted
`middleware = auth,web`; `middleware($name)` gives no fact; paths and
`IMPLEMENTS` links stay unchanged; `python3 tools/examples.py` and
`$BLOOD check` pass. This is the same observed gap as
`docs/plan/checks/php/laravel-routing.md` item 1.

### 2. Auth middleware class and alias/guard registry (fixture count: 0)

**Gap.** Middleware classes with `handle($request, Closure $next)` and alias
definitions in `app/Http/Kernel.php` (`$routeMiddleware`, `$middlewareGroups`) or
Laravel 11+ `bootstrap/app.php` `withMiddleware(...)` are not read. A literal
`auth` or `auth:api` alias cannot be tied to a project middleware class or guard,
and middleware parameters such as `can:update,post` are ignored.

**Candidate (20-30 min).** Read literal middleware alias maps to a project class
name and link only when that class and its `handle` method exist; record literal
parameters on the endpoint fact from item 1 without guessing target classes for
built-in framework aliases. Folders: `support/php/laravel/rules.yaml`,
`src/languages/php/` (small middleware/config reader),
`support/php/laravel/example/`.

**Proof sketch.** Add `class AuthMiddleware { public function handle($request,
Closure $next) { return $next($request); } }`, alias
`auth => AuthMiddleware::class`, and a route with `middleware("auth:api")`.
Expected: the endpoint names `auth` and guard parameter `api`, and resolves to
project `AuthMiddleware.handle` only for the class alias; an alias with no
project class, a class without `handle`, and a dynamic alias stay unresolved;
`$next($request)` is not a middleware call; route paths and `IMPLEMENTS` stay
unchanged.

### 3. Guards and `config/auth.php` mapping (fixture count: 0)

**Gap.** `config/auth.php` defaults, guards, drivers and providers, literal
`Auth::guard("web")` / `Auth::check()` / `Auth::user()` / `Auth::attempt()` /
`$request->user()` calls, and custom guard registration through
`Auth::extend(...)` or `Auth::viaRequest(...)` are not read. No guard name maps
to a provider or project user model.

**Candidate (20-30 min).** Read a literal `config/auth.php` array for
`defaults.guard`, guard names/drivers and provider model class mappings; record
sorted guard facts (name, driver, provider model only when literal and the
project model exists) and resolve literal `Auth::guard("web")` or middleware
`auth:web` to that guard. Dynamic keys, missing config, unknown guards and
framework-only models stay unresolved rather than guessed. Folders:
`support/php/laravel/rules.yaml`, `src/languages/php/` (bounded config/auth
reader), `support/php/laravel/example/`.

**Proof sketch.** Add `config/auth.php` with `'defaults' => ['guard' => 'web']`
and guards `web` (session, provider `users`) and `api` (token, provider
`users`), provider `users` with `model => User::class` and a project `User`
model. Expected: guard facts for `web` and `api`; `Auth::guard("web")->user()`
has guard `web`; route middleware `auth:api` records guard `api`; dynamic
`Auth::guard($name)`, a missing provider, an unknown model class and a comment
or string lookalike give no fact or link; existing route and Eloquent links stay
unchanged.

### 4. Sanctum token authentication (fixture count: 0)

**Gap.** `Laravel\Sanctum\HasApiTokens` on a model, `$user->createToken(...)`,
`PersonalAccessToken`, `auth:sanctum` middleware, guard `sanctum`, and
`config/sanctum.php` are not read. There is no fact that a model can issue API
tokens or that an endpoint uses Sanctum.

**Candidate (15-30 min).** Recognize the imported Sanctum `HasApiTokens` trait
on a project model and literal token creation calls; record bounded facts for
the token-capable model and literal token name/abilities, and keep
`auth:sanctum` as a framework guard with no guessed project handler. Dynamic
token names/abilities or an unrelated `HasApiTokens` trait give no fact.
Folders: `support/php/laravel/library.yaml` (new, only for Sanctum library
types if needed), `support/php/laravel/rules.yaml`,
`support/php/laravel/example/`.

**Proof sketch.** Add `class User extends Model { use HasApiTokens; }`, a call
`$user->createToken("api", ["posts:read"])->plainTextToken`, and a route with
`middleware("auth:sanctum")`. Expected: token-model fact `User` and literal
token/ability facts on the call; endpoint middleware fact `auth:sanctum`;
a non-Sanctum `HasApiTokens` lookalike, dynamic ability array, or string/comment
mention gives none; existing route and model graph lines stay unchanged.

### 5. Passport OAuth and token authentication (fixture count: 0)

**Gap.** Passport `HasApiTokens`, `Passport::routes(...)`,
`Passport::tokensCan(...)`, literal scopes, `createToken`, `config/auth.php`
guard driver `passport`, and Passport test helpers are not read. Token tables
and OAuth routes are absent from the graph.

**Candidate (20-30 min).** Recognize the imported Passport `HasApiTokens` trait,
literal `Passport::tokensCan([...])` scope definitions and literal
`createToken` calls; map guard `api` to Passport only when `config/auth.php`
says driver `passport` and the model uses Passport's trait. Do not invent OAuth
endpoints from an unread package route file; dynamic scopes, an unknown driver
or a missing project model stay unresolved. Folders:
`support/php/laravel/library.yaml`, `support/php/laravel/rules.yaml`,
`src/languages/php/` (config/auth guard reader from item 3),
`support/php/laravel/example/`.

**Proof sketch.** With `config/auth.php` guard `api` driver `passport`, project
`User` using `Laravel\Passport\HasApiTokens`, `Passport::tokensCan(["read" =>
"Read records"])` and route middleware `auth:api`: expected scope fact `read`,
guard fact `api` with driver `passport`, and token-capable model fact `User`;
the same trait name from another namespace, dynamic scope array, missing model
or unknown driver gives no guessed fact/link; Sanctum and existing graph lines
stay unchanged.

### 6. Policies and authorization calls (fixture count: 0)

**Gap.** Policy classes under `app/Policies/`, the `$policies` map in
`AuthServiceProvider`, `Gate::policy(...)`, `$this->authorize(...)`,
`Gate::allows/denies/authorize`, `$user->can(...)`, `can:` middleware and Blade
authorization directives are not read. No model-to-policy or ability relation
exists.

**Candidate (20-30 min).** Read literal explicit policy mappings (`$policies` map
or `Gate::policy(Model::class, Policy::class)`), record one model-to-policy fact
only when both project classes exist, and resolve a literal
`$this->authorize("update", $post)` or `Gate::allows("update", $post)` to the
mapped policy's `update` method only when the model type is known. Do not infer
from a class name alone when the mapping is missing or ambiguous; dynamic
abilities and models stay unresolved. Folders: `support/php/laravel/rules.yaml`,
`src/languages/php/` (small policy reader), `support/php/laravel/example/`.

**Proof sketch.** Add project `Post` model, `PostPolicy { public function
update(User $user, Post $post): bool { return true; } }`, a provider mapping
`Post::class => PostPolicy::class`, and controller
`$this->authorize("update", $post)`. Expected: policy mapping fact
`Post -> PostPolicy` and link from the controller method to
`PostPolicy.update`; a missing policy class, unmapped model, dynamic ability,
or class named `PostPolicy` without a mapping gives no guessed link; literal
`can:update,post` middleware records the ability/model as written only when
resolvable; existing Eloquent and route links stay unchanged.

### 7. Model factories and factory states (fixture count: 0)

**Gap.** `database/factories/*Factory.php`, `HasFactory`, a factory's literal
`$model = Post::class`, `Post::factory()->create()/make()`, `state(...)`,
`count(...)`, `has(...)`, `for(...)`, `definition()` and `configure()` are not
read. The fixture's generic `class Factory` is not a Laravel factory and must
not be treated as one.

**Candidate (15-30 min).** Read project factory classes extending Laravel's
Factory and record a `factory-model = Model` fact only from a literal `$model`
class when both factory and model exist; resolve a literal `Model::factory()`
chain to that unique factory, and reuse the existing Eloquent model write/return
facts for literal `create()`/`make()` calls. Multiple candidate factories,
dynamic model names, missing `$model`, and non-Laravel `Factory` lookalikes
emit no guess. Folders: `support/php/laravel/rules.yaml`,
`src/languages/php/` (factory/model reader), `support/php/laravel/example/`.

**Proof sketch.** Add `class Post extends Model { use HasFactory; }` and
`class PostFactory extends Factory { protected $model = Post::class;
public function definition(): array { return []; } }`. Expected:
`PostFactory` has fact `factory-model = Post`; `Post::factory()->create()` has
the existing model write/return facts for `Post`'s table; a factory without
`$model`, a dynamic `$model`, a duplicate factory for the same model and the
generic `app/Services/StaticChainCalls.php` `Factory` lookalike give no Laravel
factory fact or guessed link; existing Eloquent table and call links stay
unchanged.

### 8. Laravel test base and database lifecycle (fixture count: 0; generic PHPUnit fixture has 5 test classes and 4 test-entry facts)

**Gap.** Laravel test classes extending project `Tests\TestCase` (ultimately
`Illuminate\Foundation\Testing\TestCase`), test directories `tests/Unit` and
`tests/Feature`, and lifecycle traits `RefreshDatabase`, `DatabaseMigrations`,
`DatabaseTransactions`, `DatabaseTruncation` and seeders are not recognized.
Generic PHPUnit test-entry and direct `@group` forms work in core PHP, but there
is no Laravel test role or database lifecycle fact.

**Candidate (15-30 min).** Recognize test classes extending a project
`Tests\TestCase` that extends Laravel's test base, and record bounded facts for
Laravel test role and literal database lifecycle traits/seeders on the class;
leave existing `test-entry = phpunit` and generic call facts intact. A class
that merely mentions the trait in a comment/string, a non-test class using a
same-named trait, and dynamic trait aliases yield no fact. Folders:
`support/php/laravel/rules.yaml`, `src/languages/php/` (small test-class
reader), `support/php/laravel/example/`.

**Proof sketch.** Add `tests/TestCase.php` extending
`Illuminate\Foundation\Testing\TestCase`,
`tests/Feature/PostTest.php` extending `Tests\TestCase` with
`use RefreshDatabase;` and a public `testPosts` method. Expected:
`tests/TestCase` and `PostTest` have Laravel test-class facts, `PostTest` has
`refresh-database` lifecycle fact, and `PostTest.testPosts` keeps
`test-entry = phpunit`; a lookalike string/comment, a plain class with a
user-defined `RefreshDatabase` trait and non-Laravel tests emit none;
`examples/php-test-groups` graph stays byte-for-byte unchanged.

### 9. Laravel HTTP, auth and assertion test helpers (fixture count: 0)

**Gap.** On Laravel test classes, `$this->get()`, `post()`, `put()`, `patch()`,
`delete()`, `getJson()`, `postJson()`, `json()`, `followingRedirects()`,
`$this->actingAs()`, `$this->be()`, `Sanctum::actingAs()`,
`Passport::actingAs()`, and response/database assertions such as
`assertStatus()`, `assertOk()`, `assertJson()`, `assertJsonPath()`,
`assertRedirect()`, `assertDatabaseHas()`, `assertViewIs()` are not read. The
generic fixture's `ShopTest::assertOk()` is a user-defined helper lookalike, not
a framework assertion. Fakes and mocks (`Mockery`, `$this->mock()`, `partialMock()`, `spy()`, `Event::fake()`, `Queue::fake()`, `Bus::fake()`, `Notification::fake()`, `Mail::fake()`, `Storage::fake()`) are not read either.

**Candidate (20-30 min).** On recognized Laravel test methods from item 8,
record sorted literal request facts (`test-request = METHOD /path`) for
`$this->get`/`getJson`/`postJson` etc.; resolve literal `actingAs` targets only
when the user/model class is known; record literal response/status JSON
assertions and database table assertions as bounded facts without guessing
dynamic paths, URLs, tables or class names; literal `Event::fake()`/`Queue::fake()`/`Mail::fake()`/`Storage::fake()` fakes are recorded with no guess for dynamic or non-Laravel fakes. Folders:
`support/php/laravel/rules.yaml`, `src/languages/php/` (test helper reader),
`support/php/laravel/example/`.

**Proof sketch.** In `PostTest`, `$this->actingAs($user)->getJson("/api/posts")->assertOk()->assertJson(["ok" => true])`
and `$this->assertDatabaseHas("posts", ["id" => 1])`. Expected: test method
facts `test-request = GET /api/posts`, `assert = json` (or the chosen existing
assertion fact form) and `assert-database = posts`; `$this->get($url)`,
`assertDatabaseHas($table)`, a non-Laravel test class and the user-defined
`ShopTest::assertOk()` helper give none/framework assertion ignored; `Event::fake([OrderShipped::class])` yields a fake fact, while `Event::fake($events)` and a Mockery lookalike outside a Laravel test give none; existing test-entry and call links stay unchanged.

### 10. Fortify auth actions and features (fixture count: 0)

**Gap.** Fortify provider/config (`config/fortify.php`), feature flags, view
callbacks `Fortify::loginView(...)`/`registerView(...)`, custom authentication
`Fortify::authenticateUsing(...)`, and project action classes under
`App\Actions\Fortify` are not read. No Fortify feature or action relation
exists.

**Candidate (20-30 min).** Read literal `config/fortify.php` feature booleans
and action class mappings, record enabled feature facts and link named project
action classes only when the literal class exists; recognize literal
`Fortify::loginView(...)`/`registerView(...)` as framework view references
without inventing endpoints, and leave dynamic config values, disabled features
and unknown project actions unresolved. Folders:
`support/php/laravel/library.yaml` (Fortify types if needed),
`support/php/laravel/rules.yaml`, `src/languages/php/` (bounded config/fortify
reader), `support/php/laravel/example/`.

**Proof sketch.** Add `config/fortify.php` with `'features' =>
['registration' => true, 'two-factor-authentication' => false]` and `'actions'
=> ['login' => App\Actions\Fortify\LoginRequest::class]`, plus project
`App\Actions\Fortify\LoginRequest` and literal
`Fortify::loginView("auth.login")`. Expected: feature fact
`registration` (and no fact for disabled two-factor), action fact/link only to
the existing `LoginRequest` class, and view callback record; a missing action
class, dynamic feature value, disabled feature, string/comment lookalike and
non-project Fortify reference give no guessed link/fact; existing route and
controller graph lines stay unchanged.

### 11. Generic PHPUnit fixture lifecycle and data-provider depth (fixture count: 0 in both fixtures)

**Gap.** `setUp`, `tearDown`, `setUpBeforeClass`, `tearDownAfterClass` have no
fixture-role fact, and `@dataProvider` / `#[DataProvider]` / `@depends` /
`#[Depends]` references are not mapped. These are generic PHPUnit gaps already
listed in `docs/plan/checks/php/composer-phpunit.md`; they are included here because
Laravel tests use the same base.

**Candidate (10-20 min).** Record one `phpunit-fixture` fact per lifecycle method
on a PHPUnit test class, preserving normal `CALLS`; resolve literal provider and
dependency method names in the same class to a bounded relation or existing
`CALLS`, with no guess for dynamic, missing or inherited-ambiguous names.
Folders: `src/languages/php/link/link_nodes.blood`,
`src/languages/php/extract/annotations.blood`, `examples/php-test-groups/`.

**Proof sketch.** A `TestCase` subclass with `setUp()`, `tearDown()`,
`/** @dataProvider rows */ public function testOne()` and a same-class `rows()`
method gets `phpunit-fixture` facts for lifecycle methods and a `rows` relation
for `testOne`; a non-test class, a `setup()` spelling lookalike, a missing
provider, a dynamic `@dataProvider $name`, and provider strings/plain comments
give no fact or link; existing `test-entry` facts and call links stay unchanged.

## Open

- No representative Laravel checkout was available in the workspace, so all
  frequencies are fixture counts from `support/php/laravel/example` and
  `examples/php-test-groups`. A real-project check is required before treating
  this ranking as measured usage.
- `docs/plan/checks/php/laravel-routing.md` already records middleware attachment and
  middleware alias/class as route gaps; items 1 and 2 here refine that work for
  auth rather than introduce a second rule engine.
- No program, support rule or example was changed by this check. The fixture
  graph has 40 endpoints and 30 `IMPLEMENTS` links with no auth middleware or
  Laravel auth/test facts; all auth/testing rows above are the new measurements.
