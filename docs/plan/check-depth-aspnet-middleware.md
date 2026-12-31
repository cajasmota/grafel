# Check: ASP.NET Core middleware, DI, auth and filters

Checked 2026-12-31. Read-only corpus: the single C# project used by this epic
(547 tracked `.cs` files, revision `f75cb1d`). "True" means counted from the
source and read, not taken from grafel.

## Counting rules

- **Production** is tracked `src/**/*.cs`, excluding `*/Migrations/*` and
  `*.Designer.cs`; **tests** is tracked `tests/**/*.cs`. Each written call,
  attribute or declaration is one site, not one runtime use.
- **Middleware** counts pipeline registrations and middleware boundaries.
  EF/Npgsql/MAUI `Use*` calls and ordinary helper methods are excluded.
- **DI** counts service-collection registrations by their registration method.
  Helper calls such as `AddApplicationServices()` and feature extensions such as
  `AddRazorComponents()` are outside the registration count.
- **Auth** counts enforcement attributes/calls and authentication/authorization
  service setup. Named `AddPolicy`, `RequireRole`, `RequireClaim` and
  `[Authorize(Policy = ...)]` forms are counted separately even when absent.
- **Filters** counts filter classes, filter registrations and their applications.
  `ProducesResponseType` metadata is not a filter and is excluded.
- A test fixture is reported separately and is not mixed into production counts.
  The two `IStartupFilter` singletons are both a middleware boundary and a DI
  registration; that overlap is noted where counted.

`$E` below is the read-only corpus root.

```sh
. tools/env.sh
git -C "$E" ls-files '*.cs' | wc -l                         # 547
git -C "$E" grep -nE '(app|builder)\.Use[A-Z][A-Za-z0-9_]*\(' -- 'src/**/*.cs'
git -C "$E" grep -nE '\.(AddScoped|AddSingleton|AddTransient|AddKeyedSingleton|AddKeyedTransient|TryAddTransient|AddHttpClient|AddGrpcClient|AddDbContext|AddOptions)\b' -- 'src/**/*.cs'
git -C "$E" grep -nE '\[(Authorize|AllowAnonymous)|\.RequireAuthorization\(|\.(AddAuthentication|AddAuthorization|AddJwtBearer|AddCookie)\(' -- 'src/**/*.cs'
git -C "$E" grep -nE 'ActionFilterAttribute|\[SecurityHeaders\]|AddEndpointFilter|IStartupFilter|UseMiddleware<' -- 'src/**/*.cs' 'tests/**/*.cs'
```

## Counts

### Middleware

| Form | Production | Tests | Current coverage | Support folder |
|---|---:|---:|---|---|
| Built-in `app.Use*(...)` pipeline registration (`UseStaticFiles` 3, `UseExceptionHandler` 2, `UseHsts` 2, `UseAntiforgery` 2, `UseStatusCodePages` 1, `UseCookiePolicy` 1, `UseRouting` 1, `UseHttpsRedirection` 1, `UseAuthorization` 1) | 14 | 0 | No middleware fact, node or link; `UseAuthorization` is not an auth guard | none |
| Third-party `app.UseIdentityServer()` (Duende IdentityServer) | 1 | 0 | Not built-in ASP.NET Core; no middleware fact or link | none |
| Project `IApplicationBuilder` extension call (`UseDefaultOpenApi`) | 3 calls, 1 definition | 0 | Ordinary project call is linked by generic C# `CALLS`; middleware position/registration is not recorded | none (generic C# call linker) |
| Convention middleware class (`RequestDelegate`, `Invoke`/`InvokeAsync`) registered with `UseMiddleware<T>` | 0 | 2 classes, 2 calls | Not represented | none |
| `IStartupFilter` startup boundary | 0 | 2 classes, 2 registrations | Not represented; also counted in DI lifetimes below | none |

### DI registrations

| Form | Production | Tests | Current coverage | Support folder |
|---|---:|---:|---|---|
| Lifetime registration: `AddSingleton` 28, `AddTransient` 21, `AddScoped` 9 (30 interface-to-implementation pairs, 28 self registrations) | 58 | 4 (`AddSingleton`, including 2 `IStartupFilter`) | No service node, lifetime fact or registration link | none |
| Keyed lifetime: `AddKeyedSingleton` 2, `AddKeyedTransient` 1 (one is an open-generic keyed registration) | 3 | 0 | Not represented | none |
| Conditional `TryAddTransient` | 1 | 0 | Not represented | none |
| Typed clients: `AddHttpClient<T>` 4, `AddGrpcClient<T>` 1 | 5 | 0 | Not represented | none |
| Options registration `AddOptions<T>` | 4 | 0 | Not represented | none |
| DbContext registration `AddDbContext<T>` | 2 | 0 | Context classes/tables can be read elsewhere; the registration call itself is not represented | none for the registration (EF Core folder covers tables, not DI) |
| `AddControllersWithViews` | 1 | 0 | Read only as a control trigger for conventional controller endpoints; not a DI registration node | `support/csharp/web/aspnet/` (route trigger only) |

### Auth policies

| Form | Production | Tests | Current coverage | Support folder |
|---|---:|---:|---|---|
| `[Authorize]` on controllers | 4 | 0 | No guard fact or auth link | none |
| `[AllowAnonymous]` (3 controllers, 1 gRPC method) | 4 | 0 | No guard fact or auth link | none |
| Chained `.RequireAuthorization()` on endpoint/group | 2 | 0 | Endpoint route exists; the docs state `RequireAuthorization` changes nothing and no guard is emitted | `support/csharp/web/minimal-api/` (route only; auth metadata ignored) |
| `AddAuthorization()` setup | 3 | 0 | Not represented | none |
| `AddAuthentication()` setup | 3 | 0 | Not represented | none |
| Authentication scheme `AddJwtBearer()` | 1 | 0 | Not represented | none |
| Authentication scheme `AddCookie()` | 2 | 0 | Not represented | none |
| Named policy/role/claim forms: `AddPolicy`, `RequireRole`, `RequireClaim`, `[Authorize(Policy=...)]`, `[Authorize(Roles=...)]` | 0 | 0 | Not observed in this corpus; not counted as a gap from this evidence | none |

Related but outside this auth-policy count: `IdentityDbContext` EF tables are
covered by `support/csharp/web/identity/` (7 standard `AspNet*` tables); that
folder does not cover auth policies, schemes or guards.

### Filters

| Form | Production | Tests | Current coverage | Support folder |
|---|---:|---:|---|---|
| MVC filter attribute class (`: ActionFilterAttribute`) and its applications (`[SecurityHeaders]` 7) | 1 class, 7 uses | 0 | No filter node, link or controller decoration fact | none |
| Minimal API endpoint filter: `AddEndpointFilter(async...)` 1 call, applied through its extension method 1 time | 2 | 0 | Not represented; the endpoint route itself remains covered | none for the filter (`support/csharp/web/minimal-api/` covers the route only) |
| Declarative filter interfaces/registrations (`IActionFilter`, `IAsyncActionFilter`, `IAuthorizationFilter`, `IExceptionFilter`, `IResultFilter`, `IResourceFilter`, `ServiceFilter`, `TypeFilter`, `AddFilter`, `IEndpointFilter` implementation) | 0 | 0 | Not observed in this corpus; not ranked from this evidence | none |
| `IStartupFilter` test fixtures | 0 | 2 classes, 2 registrations | Not represented | none |

### Coverage summary

| Covered form | Support folder | What is covered |
|---|---|---|
| Controller verb/route attributes, conventional controller actions, and `AddControllers*` trigger | `support/csharp/web/aspnet/` | Endpoint nodes and `IMPLEMENTS` links only, not middleware, DI or auth metadata |
| Minimal API `Map*` routes, groups, lambdas and chained calls | `support/csharp/web/minimal-api/` and C# minimal-API linker | Endpoint nodes and `IMPLEMENTS`; chained `RequireAuthorization` does not add auth |
| ASP.NET Identity base-context EF tables | `support/csharp/web/identity/` | Seven shared datastore tables and `MAPS_TO` links only |

No support folder currently covers middleware registrations, DI lifetimes,
authorization guards/policies or filter wiring.

## Ranked gaps

Ranked by production occurrence first, then by how bounded the first rule is.

1. **DI lifetime registrations — 58 production sites, plus 3 keyed and 1
   conditional site.** Add a C# rule table for `AddScoped`/`AddSingleton`/
   `AddTransient` (and the keyed/conditional lookalikes) that records the
   literal service and implementation types without inventing lifetimes for
   unknown or factory values. Candidate folder: `support/csharp/web/aspnet/`
   (or a new `support/csharp/web/dependency-injection/`), with a C# rule and
   `example/`. Proof sketch: input
   `services.AddScoped<IOrderRepository, OrderRepository>();` gives a service
   fact/registration for `IOrderRepository -> OrderRepository` at scoped
   lifetime; input `services.AddSingleton<IHostedService>(sp => ...);` keeps the
   known service and records unknown implementation, never a guessed class;
   a lookalike `builder.UseNpgsql(...)` gives nothing. Edge cases: open generic
   `AddScoped<IDbSeeder<TContext>, TDbSeeder>()` keeps the type-parameter form;
   `AddKeyedSingleton` with a literal key records that key, a dynamic key gives
   nothing; `TryAddTransient` is conditional registration, not lifetime
   replacement. This first task covers only literal registration calls, not
   consumption or constructor injection.

2. **Built-in middleware pipeline registrations — 14 production sites.**
   Add call rules for built-in `app.Use*` middleware names that record a
   middleware fact on the enclosing entry function or file, without claiming
   execution order across helper methods. Candidate folder:
   `support/csharp/web/aspnet/rules.yaml` plus its example. Proof sketch: input
   `app.UseStaticFiles(); app.UseAuthorization();` gives two middleware facts
   named `UseStaticFiles` and `UseAuthorization`; input
   `builder.UseNpgsql(...)` and `builder.UseVector()` give nothing because the
   receiver is not `IApplicationBuilder`/`WebApplication`; project extension
   `app.UseDefaultOpenApi()` stays an ordinary `CALLS` link, not a guessed
   built-in name. Edge cases: `UseExceptionHandler("/Error")` keeps its path
   only as a literal fact if wanted, dynamic arguments keep only the middleware
   name, and an unknown `Use*` receiver gives nothing. Pipeline order is not
   claimed until a stable ordered representation exists.

3. **Typed client, options and context registrations — 11 production sites
   (`AddHttpClient<T>` 4, `AddGrpcClient<T>` 1, `AddOptions<T>` 4,
   `AddDbContext<T>` 2).** Extend the DI candidate with literal generic-type
   registration facts for these four method families; do not infer a client
   base address, option binding or context model from the call. Candidate
   folder: `support/csharp/web/dependency-injection/` (or the ASP.NET folder
   if kept small), with example. Proof sketch: input
   `services.AddHttpClient<CatalogService>(o => ...)` gives a typed-client
   registration for `CatalogService`; `services.AddGrpcClient<CatalogService>()`
   gives a typed-client registration for `CatalogService`;
   `AddOptions<PaymentOptions>()` gives
   options registration for `PaymentOptions`; `AddDbContext<OrderingContext>()`
   gives context registration for `OrderingContext`; a dynamic or
   non-generic lookalike gives nothing. Edge cases: fluent
   `.BindConfiguration(...)` after `AddOptions<T>` changes no type; chained
   `.AddApiVersion(...)` after `AddHttpClient<T>` changes no type;
   `AddDbContextPool<T>` is a lookalike that must either be listed explicitly or
   give nothing, never silently match `AddDbContext`.

4. **Auth service setup and schemes — 9 production sites (`AddAuthorization`
   3, `AddAuthentication` 3, `AddJwtBearer` 1, `AddCookie` 2).** Record auth
   setup facts on the enclosing setup function, naming only the literal scheme
   API (`JwtBearer`, `Cookie`), not token values or configuration secrets.
   Candidate folder: new `support/csharp/web/aspnet-auth/` (or
   `support/csharp/web/aspnet/` if it stays within the rules-file limit) with
   example. Proof sketch: input
   `services.AddAuthentication().AddJwtBearer(options => ...);` gives
   authentication setup and `JwtBearer` scheme facts; `services.AddAuthorization();`
   gives authorization setup; `AddCookie(...)` gives `Cookie`; an unrelated
   `AddAuthentication`-named project method gives nothing. Edge cases:
   multiple chained schemes give one fact each; options callbacks are not
   traversed for secrets or authority URLs; a dynamic scheme registration gives
   nothing; no policy is invented from bare `AddAuthorization()`.

5. **Authorization enforcement attributes — 8 production sites (`[Authorize]`
   4, `[AllowAnonymous]` 4).** Add annotation rules that emit the existing
   `guard` fact, matching the Spring security pattern: `[Authorize]` gives
   `guard = authorized`, `[AllowAnonymous]` gives `guard = anonymous`, with
   `inherit: methods` on class annotations. Candidate folder:
   `support/csharp/web/aspnet/` plus its example. Proof sketch: input
   `[Authorize] class ConsentController : Controller {}` gives `guard = authorized`
   on the class and inherited methods; `[AllowAnonymous]` on a controller or
   gRPC method gives `guard = anonymous`; a lookalike project attribute
   `[AuthorizeRequest]` or a class merely named `Authorize` gives nothing.
   Edge cases: `[Authorize(Policy = "Admin")]` emits only a literal policy value
   when present (zero in this corpus); roles/claims with literal arguments give
   literal guard values, dynamic arguments give only `authorized`; method
   attributes override inherited class facts as the rule engine permits.

6. **MVC filter attribute decorators — 1 class definition, 7 applications.**
   Add a bounded C# rule that links a controller/action carrying an attribute
   whose name resolves to a project class ending `Attribute` and derived from
   `ActionFilterAttribute` (or a filter interface) to that filter class.
   Candidate folder: new `support/csharp/web/aspnet-filters/` with example, or
   a generic C# annotation-resolution helper if the rule form needs it. Proof
   sketch: input `class SecurityHeadersAttribute : ActionFilterAttribute {}`
   plus `[SecurityHeaders] class ConsentController : Controller {}` gives a
   decoration link from `ConsentController` to `SecurityHeadersAttribute`;
   `[ProducesResponseType]` gives nothing because it is metadata, not a
   project filter; an unknown `[SecurityHeaders]` does nothing. Edge cases:
   class-level and method-level uses both link; `[SecurityHeaders]` matches
   `SecurityHeadersAttribute` by suffix; `ServiceFilter`/`TypeFilter` resolve
   only literal project filter types; an unresolved or non-filter attribute
   gives nothing.

7. **Minimal API endpoint filters — 1 call, 1 application.** Start with the
   chained extension shape `MapPost(...).ValidateWebhookSubscriptionRequest()`
   by resolving the project extension method to its body, then linking the
   `AddEndpointFilter(...)` call as a filter on the endpoint; do not attempt to
   interpret the filter body. Candidate folder:
   `support/csharp/web/minimal-api/` example plus C# linker if extension
   resolution is needed. Proof sketch: input
   `api.MapPost("/", Handler).ValidateWebhookSubscriptionRequest();` where the
   extension body calls `AddEndpointFilter(async ...)` gives a filter fact/link
   from the endpoint to the project filter method/extension; a plain
   `MapPost("/", Handler)` without the extension gives none; a chain on a
   non-route receiver gives none. Edge cases: filters added inline to
   `MapPost(...).AddEndpointFilter(...)` also count; a dynamic extension method
   name gives nothing; multiple chained filters give one each.

8. **Chained endpoint authorization — 2 production sites.** Extend the
   minimal-API chain reader to record a guard from literal
   `.RequireAuthorization()` (and `.RequireAuthorization("policy")`,
   `.RequireRole(...)`, `.RequireClaim(...)` when present) on the endpoint or
   group, without changing its address. Candidate folder:
   `support/csharp/web/minimal-api/` example plus C# minimal-API linker.
   Proof sketch: input
   `orders.MapOrdersApiV1().RequireAuthorization();` gives a guard fact on the
   routes in that mapped group/endpoint; a group with an unknown receiver gives
   nothing; a project method named `RequireAuthorization` that is not the
   framework extension gives nothing. Edge cases: `RequireAuthorization()` with
   no argument is plain authenticated access, not a named policy; literal
   policy names are kept, dynamic policy names give only authenticated;
   chaining after `MapGroup` applies to endpoints in that group, not unrelated
   apps.

9. **Custom middleware boundaries (test fixtures) — 2 classes, 2
   `UseMiddleware<T>` calls, 2 `IStartupFilter` registrations, all in tests.**
   Lower priority because production count is zero; add a narrow rule linking
   `UseMiddleware<T>` to project class `T` and recognizing its
   `Invoke`/`InvokeAsync` method as the middleware handler, leaving
   `IStartupFilter` as an ordinary DI registration. Candidate folder:
   `support/csharp/web/aspnet/` example. Proof sketch: input
   `builder.UseMiddleware<AutoAuthorizeMiddleware>();` plus class
   `AutoAuthorizeMiddleware` with `InvokeAsync(HttpContext)` gives a link from
   the startup/configuration function to the middleware class and its handler;
   a non-middleware generic call gives nothing; a class with no
   `Invoke`/`InvokeAsync` gives no handler link. Edge cases: `UseMiddleware<T>`
   with additional arguments still resolves `T`; an unregistered type name
   resolves only when the project class is unique; `IStartupFilter` remains in
   the DI count and does not duplicate the middleware link.

## Open

- Only one project was read; counts for named policies/roles/claims and
  declarative MVC filters are zero here and need another corpus before adding
  rules for those forms.
- Middleware execution order and DI consumption/injection edges were not
  counted or proposed as graph links; this check counts registrations and
  decorations, not runtime call order.
- The framework feature setup extensions (`AddProblemDetails`,
  `AddRazorComponents`, `AddGrpc`, `AddHealthChecks`, `AddOpenTelemetry`, and
  similar) are outside the DI registration count and are not ranked.
- `IStartupFilter` test fixtures overlap middleware and DI counting; the
  overlap is explicit so no count is silently doubled in one table.
