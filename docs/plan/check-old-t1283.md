# Check on real Laravel projects: fields, validation, access, wiring and views against old grafel

Checked 2027-01-01 against `bookstack`, `koel` and `monica` in
`~/Developer/grafel-work/corpora/`. The present program indexes all three
(`./grafel index`, graph.db in the temporary folder `$T` named below). Counts are
source counts from `app/`, `routes/`, `bootstrap/`, `database/migrations/` and
`resources/views/` (Blade auth directives; tests, vendor and node_modules
excluded), never from the graph. "In the graph" is
read from each project's present `graph.db`.

Old claims come from `old-grafel/docs/coverage/detail/lang.php.framework.laravel.md`
(`dto_extraction`, `request_validation`, `auth_coverage`, `middleware_coverage`,
`rate_limit_stamping`, `di_binding_extraction`, `di_injection_point`,
`view_rendering`). Its `### Data` section is empty, so `relationship_extraction`
and `migration_schema_ops` are taken from
`old-grafel/docs/coverage/detail/lang.php.orm.eloquent.md`: relationship
extraction is `full` there and migration schema ops is `missing`.

Counting rules:
- **dto_extraction**: one FormRequest descendant (direct or through a local base)
  and one literal field key line inside its `rules()` method. Rule values that
  are arrays count as one field key line; `authorize`/`messages`/`prepareForValidation`
  hooks are separate in the detailed form (not in the table total).
- **request_validation**: one Laravel validation site in main app code:
  `$request->validate(...)`, `$request->validateWithBag(...)`,
  `$this->validate($request, ...)`, `$this->validate([...])` inside a FormRequest,
  `Validator::make(...)`, or a `prepareForValidation()` declaration. Custom
  `$this->validate()` Action methods in monica and the OIDC token validator in
  bookstack are lookalikes and are not counted.
- **auth_coverage**: one auth site: an auth/guest/guard:/role:/can:/permission:/mfa-setup
  middleware entry (including `Permission::...->middleware()`), a Gate call, an
  `$this->authorize` call, a Policy class, a Policy action method, a Blade
  `@can/@cannot/@auth/@guest` directive, an `auth()` helper or `Auth::` call, or
  a `HasApiTokens` trait use.
- **middleware_coverage**: one middleware site: a middleware class with
  `handle(...Closure $next)`, one class reference in a Kernel array or in Laravel
  11+ `bootstrap/app.php` `withMiddleware`, or one route/controller
  `middleware(...)`/`withoutMiddleware(...)` attachment call.
- **rate limit stamping**: one `throttle:` middleware reference (attachment or
  exclusion) or one `RateLimiter::for` registration.
- **di_binding_extraction**: one container binding call
  (`$this->app|app()|App|$app` with `bind|singleton|scoped|instance`).
- **di_injection_point**: one class-typed constructor parameter (promoted or
  plain; scalar/builtin types excluded), including inherited-looking constructor
  argument lists as written in each class.
- **view_rendering**: one literal `view('...')` / `View::make('...')` call;
  dynamic/concatenated arguments are counted separately.
- **relationship_extraction**: one `$this->hasOne|hasMany|belongsTo|belongsToMany|morphTo|morphMany|morphOne|morphToMany|hasManyThrough|hasOneThrough|morphedByMany(` declaration.
- **migration_schema_ops**: one `Schema::create|table|drop|dropIfExists|rename(...)`
  call or one `$table->...(` Blueprint call in `database/migrations/`.

Graph facts and links have no validation, auth, middleware, rate, DI,
relationship, view or migration keys or kinds in any of the three projects:
`fact` has none of those keys and `src/link/lean/part.blood:214-216` has no
`BINDS`, `INJECTED_INTO` or `RENDERS` link kind. Existing graph structure is
generic: endpoint nodes (347/271/850), handler `IMPLEMENTS` links (347/200/844),
`field` rows (2671/5704/7289), model-to-table `MAPS_TO` links (38/25/106) and
table nodes (32/25/106). None of the ten abilities has a graph fact or link.

## Table at the top

Numbers in "In the source" are total (bookstack/koel/monica).

| Ability (old status) | In the source | In the graph | Verdict |
|---|---:|---:|---|
| `dto_extraction` (full) | 117 FormRequest classes, 265 rule-key lines (0/0; 115/238; 2/27); 0 scalar-string rule values, 253 array-valued, 12 other expression values | 0 rule facts/fields; FormRequest classes exist only as generic type nodes | **missing** |
| `request_validation` (full) | 774 validation sites (78/9/687) | 0 validation facts/links | **missing** |
| `auth_coverage` (full) | 292 auth sites (61/141/90) | 0 guard/auth facts/links on endpoints | **missing** |
| `middleware_coverage` (full) | 345 sites: 53 middleware classes + 73 registrations + 219 attachments (classes 14/15/24, registrations 27/16/30, attachments 47/26/146) | 0 middleware facts/chains | **missing** |
| `rate_limit_stamping` (full) | 81 sites: 70 `throttle:` references + 11 `RateLimiter::for` (12/5/64) | 0 rate facts/links | **missing** |
| `di_binding_extraction` (partial) | 30 binding calls (10/13/7); 9 are literal two-class pairs (3/1/5) | 0 binding links/facts; no `BINDS` kind | **missing** |
| `di_injection_point` (partial) | 2687 class-typed constructor parameters (361/828/1498) | 0 injection links/facts; promoted properties appear only as raw `field` rows | **missing** |
| `view_rendering` (full) | 350 literal render calls + 6 dynamic calls (125/5/220 literal; 1/0/5 dynamic) | 0 `RENDERS`/template links/nodes | **missing** |
| `relationship_extraction` (full, Eloquent doc) | 563 relation declarations (85/69/409) | 0 relation facts/links; only model-to-table `MAPS_TO` exists | **missing** |
| `migration_schema_ops` (missing, Eloquent doc) | 3660 operations: 710 `Schema::` calls + 2950 Blueprint calls (940/778/1942) | 0 migration schema facts/links; 18/19/25 migration-created tables are absent from the graph | **missing** (new lacks the partial migration extraction the old code already had; old status was `missing`) |

No ability occurs fewer than five times in these three projects (the smallest is
30 binding calls), so every gap below gets a proposal.

## Answers to the questions

**Which rules guard the fields of `POST /books`?**
The BookStack route is `POST /books/` at `bookstack/routes/web.php:68` (inside
`Route::middleware('auth')->group(...)`, line 34). It calls
`BookController::store` (`bookstack/app/Entities/Controllers/BookController.php:90`).
Before validation it calls `$this->checkPermission(Permission::BookCreateAll)`
line 92. The fields are guarded inline, not by a FormRequest:

- `name` => `['required', 'string', 'max:255']` (line 94)
- `description_html` => `['string', 'max:2000']` (line 95)
- `image` => `array_merge(['nullable'], $this->getImageValidationRules())` (line 96);
  the helper is `bookstack/app/Http/Controller.php:164-167`:
  `['image_extension', 'mimes:jpeg,png,apng,gif,webp,avif', 'max:' . (config('app.upload_limit') * 1000)]`
- `tags` => `['array']` (line 97)
- `default_template_id` => `['nullable', 'integer']` (line 98)

Graph: the endpoint node `http:POST:/books/` exists (line 68) and has one
`IMPLEMENTS` link from `store` (line 90, parameter types `Request;?string` in its
`extra`), with only `calls left out = 1` as a fact. It has no validation rule
facts, no `Permission::BookCreateAll` check, and no auth fact, so it cannot answer
which rules guard the fields.

**Which middleware runs before it?**
BookStack uses `app/Http/Kernel.php`. For `POST /books/` the order is the global
stack (`Kernel.php:15-20`): `PreventRequestsDuringMaintenance`, `ValidatePostSize`,
`TrimStrings`, `TrustProxies`, `PreventResponseCaching`; then the `web` group
(`Kernel.php:29-40`): `ApplySecurityHeaders`, `EncryptCookies`,
`AddQueuedCookiesToResponse`, `StartSessionExtended`, `ShareErrorsFromSession`,
`PreventRequestForgery`, `CheckEmailConfirmed`, `RunThemeActions`, `Localization`,
`ClearPerRequestCaches`; then the route group `auth` (`routes/web.php:34`), which
is alias `BookStack\Http\Middleware\Authenticate` (`Kernel.php:57`). The controller
constructor (`BookController.php:28-34`) has no `$this->middleware` call; the
permission check at line 92 is ordinary controller code, not middleware.
Graph: there is no middleware chain or middleware/auth fact on the endpoint; it
cannot answer this.

**Which controller renders a template?**
BookStack `BookController::index` returns `view('books.index')`
(`BookController.php:57`), `show` returns `view('books.show')` (line 141); Koel
`IndexController` returns `view('index')` (`koel/app/Http/Controllers/IndexController.php:25`);
Monica `SettingsController` returns `view('app.settings.index')`
(`monica/app/Http/Controllers/App/Settings/SettingsController.php:21`). Graph: the
handler links exist (`GET /books/` -> `index`), but there is no `RENDERS` link and
no template node, so the graph cannot answer which template a controller renders.

**What a model belongs to?**
BookStack `SocialAccount::user()` returns `$this->belongsTo(User::class)`
(`bookstack/app/Access/SocialAccount.php:26`); Koel `SongAnalysis::song()` returns
`$this->belongsTo(Song::class)` (`koel/app/Models/SongAnalysis.php:38`); Monica
`KnowledgeNote::knowledgeFolder()` returns
`$this->belongsTo(KnowledgeFolder::class, 'knowledge_folder_id')`
(`monica/app/Models/KnowledgeNote.php:67`). Graph: it can give the model's table
through `MAPS_TO` (38/25/106 model links) and model reads/writes, but it has no
relation fact or target link, so it cannot answer what a model belongs to.

## Ranked gaps (most frequent first)

All sampled places below are misses because the graph has zero facts/links for
the ability. Generic class/function/field nodes may exist at a place, but not the
claimed ability data.

1. **migration_schema_ops (3660 operations, old status also `missing`).**
   Examples: `bookstack/database/migrations/2019_08_17_140214_add_user_invites_table.php:15`
   (`$table->increments('id')`) and
   `monica/database/migrations/2026_12_06_000000_create_support_reply_drafts_table.php:21`
   (`$table->id()->comment('primary key')`), plus `Schema::table` at
   `bookstack/database/migrations/2025_04_18_215145_add_content_refs_and_archived_to_comments.php:25`;
   18/19/25 migration-created tables are missing from the three graphs. Proposal:
   add Laravel migration rules for `Schema::create/table/drop/rename` and
   Blueprint column/foreign-id calls to emit table/column facts and
   `MODIFIES_TABLE` links that join model table nodes.
2. **di_injection_point (2687 class-typed constructor parameters).**
   Examples: `bookstack/app/Entities/Controllers/BookController.php:29-33` (five
   promoted constructor services: `ShelfContext`, `BookRepo`, `BookQueries`,
   `EntityQueries`, `BookshelfQueries`) and
   `koel/app/Http/Controllers/API/Auth/TwoFactor/RegenerateRecoveryCodesController.php:16`
   (`TwoFactorAuthenticator`), none linked to their owning class. Proposal: emit
   one `INJECTED_INTO` link/fact from each class-typed constructor parameter
   (including promoted properties, with line) to the class that declares it.
3. **request_validation (774 validation sites).**
   Examples: `bookstack/app/Entities/Controllers/BookController.php:93-99`
   (`$this->validate($request, [...])` with five fields) and
   `monica/app/Http/Controllers/Api/GroupLifeEventController.php:91`
   (`$request->validate([...])`), with no rule-key facts. Proposal: emit
   validation-rule facts for Laravel validate calls and FormRequest rules,
   keeping field name, rule literals (including array rules), and hook facts.
4. **relationship_extraction (563 relation declarations).**
   Examples: `bookstack/app/Access/SocialAccount.php:26`
   (`$this->belongsTo(User::class)`) and
   `koel/app/Models/Podcast.php:83`
   (`$this->hasMany(Episode::class)->orderByDesc('created_at')`), plus
   `monica/app/Models/KnowledgeNote.php:67`
   (`$this->belongsTo(KnowledgeFolder::class, 'knowledge_folder_id')`). Proposal:
   emit a relation fact/link from each Eloquent model to the related model/table
   for `belongsTo`/`hasMany`/`hasOne`/`belongsToMany`/morph relations, with the
   literal foreign key when present.
5. **view_rendering (350 literal render calls).**
   Examples: `bookstack/app/Entities/Controllers/BookController.php:57`
   (`view('books.index')`) and
   `monica/app/Http/Controllers/App/Settings/SettingsController.php:21`
   (`view('app.settings.index')`); 6 dynamic/concatenated calls (1/0/5) are
   correctly outside a literal rule. Proposal: emit a `RENDERS` link from the
   enclosing function to a shared template node named by the dot-to-slash
   normalized view path, dropping dynamic names as the old claim says.
6. **middleware_coverage (345 sites).**
   Examples: `koel/bootstrap/app.php:73-78` (six aliases in `withMiddleware`,
   including `'auth' => Authenticate::class`) and
   `monica/bootstrap/app.php:73-88` (17 aliases in `withMiddleware`); also
   `bookstack/routes/web.php:34` (`Route::middleware('auth')->group(...)`) and
   `monica/routes/ai.php:29` (`->withoutMiddleware('throttle:api')`). Proposal:
   record middleware facts for Kernel arrays and Laravel 11+
   `bootstrap/app.php` `withMiddleware` registrations plus route/controller
   attachments/exclusions, and attach the ordered chain to each endpoint.
7. **auth_coverage (292 auth sites).**
   Examples: `monica/routes/api.php:224`
   (`->middleware(['auth:sanctum,api', 'api.token'])`) and
   `koel/app/Http/Controllers/API/RadioStationController.php:44`
   (`$this->authorize('update', $station)`); BookStack also guards with
   `Permission::BookCreateAll` (`BookController.php:92`), and Koel/Monica have
   Policy classes/methods. Proposal: attach guard/role/action facts to endpoints
   from route/controller/FormRequest auth middleware, Gate/Policy/authorize
   calls and Blade directives, leaving dynamic expressions unknown rather than
   guessing.
8. **dto_extraction (265 FormRequest rule-key lines, 117 classes).**
   Examples: `koel/app/Http/Requests/API/Playlist/PlaylistUpdateRequest.php:34-41`
   (array-valued rule keys including `description`, `rules`, `cover`) and
   `monica/app/Http/Requests/SaveFieldValuesRequest.php:70-86`
   (`array_merge([...], FieldValueRules::for(...))` with 18 literal keys and
   hooks at lines 27, 38, 91, 131). Proposal: follow local FormRequest base
   classes and extract array-valued field rules, rule objects and
   authorize/messages/prepareForValidation hooks, keeping the existing typed
   property/promoted-parameter `field` rows.
9. **rate_limit_stamping (81 sites).**
   Examples: `bookstack/routes/web.php:359` (`->middleware('throttle:public')`)
   with named limiter registration `bookstack/app/App/Providers/RouteServiceProvider.php:85`
   (`RateLimiter::for('public', ...)`), and `monica/routes/auth.php:48`
   (`->middleware('throttle:6,1')`) with
   `monica/app/Providers/AppServiceProvider.php:367` (`RateLimiter::for('api', ...)`).
   Proposal: resolve numeric `throttle:rate,window` and named `throttle:name`
   against `RateLimiter::for` registrations (or keep the name and omit the
   unresolved rate) and propagate group limits to routed endpoints.
10. **di_binding_extraction (30 binding calls, 9 literal pairs).**
    Examples: `bookstack/bootstrap/app.php:29-43` (three singleton contract
    bindings) and `monica/app/Providers/AppServiceProvider.php:127-130`
    (`bind(BaseVerifyPasskey::class, VerifyPasskey::class)` plus three singleton
    response-contract pairs); Koel has one literal pair at
    `koel/app/Providers/AppServiceProvider.php:89`. Proposal: emit a `BINDS`
    link/fact from abstract token to implementation for literal two-class
    container `bind/singleton/scoped/instance` calls and record the lifetime,
    skipping closure/dynamic forms.

## Sampled places (ten at random per ability, `random.seed(1283)`)

Every listed place is a miss.

- **dto_extraction** (10 of 265 rule-key lines): `koel/app/Http/Requests/API/Playlist/PlaylistUpdateRequest.php:36` (`description`), `koel/app/Http/Requests/Subsonic/CreateInternetRadioStationRequest.php:22` (`name`), `koel/app/Http/Requests/API/Embed/ResolveEmbedRequest.php:24` (`embeddable_type`), `koel/app/Http/Requests/API/ResetPasswordRequest.php:20` (`email`), `koel/app/Http/Requests/API/Tag/TagUpdateRequest.php:17` (`name`), `koel/app/Http/Requests/Subsonic/UpdatePlaylistRequest.php:30` (`playlistId`), `koel/app/Http/Requests/Subsonic/GetPodcastsRequest.php:19` (`includeEpisodes`), `koel/app/Http/Requests/API/Auth/Passkey/PasskeyLoginRequest.php:20` (`login_token`), `koel/app/Http/Requests/Subsonic/GetAlbumList2Request.php:31` (`size`), `koel/app/Http/Requests/Subsonic/GetAlbumList2Request.php:34` (`toYear`).
- **request_validation** (10 of 774): `monica/app/Http/Controllers/Api/GroupLifeEventController.php:91`, `monica/app/Mcp/Tools/SetSmartListView.php:35`, `monica/app/Http/Controllers/Api/Admin/SupportNoteController.php:25`, `monica/app/Mcp/Tools/DeletePossessionField.php:34`, `monica/app/Http/Controllers/App/Vaults/ContactRhythmSnoozeController.php:28`, `monica/app/Http/Controllers/Api/ContactTemplateController.php:30`, `monica/app/Mcp/Tools/SetPossessionValues.php:34`, `monica/app/Http/Controllers/Api/KeepInTouchLaneController.php:31`, `monica/app/Mcp/Tools/CreateGroupNote.php:43`, `monica/app/Http/Controllers/App/Vaults/KnowledgeNoteTaskController.php:23`.
- **auth_coverage** (10 of 292): `monica/app/Policies/AccountExportPolicy.php:16` (Policy class), `monica/app/Policies/ContactPolicy.php:34` (Policy method), `koel/app/Http/Resources/SongResource.php:116` (`auth()` helper), `koel/app/Http/Controllers/API/RadioStationController.php:44` (`authorize`), `monica/app/Policies/KnowledgeListColumnPolicy.php:18` (Policy method), `bookstack/app/Access/Controllers/Saml2Controller.php:15` (`guard:saml2`), `koel/app/Http/Controllers/API/MediaBrowser/FetchFolderSongsController.php:19` (`authorize`), `koel/app/Services/SearchService.php:44` (`auth()` helper), `koel/app/Http/Controllers/API/Auth/Passkey/PasskeyController.php:39` (`authorize`), `koel/routes/web.base.php:48` (`middleware('auth')`).
- **middleware_coverage** (10 of 345): `bookstack/app/Access/Controllers/ForgotPasswordController.php:15` (attachment `guest`), `monica/routes/administrator.php:89` (attachment `changelog`), `bookstack/app/Http/Kernel.php:32` (registration), `bookstack/app/Http/Kernel.php:47` (registration), `monica/bootstrap/app.php:58` (registration `replace`), `monica/routes/api.php:716` (attachment `flag:groups`), `monica/routes/auth.php:121` (`withoutMiddleware('web')`), `bookstack/app/Http/Middleware/ClearPerRequestCaches.php:22` (middleware class), `koel/routes/web.base.php:87` (attachment `throttle:10,1`), `monica/bootstrap/app.php:95` (registration `web append`).
- **rate_limit_stamping** (10 of 81): `bookstack/routes/web.php:359` (`throttle:public`), `monica/routes/api.php:298` (`throttle:testimonials`), `monica/routes/api.php:297` (`throttle:testimonials`), `monica/routes/web.php:985` (`throttle:20,1`), `monica/routes/ai.php:23` (`throttle:10,1`), `monica/routes/api.php:735` (`throttle:20,1`), `monica/routes/auth.php:150` (`throttle:6,1`), `bookstack/routes/web.php:380` (`throttle:public`), `monica/routes/auth.php:101` (`throttle:6,1`), `monica/app/Providers/AppServiceProvider.php:397` (`RateLimiter::for('passkey', ...)`).
- **di_binding_extraction** (10 of 30): `bookstack/bootstrap/app.php:34` (`singleton`), `monica/app/Providers/AppServiceProvider.php:127` (`bind`), `bookstack/app/App/Providers/TranslationServiceProvider.php:45` (`singleton`), `bookstack/app/App/Providers/AuthServiceProvider.php:69` (`singleton`), `koel/app/Providers/ObjectStorageServiceProvider.php:13` (`bind`), `koel/app/Providers/SongStorageServiceProvider.php:23` (`bind`), `koel/app/Providers/AppServiceProvider.php:91` (`bind`), `koel/app/Providers/AppServiceProvider.php:113` (`bind`), `koel/app/Providers/ITunesServiceProvider.php:12` (`singleton`), `monica/app/Providers/AppServiceProvider.php:130` (`singleton`).
- **di_injection_point** (10 of 2687): `monica/app/Actions/ActivateEntityType.php:24` (`User`), `monica/app/Actions/RemoveChannelSetup.php:26` (`User`), `monica/app/Actions/DemoteFullContact.php:25` (`User`), `monica/app/Actions/UpdatePossessionPosition.php:28` (`Possession`), `monica/app/Actions/CreateManualReminder.php:41` (`User`), `koel/app/Http/Controllers/API/Auth/TwoFactor/RegenerateRecoveryCodesController.php:16` (`TwoFactorAuthenticator`), `koel/app/Http/Controllers/Subsonic/GetStarred2Controller.php:22` (`SongRepository`), `monica/app/ViewModels/Admin/OverviewViewModel.php:32` (`User`), `monica/app/Actions/UpdateValueList.php:29` (`ValueList`), `monica/app/ViewModels/Vaults/KnowledgeNoteViewModel.php:27` (`KnowledgeNote`).
- **view_rendering** (10 of 350 literal calls): `monica/app/Http/Controllers/App/Vaults/ContactController.php:97` (`app.vaults.contacts.index`), `monica/app/Http/Controllers/App/Admin/InstanceSettingController.php:26` (`app.admin.configuration.index`), `monica/app/Http/Controllers/App/Vaults/PossessionMaintenanceRecordController.php:32` (`app.vaults.possessions.maintenance`), `monica/app/Http/Controllers/App/Vaults/SmartListController.php:49` (`app.vaults.fields.choices`), `bookstack/app/Entities/Controllers/RecycleBinController.php:96` (`settings.recycle-bin.destroy`), `monica/app/Http/Controllers/App/Vaults/PossessionLoanController.php:35` (`app.vaults.possessions.loans`), `bookstack/app/Exports/ExportFormatter.php:96` (`exports.page`), `monica/app/Http/Controllers/App/Vaults/EntityController.php:177` (`app.vaults.entities.form`), `monica/app/Http/Controllers/App/Vaults/FieldChoiceController.php:25` (`app.vaults.fields.choices`), `monica/app/Http/Controllers/App/Vaults/VaultReminderController.php:58` (`app.vaults.reminders.history`).
- **relationship_extraction** (10 of 563): `monica/app/Models/Account.php:439` (`hasOne`), `monica/app/Models/Section.php:134` (`belongsTo`), `monica/app/Models/PossessionMaintenanceRecord.php:130` (`belongsTo`), `monica/app/Models/SectionVersion.php:153` (`belongsTo`), `koel/app/Models/Concerns/Users/HasUserRelationships.php:49` (`belongsToMany`), `monica/app/Models/Contact.php:465` (`belongsTo`), `monica/app/Models/AgentFeedbackNote.php:66` (`belongsTo`), `monica/app/Models/RelationshipType.php:150` (`hasMany`), `monica/app/Models/MarketplaceListing.php:151` (`morphTo`), `monica/app/Models/Possession.php:406` (`belongsToMany`).
- **migration_schema_ops** (10 of 3660): `monica/database/migrations/2026_12_06_000000_create_support_reply_drafts_table.php:21` (`$table->id`), `bookstack/database/migrations/2019_08_17_140214_add_user_invites_table.php:15` (`$table->increments`), `monica/database/migrations/2026_10_18_000001_create_account_imports_table.php:25` (`$table->foreignIdFor`), `monica/database/migrations/2026_10_27_000000_create_possession_transactions_table.php:29` (`$table->string`), `monica/database/migrations/2026_11_11_000001_create_support_messages_table.php:28` (`$table->timestamps`), `bookstack/database/migrations/2025_04_18_215145_add_content_refs_and_archived_to_comments.php:25` (`Schema::table`), `bookstack/database/migrations/2015_11_26_221857_add_entity_indexes.php:23` (`$table->index`), `monica/database/migrations/2026_08_14_000000_create_share_links_table.php:43` (`$table->unsignedInteger`), `koel/database/migrations/2025_05_15_172148_create_audits_table.php:19` (`$table->unsignedBigInteger`), `monica/database/migrations/2026_09_25_000000_create_oauth_clients_table.php:19` (`$table->uuid`).

## Old claims that its own code does not hold

- **`dto_extraction` full does not hold.** In
  `old-grafel/internal/custom/php/laravel_authval.go`,
  `lrValFormRequestClass` matches only a class whose direct parent is
  `FormRequest`: in koel 114 of 115 FormRequest classes descend through a local
  base (`Request`, `BaseRequest`, `API\Request`), so only the abstract base is
  recognised. `lrValRuleEntry` requires a quoted scalar rule value
  (`'field' => 'required|...'`); in these projects the 265 rule-key lines have
  `0` quoted scalar values and `265` array/multiline values, so the old extractor
  emits 0 `validation_rule` entities. `lrValRuleEntryArray` is defined but never
  used.
- **`request_validation` full does not hold.** The old code extracts per-field
  rules only for `$request->validate([` with quoted scalar values: BookStack
  has 74 `$this->validate($request, [...])` sites where it emits only a marker
  (`laravel:this_validate`) and no rules, `$request->validate($rules)` at
  `bookstack/app/Access/Controllers/LoginController.php:167` is not matched
  at all, Monica has 18 `validateWithBag` sites not matched, and array-valued
  rule keys (253 of 265) are skipped by `lrValRuleEntry`.
- **`auth_coverage` full does not hold in the checked-in extractor.**
  `laravel_authval.go` route regex matches `auth` or `auth:word` only; it misses
  `auth:sanctum,api` (3 Monica routes) and the `guest`/`guard:`/`role:`/`can:`/`permission:`
  forms (BookStack has 7 `guest`, 8 `guard:*`, 10 `Permission::` entries; no
  role/can/permission regex exists in the file). `auth()`/`Auth::` emit one
  entity at line 1 per matching file, not per call. The cited
  `internal/authposture/laravel.go` and `internal/engine/http_endpoint_php_auth.go`
  are not present in the old-grafel snapshot, so the per-endpoint posture half
  cannot be checked from its code.
- **`middleware_coverage` full does not hold.** The old code parses only
  `app/Http/Kernel.php` arrays; koel and monica are Laravel 13 and have no
  `Kernel.php`, registering middleware in `bootstrap/app.php` `withMiddleware`
  (16 and 30 class references/aliases), all missed. `lrMwGroupMiddleware` is
  defined but never called; `lrMwRouteAttach` only matches `->middleware(...)`
  (not static `Route::middleware('throttle...')`), and `withoutMiddleware([...])`
  array form (`bookstack/routes/web.php:367`) is not matched by its string-only
  pattern.
- **`rate_limit_stamping` full contradicts its own note.** The registry note
  says a named limiter `throttle:api` is honest-partial with its rate omitted,
  yet the status is `full`. In these projects BookStack has 9 named `throttle:`
  references (public, exports) and 0 numeric, Monica has 15 named and 41 numeric
  plus 8 `RateLimiter::for` registrations; the checked-in snapshot has only the
  generic `route_apply_middleware:throttle:...` entity in
  `laravel_authval.go`, not the cited `internal/engine/http_endpoint_php_ratelimit.go`
  or endpoint rate properties.
- **`di_binding_extraction` partial holds only for its literal-pair subset.**
  Its comment promises `App::bind(...)`, but `reLaravelBindClass` is
  `(?:\$this->app|app\(\)|App|\$app)->(bind|singleton|scoped)`, which requires
  `App->`, not `App::`; in these projects only 9 of 30 binding calls are literal
  two-class pairs (3/1/5), and the remaining 21 closure/string/one-arg calls are
  outside its stated partial scope.
- **`di_injection_point` partial overstates autowiring.** `di_graph.go` emits
  `INJECTED_INTO` for every class-typed constructor parameter of every class
  with a constructor, with no container/service check; that covers 2687
  parameters in these projects, including mailables, view models and DTOs, so
  the old graph cannot distinguish container-injected services from ordinary
  constructor-only classes.
- **`view_rendering` full is consistent with its code** for literal
  `view('...')` and `View::make('...')`: 350 literal calls match its shape and
  6 dynamic/concatenated calls are dropped as its note says; no counterexample
  found in the three projects.
- **`relationship_extraction` full does not hold.** Its Eloquent regex requires
  `public function name() { return $this->rel(...)` directly. It matches only
  553 of 563 source relation declarations: it misses 9 of 85 BookStack
  declarations that assign to `$relation` then return (`Comment.php:63`,
  `Role.php:43`, `Chapter.php:32`, `Page.php:89,115`, `Entity.php:216,234,245`,
  `Bookshelf.php:31`) and 1 of 409 Monica declarations (`Contact.php:653`,
  `morphToMany`, absent from its regex list). Its comment says `'User'` string
  arguments are accepted, but `elqRelatedModelRe` only matches `::class`.
- **`migration_schema_ops` is `missing` in the old registry, but its Eloquent
  code already extracts some migration data**: `orm_data.go` matches
  `Schema::create/table/drop`, `up`/`down`, Blueprint column names and foreign
  keys into `SCOPE.Operation`/`SCOPE.Schema` entities; what it lacks is the
  schema-op/target link the capability names. The present program extracts
  neither those migration columns nor the 18/19/25 migration-created tables.

## Commands (every number)

The Python script below is the exact counting/sampling script run from the
repository root against the three corpora; its printed counts and samples are
quoted above. Graph counts follow in shell commands.

```sh
. tools/env.sh
T=/private/var/folders/6f/1pcqcm250bg1zc4w6yx1x5fm0000gn/T/opencode/t1283
C=~/Developer/grafel-work/corpora
GRAFEL_METRICS=0 ./grafel index ~/Developer/grafel-work/corpora/bookstack $T/bookstack
GRAFEL_METRICS=0 ./grafel index ~/Developer/grafel-work/corpora/koel $T/koel
GRAFEL_METRICS=0 ./grafel index ~/Developer/grafel-work/corpora/monica $T/monica

# fact counts for all ten abilities (every project prints 0)
for p in bookstack koel monica; do
  echo "== $p"
  sqlite3 $T/$p/graph.db "select count(*) from fact where key in ('validation-rule','validation','rule','valid','auth','guard','middleware','middleware-chain','rate-limit','rate_limit','throttle','binding','binds','inject','injected','injection','relation','relationship','renders','template','migration','schema','column');" # 0
  sqlite3 $T/$p/graph.db "select count(*) from node where kind=7;" # 347 / 271 / 850
  sqlite3 $T/$p/graph.db "select count(*) from link l join node s on s.id=l.src join node d on d.id=l.dst where l.kind=4 and d.kind=7;" # 347 / 200 / 844
  sqlite3 $T/$p/graph.db "select count(*) from field;" # 2671 / 5704 / 7289
  sqlite3 $T/$p/graph.db "select count(*) from link l join node s on s.id=l.src join node d on d.id=l.dst where l.kind=9 and s.kind=3 and d.kind=9;" # 38 / 25 / 106
  sqlite3 $T/$p/graph.db "select count(*) from node where kind=9;" # 32 / 25 / 106
done

grep -n 'link_kinds' -A3 src/link/lean/part.blood
# lists CALLS..REQUESTS; BINDS, INJECTED_INTO and RENDERS do not exist as link kinds

# POST /books/ in bookstack graph
sqlite3 $T/bookstack/graph.db "select id,kind,name,line,extra from node where name='http:POST:/books/';" # 11129|7|http:POST:/books/|68|laravel-route-post
sqlite3 $T/bookstack/graph.db "select s.kind,s.name,s.line,fi.path,l.kind,d.kind,d.name from link l join node s on s.id=l.src join node d on d.id=l.dst left join file fi on fi.node=s.file where d.name='http:POST:/books/';" # 4|store|90|app/Entities/Controllers/BookController.php|4|7|http:POST:/books/
sqlite3 $T/bookstack/graph.db "select f.key,f.value from fact f join node n on n.id=f.subject join file fi on fi.node=n.file where fi.path='app/Entities/Controllers/BookController.php' and n.name='store';" # calls left out|1

# direct FormRequest classes (used in old-claims section)
for p in bookstack koel monica; do
  grep -rnE '^[[:space:]]*(abstract[[:space:]]+|final[[:space:]]+)?class[[:space:]]+[A-Za-z0-9_]+[[:space:]]+extends[[:space:]]+FormRequest\b' $C/$p/app --include='*.php' | wc -l
done # 0 / 1 / 2

# migration-created tables absent from each graph
python3 - <<'PY'
import os,re,sqlite3
T='/private/var/folders/6f/1pcqcm250bg1zc4w6yx1x5fm0000gn/T/opencode/t1283'
for name,root in {'bookstack':'/Users/cajasmota/Developer/grafel-work/corpora/bookstack','koel':'/Users/cajasmota/Developer/grafel-work/corpora/koel','monica':'/Users/cajasmota/Developer/grafel-work/corpora/monica'}.items():
    tables=set()
    for dp,dirs,fs in os.walk(os.path.join(root,'database/migrations')):
        for f in fs:
            if f.endswith('.php'):
                s=open(os.path.join(dp,f),encoding='utf-8',errors='ignore').read()
                tables|=set(re.findall(r"Schema::create\s*\(\s*['\"]([^'\"]+)['\"]",s))
    db=sqlite3.connect(os.path.join(T,name,'graph.db'))
    graph=set(r[0] for r in db.execute('select name from node where kind=9'))
    print(name,len(tables),len(graph),len(tables-graph))
PY
# bookstack 47 32 18 / koel 44 25 19 / monica 128 106 25

# validation call forms behind 78/9/687 (plus one $this->validate([...]) in
# monica SaveLifeEventRequest.php:90 counted by the script)
for p in bookstack koel monica; do
  echo "== $p"
  for pat in '\$request->validate\(' '\$request->validateWithBag\(' '\$this->validate\(\s*\$request\s*,' 'Validator::make\(' 'function[[:space:]]+prepareForValidation\('; do
    printf '%s ' "$pat"; grep -rnE "$pat" $C/$p/app --include='*.php' | wc -l
  done
done
# bookstack: 2 0 74 2 0; koel: 0 0 0 2 7; monica: 662 18 0 5 1

```

```python
# exact collect.py used for every source count and the seeded samples
# (paths fixed to the three corpora); run as: python3 collect.py
import os,re,random,json
ROOTS={'bookstack':'/Users/cajasmota/Developer/grafel-work/corpora/bookstack','koel':'/Users/cajasmota/Developer/grafel-work/corpora/koel','monica':'/Users/cajasmota/Developer/grafel-work/corpora/monica'}
def mask(txt):
    out=[]; i=0; n=len(txt); q=None; esc=False
    while i<n:
        ch=txt[i]
        if q:
            if ch=='\n': out.append('\n')
            elif esc: out.append(' '); esc=False
            elif ch=='\\': out.append(' '); esc=True
            elif ch==q: out.append(ch); q=None
            else: out.append(' ')
        else:
            if ch in "'\"": q=ch; out.append(ch)
            elif txt.startswith('//',i):
                while i<n and txt[i]!='\n': out.append(' '); i+=1
                continue
            elif txt.startswith('/*',i):
                while i<n and not txt.startswith('*/',i): out.append('\n' if txt[i]=='\n' else ' '); i+=1
                out.append('  '); i+=2; continue
            else: out.append(ch)
        i+=1
    return ''.join(out)
def php_files(root,subs=('app',)):
    fs=[]
    for sub in subs:
        for dp,dirs,files in os.walk(os.path.join(root,sub)):
            dirs[:]=[d for d in dirs if d not in ('vendor','node_modules','tests','.git','storage','public')]
            for f in sorted(files):
                if f.endswith('.php'): fs.append(os.path.join(dp,f))
    return fs
def call_args(s,open_idx):
    i=open_idx+1; depth=1; q=None; esc=False
    while i<len(s) and depth>0:
        ch=s[i]
        if q:
            if esc: esc=False
            elif ch=='\\': esc=True
            elif ch==q: q=None
        else:
            if ch in "'\"": q=ch
            elif ch=='(': depth+=1
            elif ch==')': depth-=1
        i+=1
    return s[open_idx+1:i-1], i
def line_of(s,off): return s.count('\n',0,off)+1

out={}

# ---------- FormRequest + rule key lines ----------
fr_sites={}
key_kinds={'quote':0,'array':0,'other':0}
for name,root in ROOTS.items():
    files=php_files(root,('app',))
    classes={}; ftext={}
    for f in files:
        txt=open(f,encoding='utf-8',errors='ignore').read()
        ns=''
        m=re.search(r'(?m)^\s*namespace\s+([\w\\]+)\s*;',txt)
        if m: ns=m.group(1)
        uses={}
        for um in re.finditer(r'(?m)^\s*use\s+([\w\\]+)(?:\s+as\s+(\w+))?\s*;',txt):
            fq=um.group(1).strip('\\'); alias=um.group(2) or fq.split('\\')[-1]
            uses[alias]=fq
        for cm in re.finditer(r'(?m)^\s*((?:(?:abstract|final|readonly)\s+)*)class\s+(\w+)(?:\s+extends\s+([\w\\]+))?',txt):
            mods,c,ext=cm.group(1),cm.group(2),cm.group(3)
            fq=(ns+'\\'+c).strip('\\')
            classes[fq]=(f,c,ext,'abstract' in mods,ns,uses,cm.start(),cm.end())
    def resolve(fq,ext):
        if not ext: return None
        if ext.startswith('\\'): return ext.strip('\\')
        if '\\' in ext:
            head=classes[fq][4]
            if head:
                cand=(head+'\\'+ext).strip('\\')
                if cand in classes: return cand
            return ext.strip('\\')
        uses=classes[fq][5]
        if ext in uses: return uses[ext]
        ns=classes[fq][4]
        cand=(ns+'\\'+ext).strip('\\')
        if cand in classes: return cand
        return None
    from functools import lru_cache
    @lru_cache(None)
    def in_fr(fq):
        f,c,ext,a,ns,uses,pos,end=classes[fq]
        if not ext: return False
        if ext.split('\\')[-1]=='FormRequest': return True
        p=resolve(fq,ext)
        if p and p in classes: return in_fr(p)
        return False
    fr=[fq for fq in classes if in_fr(fq)]
    keys=[]; rules_methods=0; hooks=0
    for fq in fr:
        f,c,ext,a,ns,uses,pos,end=classes[fq]
        txt=open(f,encoding='utf-8',errors='ignore').read()
        m=re.search(r'(?m)^\s*(?:(?:abstract|final|readonly)\s+)*class\s+'+re.escape(c)+r'\b',txt)
        if not m: continue
        b=txt.find('{',m.end())
        if b<0: continue
        depth=0;i=b
        while i<len(txt):
            if txt[i]=='{': depth+=1
            elif txt[i]=='}':
                depth-=1
                if depth==0: break
            i+=1
        body=txt[b:i]; base_line=line_of(txt,b)
        for rm in re.finditer(r'(?m)(?:public|protected|private)?\s*function\s+(rules|authorize|messages|prepareForValidation|withValidator)\s*\([^)]*\)\s*(?::\s*[^{]+)?\{',body):
            fn=rm.group(1)
            if fn!='rules': hooks+=1; continue
            rules_methods+=1
            rb=rm.end()-1; d=0;j=rb
            while j<len(body):
                if body[j]=='{': d+=1
                elif body[j]=='}':
                    d-=1
                    if d==0: break
                j+=1
            rbody=body[rb:j]
            for lm in re.finditer(r"(?m)^\s*['\"]([^'\"]+)['\"]\s*=>\s*(.?)",rbody):
                absline=base_line+body.count('\n',0,rb)+rbody.count('\n',0,lm.start())
                keys.append((os.path.relpath(f,root),absline,lm.group(1)))
                ch=lm.group(2)
                if ch in "'\"": key_kinds['quote']+=1
                elif ch=='[': key_kinds['array']+=1
                else: key_kinds['other']+=1
    fr_sites[name]={'classes':len(fr),'abstract':sum(1 for x in fr if classes[x][3]),'rules_methods':rules_methods,'keys':keys}
    print('dto',name,len(fr),rules_methods,len(keys))
    print('dto-direct',name,sum(1 for fq in fr if (classes[fq][2] or '').split('\\')[-1]=='FormRequest'))
print('dto-rule-values',key_kinds)

# ---------- request validation sites ----------
val_sites={}
for name,root in ROOTS.items():
    sites=[]
    for f in php_files(root,('app',)):
        s=open(f,encoding='utf-8',errors='ignore').read(); m=mask(s); rel=os.path.relpath(f,root)
        for pat,kind in [(r'\$request->validate\s*\(','request_validate'),(r'\$request->validateWithBag\s*\(','request_validateWithBag'),(r'Validator::make\s*\(','validator_make'),(r'function\s+prepareForValidation\s*\(','prepareForValidation')]:
            for mm in re.finditer(pat,m): sites.append((rel,line_of(s,mm.start()),kind))
        for mm in re.finditer(r'\$this->validate\s*\(',m):
            op=m.find('(',mm.start()); j=op+1
            while j<len(s) and s[j] in ' \t\r\n': j+=1
            nxt=s[j:j+20]
            if nxt.startswith('$request') or nxt.startswith('['):
                sites.append((rel,line_of(s,mm.start()),'this_validate'))
    val_sites[name]=sites
    print('val',name,len(sites))

# ---------- auth sites ----------
auth_pat=re.compile(r'^(auth(:.*)?|.*\.auth|guest|guard:.*|role:.*|can:.*|permission:.*|mfa-setup)$')
auth_sites={}
for name,root in ROOTS.items():
    sites=[]
    for base in ['app','routes']:
        for dp,dirs,files in os.walk(os.path.join(root,base)):
            dirs[:]=[d for d in dirs if d not in ('vendor','node_modules','tests','.git')]
            for f in sorted(files):
                if not f.endswith('.php'): continue
                p=os.path.join(dp,f); s=open(p,encoding='utf-8',errors='ignore').read(); m=mask(s); rel=os.path.relpath(p,root)
                for mm in re.finditer(r'\bmiddleware\s*\(',m):
                    pre=m[max(0,mm.start()-20):mm.start()]
                    if re.search(r'function\s+$',pre): continue
                    op=m.find('(',mm.start()); args,i=call_args(s,op); line=line_of(s,mm.start())
                    lits=re.findall(r"'([^'\\]*(?:\\.[^'\\]*)*)'|\"([^\"\\]*(?:\\.[^\"\\]*)*)\"",args)
                    vals=[a or b for a,b in lits]
                    found=False
                    for v in vals:
                        if auth_pat.match(v): sites.append((rel,line,'middleware:'+v)); found=True
                    if not found:
                        for cm in re.findall(r'([A-Za-z_][A-Za-z0-9_]*)::class',args):
                            if 'Auth' in cm: sites.append((rel,line,'middleware:'+cm)); found=True
                    if not found and 'Permission::' in args and '->middleware()' in args:
                        sites.append((rel,line,'middleware:Permission'))
                for pat,kind in [(r'Gate::(define|authorize|allows|denies|check|inspect|any|none|policy|before|after)\s*\(','gate'),(r'\$this->authorize\s*\(','authorize')]:
                    for x in re.finditer(pat,m): sites.append((rel,line_of(s,x.start()),kind))
                for x in re.finditer(r'(?m)^\s*(?:(?:abstract|final)\s+)*class\s+(\w+Policy)\b',m):
                    sites.append((rel,line_of(s,x.start()),'policy_class'))
                if '/Policies/' in p:
                    for x in re.finditer(r'public\s+function\s+(viewAny|view|create|update|delete|restore|forceDelete|before)\s*\(',m):
                        sites.append((rel,line_of(s,x.start()),'policy_method'))
                for pat,kind in [(r'(\bauth\s*\(\s*\))','auth_helper'),(r'(?<![\w\\])Auth::','auth_facade'),(r'\buse\s+(?:Laravel\\\\(?:Sanctum|Passport)\\\\)?HasApiTokens\s*;','has_api_tokens')]:
                    for x in re.finditer(pat,m): sites.append((rel,line_of(s,x.start()),kind))
    for dp,dirs,files in os.walk(os.path.join(root,'resources/views')):
        for f in files:
            if not f.endswith('.blade.php'): continue
            p=os.path.join(dp,f); s=open(p,encoding='utf-8',errors='ignore').read()
            for x in re.finditer(r'@(can|cannot|auth|guest)\b',s):
                sites.append((os.path.relpath(p,root),line_of(s,x.start()),'blade:'+x.group(1)))
    auth_sites[name]=sites
    print('auth',name,len(sites))
    from collections import Counter
    print('auth-middleware',name,dict(Counter(k for _,_,k in sites if k.startswith('middleware'))))

# ---------- middleware classes, registrations, attachments ----------
mw_classes={}; mw_regs={}; mw_calls={}
for name,root in ROOTS.items():
    cs=[]
    md=os.path.join(root,'app/Http/Middleware')
    if os.path.isdir(md):
        for f in sorted(os.listdir(md)):
            if not f.endswith('.php'): continue
            p=os.path.join(md,f); s=open(p,encoding='utf-8',errors='ignore').read()
            for mm in re.finditer(r'public\s+function\s+handle\s*\([^)]*Closure\s+\$\w+',s):
                cs.append((os.path.relpath(p,root),line_of(s,mm.start())))
    mw_classes[name]=cs
    regs=[]
    # Kernel arrays
    k=os.path.join(root,'app/Http/Kernel.php')
    if os.path.exists(k):
        s=open(k,encoding='utf-8',errors='ignore').read(); mm=mask(s)
        for x in re.finditer(r'::class',mm):
            # inside arrays only (all in Kernel)
            regs.append((os.path.relpath(k,root),line_of(s,x.start())))
    ba=os.path.join(root,'bootstrap/app.php')
    if os.path.exists(ba):
        s=open(ba,encoding='utf-8',errors='ignore').read()
        start=s.find('withMiddleware')
        if start>=0:
            # from withMiddleware to next ->withExceptions or end
            end=s.find('->withExceptions',start)
            if end<0: end=len(s)
            sub=s[start:end]
            for x in re.finditer(r'::class',sub):
                regs.append((os.path.relpath(ba,root),line_of(s,start+x.start())))
    mw_regs[name]=regs
    calls=[]
    for base in ['app','routes']:
        for dp,dirs,files in os.walk(os.path.join(root,base)):
            dirs[:]=[d for d in dirs if d not in ('vendor','node_modules','tests','.git')]
            for f in sorted(files):
                if not f.endswith('.php'): continue
                p=os.path.join(dp,f); s=open(p,encoding='utf-8',errors='ignore').read(); m=mask(s)
                for mm in re.finditer(r'\bmiddleware\s*\(',m):
                    pre=m[max(0,mm.start()-20):mm.start()]
                    if re.search(r'function\s+$',pre): continue
                    op=m.find('(',mm.start()); args,_=call_args(s,op)
                    if not args.strip(): continue
                    calls.append((os.path.relpath(p,root),line_of(s,mm.start())))
                for mm in re.finditer(r'\bwithoutMiddleware\s*\(',m):
                    pre=m[max(0,mm.start()-20):mm.start()]
                    if re.search(r'function\s+$',pre): continue
                    calls.append((os.path.relpath(p,root),line_of(s,mm.start())))
    mw_calls[name]=calls
    print('mw',name,'classes',len(cs),'regs',len(regs),'calls',len(calls))

# ---------- rate limits ----------
rate_sites={}
for name,root in ROOTS.items():
    sites=[]
    for base in ['app','routes','bootstrap']:
        basep=os.path.join(root,base)
        if not os.path.isdir(basep): continue
        for dp,dirs,files in os.walk(basep):
            dirs[:]=[d for d in dirs if d not in ('vendor','node_modules','tests','.git')]
            for f in sorted(files):
                if not f.endswith('.php'): continue
                p=os.path.join(dp,f); s=open(p,encoding='utf-8',errors='ignore').read(); m=mask(s); rel=os.path.relpath(p,root)
                for mm in re.finditer(r'\bmiddleware\s*\(',m):
                    pre=m[max(0,mm.start()-20):mm.start()]
                    if re.search(r'function\s+$',pre): continue
                    op=m.find('(',mm.start()); args,i=call_args(s,op); line=line_of(s,mm.start())
                    lits=re.findall(r"'([^'\\]*(?:\\.[^'\\]*)*)'|\"([^\"\\]*(?:\\.[^\"\\]*)*)\"",args)
                    for a,b in lits:
                        v=a or b
                        if v.startswith('throttle:'):
                            sites.append((rel,line,v))
                for mm in re.finditer(r'\bwithoutMiddleware\s*\(',m):
                    pre=m[max(0,mm.start()-20):mm.start()]
                    if re.search(r'function\s+$',pre): continue
                    op=m.find('(',mm.start()); args,_=call_args(s,op); line=line_of(s,mm.start())
                    lits=re.findall(r"'([^'\\]*(?:\\.[^'\\]*)*)'|\"([^\"\\]*(?:\\.[^\"\\]*)*)\"",args)
                    for a,b in lits:
                        v=a or b
                        if v.startswith('throttle:'):
                            sites.append((rel,line,v))
                for x in re.finditer(r'RateLimiter::for\s*\(',m):
                    sites.append((rel,line_of(s,x.start()),'RateLimiter::for'))
    rate_sites[name]=sites
    print('rate',name,len(sites))
    print('rate-split',name,sum(1 for p,l,v in sites if v.startswith('throttle:')),sum(1 for p,l,v in sites if v=='RateLimiter::for'))

# ---------- DI bindings ----------
bind_sites={}
for name,root in ROOTS.items():
    sites=[]
    for base in ['app','bootstrap','routes']:
        basep=os.path.join(root,base)
        if not os.path.isdir(basep): continue
        for dp,dirs,files in os.walk(basep):
            dirs[:]=[d for d in dirs if d not in ('vendor','node_modules','tests','.git')]
            for f in sorted(files):
                if not f.endswith('.php'): continue
                p=os.path.join(dp,f); s=open(p,encoding='utf-8',errors='ignore').read(); m=mask(s); rel=os.path.relpath(p,root)
                for x in re.finditer(r'(?:\$this->app|app\(\)|App|\$app)(?:::|->)\s*(bind|singleton|scoped|instance)\s*\(',m):
                    sites.append((rel,line_of(s,x.start()),x.group(1)))
    bind_sites[name]=sites
    print('bind',name,len(sites))

# ---------- DI constructor params ----------
builtins={'string','int','integer','float','bool','boolean','array','object','mixed','void','callable','iterable','self','static','parent','null','false','true','never','resource'}
inj_sites={}
for name,root in ROOTS.items():
    sites=[]
    for f in php_files(root,('app',)):
        txt=open(f,encoding='utf-8',errors='ignore').read()
        for m in re.finditer(r'function\s+__construct\s*\(',txt):
            i=m.end(); depth=1; q=None; esc=False
            while i<len(txt) and depth>0:
                ch=txt[i]
                if q:
                    if esc: esc=False
                    elif ch=='\\': esc=True
                    elif ch==q: q=None
                else:
                    if ch in "'\"": q=ch
                    elif ch=='(': depth+=1
                    elif ch==')': depth-=1
                i+=1
            params=txt[m.end():i-1]
            parts=[]; start=0; d=0; q=None; esc=False
            for j,ch in enumerate(params):
                if q:
                    if esc: esc=False
                    elif ch=='\\': esc=True
                    elif ch==q: q=None
                elif ch in "'\"": q=ch
                elif ch in '([{': d+=1
                elif ch in ')]}': d-=1
                elif ch==',' and d==0:
                    parts.append((start,j)); start=j+1
            parts.append((start,len(params)))
            for a,b in parts:
                p=params[a:b]
                if '$' not in p: continue
                head=p[:p.index('$')]
                head=re.sub(r'#\[[^\]]*\]','',head).strip()
                toks=re.split(r'\s+',head) if head else []
                if not toks: continue
                typ=toks[-1].lstrip('?')
                if not typ: continue
                typ=re.split(r'[|&]',typ)[0].lstrip('\\')
                leaf=typ.split('\\')[-1]
                if leaf.lower() in builtins: continue
                if not re.match(r'^[A-Za-z_][A-Za-z0-9_]*$',leaf): continue
                off=m.end()+a+p.index('$')
                sites.append((os.path.relpath(f,root),line_of(txt,off),leaf))
    inj_sites[name]=sites
    print('inject',name,len(sites))

# ---------- view literal renders ----------
view_sites={}
for name,root in ROOTS.items():
    sites=[]; dyn=[]
    for f in php_files(root,('app',)):
        txt=open(f,encoding='utf-8',errors='ignore').read(); mt=mask(txt); rel=os.path.relpath(f,root)
        for m in re.finditer(r'(?<![\w>:$])(view)\s*\(|(View)::make\s*\(',mt):
            pre=mt[max(0,m.start()-30):m.start()]
            if re.search(r'function\s+$',pre): continue
            op=mt.find('(',m.start()); inner,i=call_args(txt,op)
            arg=[];d=0;qq=None;esc=False
            for ch in inner:
                if qq:
                    arg.append(ch)
                    if esc: esc=False
                    elif ch=='\\': esc=True
                    elif ch==qq: qq=None
                else:
                    if ch in "'\"": qq=ch; arg.append(ch)
                    elif ch in '([{': d+=1; arg.append(ch)
                    elif ch in ')]}': d-=1; arg.append(ch)
                    elif ch==',' and d==0: break
                    else: arg.append(ch)
            first=''.join(arg).strip()
            if re.fullmatch(r'''(?:'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")''',first):
                sites.append((rel,line_of(txt,m.start()),first))
            elif first:
                dyn.append((rel,line_of(txt,m.start()),first))
    view_sites[name]=sites
    print('view',name,len(sites),'dynamic',len(dyn))

# ---------- relationships ----------
rel_sites={}
relre=re.compile(r'\$this->(hasOne|hasMany|belongsTo|belongsToMany|morphTo|morphMany|morphOne|morphToMany|hasManyThrough|hasOneThrough|morphedByMany)\s*\(')
for name,root in ROOTS.items():
    sites=[]
    for f in php_files(root,('app',)):
        txt=open(f,encoding='utf-8',errors='ignore').read()
        for m in relre.finditer(txt):
            sites.append((os.path.relpath(f,root),line_of(txt,m.start()),m.group(1)))
    rel_sites[name]=sites
    print('rel',name,len(sites))

# ---------- migrations ----------
mig_sites={}
for name,root in ROOTS.items():
    sites=[]
    md=os.path.join(root,'database/migrations')
    for dp,dirs,files in os.walk(md):
        for f in sorted(files):
            if not f.endswith('.php'): continue
            p=os.path.join(dp,f); txt=open(p,encoding='utf-8',errors='ignore').read(); rel=os.path.relpath(p,root)
            for m in re.finditer(r'Schema::(create|table|drop|dropIfExists|rename)\s*\(',txt):
                sites.append((rel,line_of(txt,m.start()),'Schema::'+m.group(1)))
            for m in re.finditer(r'\$table->([a-zA-Z]+)\s*\(',txt):
                sites.append((rel,line_of(txt,m.start()),'$table->'+m.group(1)))
    mig_sites[name]=sites
    print('mig',name,len(sites))
    print('mig-split',name,sum(1 for p,l,v in sites if v.startswith('Schema::')),sum(1 for p,l,v in sites if not v.startswith('Schema::')))

# ---------- sample lists ----------
random.seed(1283)
def sample(lst):
    if len(lst)<=10: return lst
    return random.sample(lst,10)
for key,data in [('dto',fr_sites),('validation',val_sites),('auth',auth_sites),('relationship',rel_sites),('view',view_sites),('migration',mig_sites)]:
    allv=[]
    for name in ['bookstack','koel','monica']:
        if key=='dto': allv += [(name,)+x for x in data[name]['keys']]
        else: allv += [(name,)+x for x in data[name]]
    print('SAMPLE',key,len(allv))
    for x in sample(allv): print(' ',x)
# union middleware sites
allmw=[]
for name in ['bookstack','koel','monica']:
    for x in mw_classes[name]: allmw.append((name,)+x+('middleware_class',))
    for x in mw_regs[name]: allmw.append((name,)+x+('registration',))
    for x in mw_calls[name]: allmw.append((name,)+x+('attachment',))
print('SAMPLE middleware',len(allmw))
for x in sample(allmw): print(' ',x)
for key,data in [('rate',rate_sites),('bind',bind_sites),('inject',inj_sites)]:
    allv=[]
    for name in ['bookstack','koel','monica']: allv += [(name,)+x for x in data[name]]
    print('SAMPLE',key,len(allv))
    for x in sample(allv): print(' ',x)

# ---------- diagnostics for old code comparisons ----------
oldrel=re.compile(r'public\s+function\s+(\w+)\s*\(\s*\)\s*(?::\s*[\w\\|?]+\s*)?\{\s*return\s+\$this->(hasOne|hasMany|belongsTo|belongsToMany|morphTo|morphMany|morphOne|hasManyThrough|hasOneThrough)\s*\(([^)]*)\)', re.S)
for name,root in ROOTS.items():
    matched=0
    for f in php_files(root,('app',)):
        matched+=len(oldrel.findall(open(f,encoding='utf-8',errors='ignore').read()))
    print('oldrel',name,matched,len(rel_sites[name]),len(rel_sites[name])-matched)
pat=re.compile(r'(?:\$this->app|app\(\)|\$app)\s*->\s*(?:bind|singleton|scoped)\s*\(\s*([\w\\]+)::class\s*,\s*([\w\\]+)::class',re.S)
tot=0
for name,root in ROOTS.items():
    n=0
    for base in ['app','bootstrap']:
        for dp,dirs,fs in os.walk(os.path.join(root,base)):
            dirs[:]=[d for d in dirs if d not in ('vendor','node_modules','tests')]
            for f in fs:
                if f.endswith('.php'):
                    n+=len(pat.findall(open(os.path.join(dp,f),encoding='utf-8',errors='ignore').read()))
    print('bind-pairs',name,n); tot+=n
print('bind-pairs-total',tot)
for name,root in ROOTS.items():
    named=sum(1 for p,l,v in rate_sites[name] if v.startswith('throttle:') and len(v)>9 and v[9].isalpha())
    numeric=sum(1 for p,l,v in rate_sites[name] if v.startswith('throttle:') and len(v)>9 and v[9].isdigit())
    print('rate-named',name,named,'rate-numeric',name,numeric)
```
