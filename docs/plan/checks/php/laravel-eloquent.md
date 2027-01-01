# Check on Laravel Eloquent, relations, scopes, query builder and casts

Checked 2026-12-31. This is a bounded inventory, not a corpus measurement: no public Laravel
project is present in the workspace. Frequencies below are occurrences read from source in
two local samples:

- `support/php/laravel/example/`: 28 PHP files, 29 files in all; this is the checked-in
  Laravel support example.
- A temporary 10-call probe (not committed) used to test forms absent from that example:
  4 models with 3 relation declarations (one each of `hasMany`, `hasOne` and `belongsTo`),
  1 local scope declaration and 10 service calls (including 2 scope chains). The probe is
  listed so the missing forms have an observed frequency, not a guessed one. It is not
  committed, so its counts cannot be reproduced from the tree and the ranked gap
  frequencies remain unverified.

Real-project frequency is **not known** for either sample's missing forms. The counts and
link totals in the checked-in example are verified against
`support/php/laravel/example/expected/graph.txt`.

Current rules live in `support/php/laravel/` (`about.yaml`, `rules.yaml` and the example)
and are written into `rules/php/laravel.json` by `tools/build.sh`. The PHP linker that
applies the model table and model call rules is in `src/languages/php/` (`tables.blood`,
`model_rules.blood`, `model_calls.blood`). The generic PHP query-builder engine is in
`src/languages/php/data/query_builder.blood`; Laravel has no query-builder facts for it yet.

## Commands used for the checked-in sample

```sh
. tools/env.sh
find support/php/laravel/example -name '*.php' | wc -l                         # 28
grep -RIl 'extends Model' support/php/laravel/example/app/Models | wc -l       # 4 direct models
grep -RIl 'extends BaseModel' support/php/laravel/example/app/Models | wc -l   # 1 indirect model
grep -RIl '\$table' support/php/laravel/example/app/Models | wc -l             # 3 literals (2 models, 1 lookalike)
grep -c -- '-READS-> app_users' support/php/laravel/example/expected/graph.txt # 9
grep -c -- '-WRITES-> app_users' support/php/laravel/example/expected/graph.txt # 10
grep -c '^table .*\[laravel-model-table\]' support/php/laravel/example/expected/graph.txt # 4
grep -nE 'on: |id: |model_base|model-read|model-write|model-return' support/php/laravel/rules.yaml
```

## Counts

### Summary

| Area | Checked-in example | Bounded probe | Current coverage | Support folder |
|---|---:|---:|---|---|
| Eloquent models | 4 direct Model classes, 1 indirect, 5 model classes, 4 shared tables, 9 reads, 10 writes | 4 models | Tables and the five read/five write methods are covered; other metadata and terminal methods are not | `support/php/laravel/` |
| Relations | 0 | 3 declarations, 2 relation calls, 1 eager `with` | Not covered; only the base model's own table is read by the eager chain | none (`support/php/laravel/` has no relation rules) |
| Scopes | 0 | 1 local declaration, 2 call chains | Partial: chains ending in `get` or `update` already read/write the model table; scope resolution and global scopes are not covered | `support/php/laravel/` (only through model chains) |
| Query builder | 2 model query chains | 2 covered model chains, 2 missing terminal methods, 2 missing `DB::table` calls | Model chains ending in known read/write methods work; `DB::table`, connections, raw `DB` calls and extra terminal methods do not | `support/php/laravel/` |
| Casts | 0 | 2 forms (`$casts` property, `casts()` method) | Not covered; no cast facts are emitted | none (`support/php/laravel/` has no cast rules) |

### Eloquent models

| Form | Example | Probe | Current coverage | Support folder |
|---|---:|---:|---|---|
| `class X extends Illuminate\Database\Eloquent\Model` | 4 | 4 | Covered: shared table node and `MAPS_TO` from the model | `support/php/laravel/` |
| Inherited `extends BaseModel` reaching `Model` | 1 | 0 | Covered: inherits the base `$table` and shares its table node | `support/php/laravel/` |
| Literal `protected $table = "..."` on a model | 2 | 1 | Covered: literal wins over the plural default | `support/php/laravel/` |
| Default plural snake table (`BlogPost` to `blog_posts`, `Giraffe` to `giraffes`) | 2 | 0 | Covered: Laravel pluralization of the last snake word | `support/php/laravel/` |
| Non-model class with `$table` or a `table()` method | 1 | 0 | Correctly ignored: no table node or link | `support/php/laravel/` |
| Read methods `find`, `first`, `all`, `get`, `count` on a model, model query chain, typed instance, `new` instance or model-returning variable | 9 call links in 9 functions | 3 (scope chain, `query()` chain, eager `with` chain) | Covered: one `READS` link per function and table at the first matching line | `support/php/laravel/` |
| Write methods `create`, `save`, `update`, `delete`, `destroy` on the same receivers and chains | 10 call links in 10 functions | 1 (`User::active()->update(...)`) | Covered: one `WRITES` link per function and table at the first matching line | `support/php/laravel/` |
| Other terminal reads: `paginate`, `simplePaginate`, `cursorPaginate`, `cursor`, `exists`, `doesntExist`, `pluck`, `value`, `sum`, `avg`, `min`, `max`, `findOrFail`, `firstOrFail`, `sole`, `findMany`, `chunk`, `each`, `lazy` | 0 | 2 (`paginate`, `exists`) | Missing: not in the model-read method list | none; belongs in `support/php/laravel/` |
| Other writes: `insert`, `insertGetId`, `upsert`, `updateOrCreate`, `firstOrCreate`, `firstOrNew`, `increment`, `decrement`, `forceDelete`, `restore`, `truncate`, `sync`, `attach`, `detach`, `toggle` | 0 | 0 | Missing: not in the model-write method list | none; belongs in `support/php/laravel/` |
| Model metadata: `$primaryKey`, `$fillable`, `$guarded`, `$hidden`, `$appends`, `$with`, `$timestamps`, `$connection` | 0 | 0 | Missing: properties are not recorded as model facts | none; belongs in `support/php/laravel/` |

### Relations

| Form | Example | Probe | Current coverage | Support folder |
|---|---:|---:|---|---|
| `return $this->hasMany(Post::class);` | 0 | 1 | Missing: no relation declaration fact | none |
| `return $this->hasOne(Profile::class);` | 0 | 1 | Missing: no relation declaration fact | none |
| `return $this->belongsTo(User::class);` | 0 | 1 | Missing: no relation declaration fact | none |
| `belongsToMany`, `hasManyThrough`, `hasOneThrough`, `morphTo`, `morphMany`, `morphToMany` | 0 | 0 | Not exercised here and not covered | none |
| Relation query `$user->posts()->get()` and `$user->posts()->create([])` | 0 | 2 | Missing: no `READS`/`WRITES` link to the related table; receiver is not a mapped model | none |
| Eager load `User::with("posts")->get()` | 0 | 1 | Partial: reads `app_users` because `get` is in the chain, but `posts` is not read and `with` is ignored | none |
| Relation property access `$user->posts` | 0 | 0 | Missing: no relation target type or table link | none |

### Scopes

| Form | Example | Probe | Current coverage | Support folder |
|---|---:|---:|---|---|
| Local declaration `public function scopeActive($query)` | 0 | 1 | Partial: the method is a function node, but there is no scope fact and the `scope` prefix is not recognized | none |
| Local call chain `User::active()->get()` and `User::active()->update([...])` | 0 | 2 | Partial: the model chain already produces `READS`/`WRITES` because the terminal `get`/`update` matches; no `CALLS` link to `scopeActive`, and `active` remains unresolved | `support/php/laravel/` (only via model chain) |
| Standalone scope result `User::active()` or `User::active()->paginate()` | 0 | 0 | Missing: no scope call resolution; `paginate` is missing as a read terminal | none |
| Global scope `static::addGlobalScope(...)`, `booted()` or `#[Scope]` method marking | 0 | 0 | Not covered and not exercised in the sample | none |
| Scope body `$query->where(...)` | 0 | 1 (inside `scopeActive`) | Missing: the untyped `$query` gives no table link; scope effects are not expanded into callers | none |

### Query builder

| Form | Example | Probe | Current coverage | Support folder |
|---|---:|---:|---|---|
| Model query chain `User::where(...)->get()` and `User::where(...)->count()` | 2 | 1 (`User::query()->where(...)->get()`) | Covered as model reads: the chain contains a model-read method | `support/php/laravel/` |
| Model write chain `User::active()->update([...])` | 0 | 1 | Covered as a model write: the chain contains a model-write method | `support/php/laravel/` |
| Model terminal `paginate`, `exists` and other unmapped terminals | 0 | 2 | Missing: the chain has no recognized terminal method | none |
| `DB::table("legacy_users")->where(...)->get()` and `DB::table("legacy_users")->insert([...])` | 0 | 2 | Missing: no Laravel query-builder table/read/write rules; generic engine exists but receives no facts | none; belongs in `support/php/laravel/` |
| `DB::connection()->table("legacy_users")` and `DB::connection("name")->table(...)` | 0 | 0 | Missing: no connection rule or library type | none |
| Raw `DB::select`, `DB::insert`, `DB::update`, `DB::delete`, `DB::statement`, `DB::raw` | 0 | 0 | Missing: no Laravel `DB` rules; the existing PHP SQL table parser is not wired to this facade | none |
| Builder methods `join`, `leftJoin`, `select`, `orderBy`, `groupBy`, `having`, `withCount` | 0 | 0 | Not separately modeled; only a chain that also contains a matched terminal method is linked | none |

### Casts

| Form | Example | Probe | Current coverage | Support folder |
|---|---:|---:|---|---|
| `protected $casts = ["active" => "boolean", "settings" => "array"];` | 0 | 1 | Missing: the property is ignored as model metadata | none |
| `public function casts(): array { return ["email_verified_at" => "datetime"]; }` | 0 | 1 | Missing: the method is a function node, but its return array makes no cast fact | none |
| Cast classes/constants (`AsCollection::class`, `"encrypted:array"`, custom `CastsAttributes`) | 0 | 0 | Missing: not exercised and no cast rule | none |
| Legacy date metadata (`$dates`, `$dateFormat`) | 0 | 0 | Missing: not exercised and no metadata rule | none |

## Ranked gaps

Ranked by likely graph impact and the size of the first bounded fix; corpus frequency is
not known, so these are not corpus-frequency ranks.

### 1. Laravel `DB::table` query-builder table links

**Observed:** 2 probe calls (`->get()`, `->insert()`), 0 in the checked-in example. Current
support: none for Laravel; `support/php/laravel/rules.yaml` has route and model rules only.
The generic engine in `src/languages/php/data/query_builder.blood` already consumes
`query-builder-table`, `query-builder-reads`, `query-builder-writes` and
`query-builder-connection` facts, as used by CodeIgniter.

**First bounded task candidate:** Laravel query-builder literal tables.
- Goal: `DB::table("legacy_users")->where(...)->get()` gives `READS` and
  `DB::table("legacy_users")->insert([...])` gives `WRITES` to the shared table
  `legacy_users`; `DB::connection()->table("x")` and `DB::connection("name")->table("x")`
  follow the same rules.
- Folders: `support/php/laravel/rules.yaml` (and `library.yaml` if a connection type is
  needed), `support/php/laravel/example/`, with the generic engine in
  `src/languages/php/data/query_builder.blood` reused.
- Input: `DB::table("legacy_users")->where("active", 1)->get();` and
  `DB::table("legacy_users")->insert(["name" => "a"]);`.
- Output: `QueryBuilderCalls.readLegacy -READS-> legacy_users` and
  `QueryBuilderCalls.writeLegacy -WRITES-> legacy_users`.
- Edge cases: `Other::table("x")->get()` gives nothing; `DB::table($name)->get()` gives
  nothing; `table` must start the chain; `->update()` and `->delete()` write, not read;
  raw `DB::select()` is outside this task.
- Proof sketch: add `support/php/laravel/example/app/Services/QueryBuilderCalls.php`
  containing the literal read, literal write and the two lookalikes; run
  `python3 tools/examples.py --write laravel`, read the diff, and check exactly the two
  new `READS`/`WRITES` lines and no line for the dynamic or non-`DB` lookalike. Repeat with
  a fresh index to confirm the edit graph equals the fresh graph.

### 2. Eloquent terminal read and write methods

**Observed:** 2 probe calls (`where()->paginate()`, `where()->exists()`), 0 in the example;
`paginate`, `exists` and the other listed terminals are absent from
`laravel-model-read`/`laravel-model-write`. Current support folder: `support/php/laravel/`.

**First bounded task candidate:** Expand the Eloquent read method table.
- Goal: a model chain ending in `paginate`, `simplePaginate`, `cursorPaginate`, `cursor`,
  `exists`, `doesntExist`, `pluck`, `value`, `sum`, `avg`, `min`, `max`, `findOrFail`,
  `firstOrFail`, `sole`, `findMany`, `chunk`, `each` or `lazy` gives `READS` to the model
  table, with the same receiver and chain rules as `get`/`count`.
- Folders: `support/php/laravel/rules.yaml`, `support/php/laravel/example/`; no linker
  change expected if the model-read rule already scans chains.
- Input: `User::where("active", 1)->paginate();` and
  `User::where("active", 1)->exists();`.
- Output: both functions have `-READS-> app_users`.
- Edge cases: `Plain::where(...)->paginate()` gives nothing; `$var->paginate()` with
  unknown `$var` gives nothing; `User::where(...)->get()` stays unchanged; a valid
  write chain such as `->update([...])` stays `WRITES`; directory/method names in strings
  do not count.
- Proof sketch: add the two calls and one plain-class lookalike to the Laravel example;
  run `python3 tools/examples.py --write laravel`; check the two `READS` lines and the
  absence of a link for the lookalike; run the edit check for the example. A second tiny
  task can expand `laravel-model-write` with `insert`, `upsert`, `updateOrCreate`,
  `firstOrCreate`, `increment`, `decrement`, `forceDelete`, `restore`, `truncate`, `sync`,
  `attach`, `detach` and `toggle`.

### 3. Eloquent relationship declarations

**Observed:** 3 probe declarations (`hasMany`, `hasOne`, `belongsTo`), 0 in the example.
Current support: none; model table rules do not inspect relation methods.

**First bounded task candidate:** Record literal relation declarations as model facts.
- Goal: on an Eloquent model, a method whose body returns `$this->hasMany(Post::class)`,
  `$this->hasOne(Profile::class)` or `$this->belongsTo(User::class)` adds a `relation`
  fact to the model node, sorted as `hasMany:Post;hasOne:Profile;belongsTo:User`; no table
  link is invented yet.
- Folders: `support/php/laravel/rules.yaml` (or the model rule table that drives
  `src/languages/php/data/model_calls.blood`), `support/php/laravel/example/`.
- Input: `class User extends Model { public function posts() { return $this->hasMany(Post::class); } public function profile() { return $this->hasOne(Profile::class); } }`.
- Output: `fact User relation = hasMany:Post;hasOne:Profile` in the graph.
- Edge cases: a non-model class with a `hasMany` method gives no fact; a dynamic class
  argument `hasMany($class)` gives no guessed target; `belongsToMany` and morph relations
  stay for a later task; a method with a conflicting non-relation return gives no fact.
- Proof sketch: add the two methods to a model in the Laravel example (or a new model
  file), run `python3 tools/examples.py --write laravel`, and check the sorted `relation`
  fact plus no fact for the plain-class lookalike. Then use the fact in gap 4.

### 4. Eloquent relation query links

**Observed:** 2 probe relation calls (`$user->posts()->get()`,
`$user->posts()->create([])`) and 1 eager `User::with("posts")->get()`; 0 in the example.
Current support: none; eager loading currently links only `app_users`, not `posts`.

**First bounded task candidate:** Link relation calls to the related table.
- Goal: after gap 3 records a literal `relation`, `$user->posts()->get()` gives `READS`
  to `posts` and `$user->posts()->create([])` gives `WRITES` to `posts`;
  `User::with("posts")->get()` gives `READS` to both `app_users` and `posts`.
- Folders: `src/languages/php/data/model_calls.blood` or a small relation module beside it,
  `support/php/laravel/example/`.
- Input: `$user->posts()->get();`, `$user->posts()->create([]);` and
  `User::with("posts")->get();` on a `User` with `posts()` returning
  `$this->hasMany(Post::class)`.
- Output: `RelationCalls.readPosts -READS-> posts`,
  `RelationCalls.writePosts -WRITES-> posts`, and `RelationCalls.eager -READS-> posts`
  alongside the existing `READS-> app_users`.
- Edge cases: a relation on a non-model class gives nothing; `with($name)` and
  `with("unknown")` give no guessed `posts` read; `$user->posts()->delete()` writes
  `posts`; a `belongsTo` relation links the owning target table only when its declaration
  is literal.
- Proof sketch: extend the Laravel example with the relation calls and a plain-class
  lookalike; run `python3 tools/examples.py --write laravel`; inspect every new line to
  ensure no wrong table, then run the example's edit check against a fresh index.

### 5. Eloquent scopes

**Observed:** 1 local `scopeActive` declaration and 2 scope chains in the probe, 0 in the
example. Current coverage is partial: the chain's terminal `get`/`update` already links
the model table because the model rule looks at every chain method; the scope method is
not resolved and global scopes are absent.

**First bounded task candidate:** Resolve local scope calls to `scopeX` methods.
- Goal: `User::active()` and `$user->active()` link `CALLS` to `User.scopeActive` when the
  model declares `scopeActive`; the existing chain `READS`/`WRITES` links stay unchanged;
  a missing scope or a non-model class gives no `CALLS` link.
- Folders: `support/php/laravel/rules.yaml` (a scope-prefix table word if nothing existing
  can say it), `src/languages/php/data/model_calls.blood`, `support/php/laravel/example/`.
- Input: `class User extends Model { public function scopeActive($query) { return $query->where("active", 1); } }` and `User::active()->get();`.
- Output: `ScopeCalls.active -CALLS-> User.scopeActive` plus the existing
  `ScopeCalls.active -READS-> app_users`.
- Edge cases: `Plain::active()` gives no scope call; `User::missing()->get()` keeps only
  the existing model read (no guessed scope method); `$user->active()` resolves the same
  scope; dynamic `User::$method()` gives none; scope body effects are not expanded into
  the caller.
- Proof sketch: add the scope and calls to the Laravel example, run
  `python3 tools/examples.py --write laravel`, check the new `CALLS` line and that the
  existing `READS` line is unchanged; add a plain-class lookalike and check it has no
  `CALLS`. Global scope registration (`addGlobalScope`, `booted`) is the next bounded
  task once local scope resolution is stable.

### 6. Eloquent casts metadata

**Observed:** 2 probe forms (1 `$casts` property, 1 `casts()` method), 0 in the example.
Current support: none; no cast facts or model metadata rules.

**First bounded task candidate:** Emit literal `$casts` facts on models.
- Goal: an Eloquent model with `protected $casts = ["active" => "boolean", "settings" => "array"];`
  gets `fact User casts = active=boolean;settings=array` (keys sorted, deterministic), and
  a non-model class with the same property gets no fact.
- Folders: `support/php/laravel/rules.yaml` and the PHP model field reader
  (`src/languages/php/data/tables.blood` or `model_calls.blood`), `support/php/laravel/example/`.
- Input: `class User extends Model { protected $casts = ["settings" => "array", "active" => "boolean"]; }`.
- Output: `fact User casts = active=boolean;settings=array`.
- Edge cases: a non-model class gives no fact; a dynamic value `$casts[$key]` gives no
  guessed entry; a model without `$casts` gives no empty fact; a `casts()` method is a
  separate follow-up task until Laravel's property/method merge rule is checked in a real
  repository; cast classes are recorded only when their literal class name is certain.
- Proof sketch: add the model property and a plain-class lookalike to the Laravel
  example, run `python3 tools/examples.py --write laravel`, check the exact sorted fact
  and its absence for the lookalike; then add the `casts()` method form with the same
  fact shape in a second task.

### 7. Eloquent model metadata facts

**Observed:** 0 in the example and 0 in the probe; not exercised, so frequency in real
projects is not known. Current support: none; the model table rule reads only `$table`.

**First bounded task candidate:** Record literal model metadata facts.
- Goal: on an Eloquent model, literal `$fillable`, `$guarded`, `$hidden`, `$appends`,
  `$with` arrays and literal `$primaryKey`, `$timestamps`, `$connection` values add
  deterministic facts on the model node (for example `fact User fillable = email;name`).
- Folders: `support/php/laravel/rules.yaml`, `src/languages/php/data/tables.blood`,
  `support/php/laravel/example/`.
- Input: `class User extends Model { protected $fillable = ["name", "email"]; protected $hidden = ["password"]; }`.
- Output: `fact User fillable = email;name` and `fact User hidden = password`.
- Edge cases: non-model class gives nothing; dynamic arrays/values give no guessed fact;
  a model without a property gives no empty fact; `$table` behavior and existing table
  nodes do not change.
- Proof sketch: add the properties and a plain-class lookalike to the Laravel example;
  run `python3 tools/examples.py --write laravel`; check the sorted facts, absence for the
  lookalike, and that the table/read/write lines are unchanged. This is lower priority
  than gaps 1-6 because no current graph question reads these facts.

## Open

- No public Laravel repository is present in the workspace, so frequencies are bounded
  source-probe counts, not representative project prevalence. Recheck gap order on a
  public Laravel application before opening a full wave of tasks.
- Raw `DB::select`/`DB::statement`, global scopes, `belongsToMany`/morph relations,
  relation property access, `casts()` method merging and custom cast classes were not
  exercised by the sample and are left for later bounded checks.
- No program, support rule or example is changed by this check.
