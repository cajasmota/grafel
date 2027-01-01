# ASP.NET Core depth check: routes, controllers, minimal APIs, middleware, DI, auth, Razor

Checked 2026-12-31 against the public `dotnet/eShop` sample at `f75cb1d`
(547 `.cs` files, 40 `.razor` files, 18 `.cshtml` files). No private repository
name or path is used. This is one bounded sample, not a survey of all ASP.NET
Core code; counts are source sites unless marked as graph output. Phrase
counts include tests only where the table says so.

## Counts

Current index of this sample: 557 files total, 74 endpoint nodes (30 minimal API,
19 conventional controller, 25 OpenAPI), 50 `IMPLEMENTS` links (31 minimal +
19 conventional), 25 `ROUTES_TO` links, and 17 datastore nodes including the
7 ASP.NET Identity tables.

| Area | Real form | Frequency in sample | Current support folder | Current coverage |
|---|---|---:|---|---|
| Routes | Attribute controller route (`[Route]` + `[Http*]`) | 0 in sample; covered by support example | `support/csharp/web/aspnet/` | Covered by rule `aspnet-endpoint` and example; no real occurrence in this sample |
| Routes | Conventional controller route (`MapDefaultControllerRoute`, `{controller}/{action}`) | 1 route map; 7 controller classes; 19 emitted actions | `support/csharp/web/aspnet/` | Covered by `aspnet-conventional-endpoint`; 19 endpoint nodes emitted (14 explicit verbs, 5 `ANY`) |
| Routes | Minimal API address, `MapGroup`, `MapMethods`, route constraints | 5 `MapGroup` calls; 31 route calls -> 30 endpoint nodes, 31 `IMPLEMENTS` links | `support/csharp/web/minimal-api/`, `rules/needs/offers.json` | Covered by `link_minimal.blood`; two versioned registrations share one address as one node with two handlers; constraints normalized to `{}` |
| Controllers | MVC controller classes and actions | 7 classes; 19 public action methods; 14 verb attributes; 0 `[ApiController]`, 0 `[Route]` | `support/csharp/web/aspnet/` | Covered as conventional endpoints; no `[ApiController]`/attribute-route instance in sample |
| Controllers | Public helpers on a controller without `[NonAction]` | 2 `CreateScopeViewModel` methods | `support/csharp/web/aspnet/` | Emitted as two `ANY` conventional endpoints; consistent with MVC's public-method convention, not a missing link |
| Minimal APIs | Method-group handlers | 21 of 31 route registrations | `support/csharp/web/minimal-api/` | Covered: links the named method/function to its endpoint |
| Minimal APIs | Lambda handlers | 10 registrations, 10 synthetic `handler of <verb> <path>` functions | `support/csharp/web/minimal-api/`, `src/languages/csharp/link_minimal.blood` | Covered: one function and `IMPLEMENTS` link per lambda |
| Middleware | Built-in `app.Use*` pipeline calls | 18 calls in 6 apps (11 distinct names) | none (no middleware support) | Uncovered: calls may appear as ordinary calls, but there is no middleware node or ordered pipeline model |
| Middleware | Custom middleware (`UseMiddleware<T>`, `InvokeAsync`, `IStartupFilter`) | 2 `UseMiddleware<T>`, 2 middleware classes, 2 startup filters (all test-only) | none | Uncovered; no production custom middleware in this sample |
| DI | Lifetime registrations (`AddSingleton`, `AddScoped`, `AddTransient`, `TryAddTransient`) | 31 production sites: 9 singleton, 10 scoped, 11 transient, 1 `TryAddTransient`; 4 more `AddSingleton` in tests | none (C# calls only) | Uncovered: no service, lifetime, implementation, or injection links |
| DI | Framework registrations (`AddDbContext`, `AddHttpClient`, `AddHostedService`, `AddControllersWithViews`, `AddRazorComponents`) | 10 production sites: 2, 3, 2, 1, 2 | none | Uncovered as DI registrations; route setup `AddControllers` is only a gate, not a service edge |
| DI | Factory and open-generic registrations (`AddSingleton<IHostedService>(sp => ...)`, `AddScoped<IDbSeeder<TContext>, TDbSeeder>()`) | 2 production sites (one factory, one open generic) | none | Uncovered |
| Auth | `[Authorize]` and `[AllowAnonymous]` controller/action attributes | 4 `[Authorize]`, 4 `[AllowAnonymous]` | none (`support/csharp/web/identity/` only maps Identity tables) | Uncovered: attributes are extracted as notes but not attached to endpoints as auth guards |
| Auth | Minimal API endpoint authorization (`RequireAuthorization()`) | 2 calls chained after route registration | none | Uncovered; chained auth metadata is intentionally ignored by current minimal route code |
| Auth | Authentication/authorization setup and pipeline | 3 `AddAuthentication`, 3 `AddAuthorization`, 1 `AddJwtBearer`, 1 `UseAuthorization`, 1 `UseIdentityServer`; reached through 2 project wrapper methods | none | Uncovered as auth configuration or scheme links |
| Razor forms | CSHTML Tag Helper forms | 6 files, 6 `<form>` tags, 21 tag-helper attributes (`asp-for` 15, `asp-action` 5, `asp-route` 1) | none | Uncovered; `.cshtml` is not read by any language or document reader |
| Razor forms | Razor component forms | 8 files, 8 `<form>` tags plus 1 `<EditForm>`; 5 `<InputText>`, 6 validation components | none | Uncovered; `.razor` is not read by any language or document reader |
| Razor forms | Razor page directives and form services | 14 `@page` directives; 8 antiforgery API/attribute sites | none | Uncovered; `.razor`/`.cshtml` endings are absent from `rules/endings.json` |

## Ranked gaps

Active gaps are ranked by frequency and breadth. Covered areas are listed below
so all requested areas are accounted for.

| Rank | Area | Missing form and frequency | Current support folder | First bounded task candidate | Proof sketch |
|---:|---|---|---|---|---|
| 1 | DI | 38 production service registrations (31 lifetime, 2 `AddDbContext`, 3 `AddHttpClient`, 2 `AddHostedService`), including 2 factory/open-generic forms | none | **Service registration and constructor injection extraction.** Record each literal `Add*` registration with lifetime, service type, implementation type, and constructor parameter types as injection edges. Touch a new `support/csharp/web/dependency-injection/` example and `src/languages/csharp/di.blood`. | Example with `AddScoped<IOrderRepository, OrderRepository>()`, `AddSingleton<IHostedService>(sp => ...)`, open-generic `AddScoped<IRepo<T>, Repo<T>>`, one concrete single-type registration, constructor injection, and a lookalike local method named `AddScoped`. Output: service `IOrderRepository` lifetime `scoped` -> `OrderRepository`; factory target preserved; unknown type gives nothing. Compare fresh and edited index row by row with `python3 tools/examples.py --edit` and the support example. |
| 2 | Auth | 8 `[Authorize]`/`[AllowAnonymous]` attributes and 2 `RequireAuthorization()` endpoint calls; 9 setup/pipeline calls across 6 apps | none (`support/csharp/web/identity/` covers only Identity EF tables) | **Endpoint auth metadata.** Attach auth requirements to controller and minimal endpoints; inherit class `[Authorize]`, let `[AllowAnonymous]` override, and carry `RequireAuthorization()` onto the route it follows. Folders: `support/csharp/web/aspnet/rules.yaml`, `src/languages/csharp/link_nodes.blood`, example under `support/csharp/web/aspnet/`. | Example: `[Authorize] class ConsentController` with one `[AllowAnonymous]` action and one normal action; `app.MapGet("/orders", Get).RequireAuthorization();`. Output: normal action and `/orders` carry the guard; anonymous action does not; a lookalike custom `AuthorizeAttribute` outside ASP.NET gives nothing. Dynamic policy/role expressions stay unknown, not guessed. Run the support example and `--edit` comparison. |
| 3 | Middleware | 18 `app.Use*` calls in 6 apps (11 distinct names); 2 test-only custom `UseMiddleware<T>` calls | none | **Direct middleware pipeline sequence.** For one application-building method, record `app.Use*` calls in source order, classify literal built-in names, link `UseMiddleware<T>` to its project middleware type, and link project extension wrappers to their function without expanding them. Folders: `support/csharp/web/aspnet/` example and a new `src/languages/csharp/middleware.blood`. | Example: `app.UseRouting(); app.UseAuthentication(); app.UseAuthorization(); app.UseMiddleware<TestAuthenticationMiddleware>();` plus a lookalike `services.AddAuthorization()` and a non-app `builder.UseSomething()`. Output: ordered middleware `UseRouting` -> `UseAuthentication` -> `UseAuthorization` -> `TestAuthenticationMiddleware`; lookalikes give nothing; project wrapper `UseDefaultOpenApi` links to its function only. Compare fresh and edited index. |
| 4 | Razor forms | 14 files with 15 forms (14 `<form>`, 1 `<EditForm>`), 21 CSHTML tag-helper attributes, 5 input components, 6 validation components, 14 `@page` directives | none | **Razor form inventory and literal action links.** Read `.cshtml`/`.razor` files as documents; emit one form fact/node per literal form with its file and line, record `asp-action`/`asp-route`/`@page` literals, and link a literal `asp-action` to the matching controller action when unambiguous. Folders: new `support/csharp/web/razor/` and `src/documents/razor/razor_forms.blood`. | Example: `Views/Account/Logout.cshtml` with `<form asp-action="Logout">` and `asp-for`; `Checkout.razor` with `<EditForm>` and `<InputText>`; plus an HTML comment or JS string containing `<form>`. Output: two form nodes, field/input counts, `Logout` form linked to `AccountController.Logout`; comment/string ignored; dynamic `asp-action="@Model.X"` gives no link. Run the new support example and a fresh-vs-edit comparison. |

### Covered areas, no gap

| Area | Covered forms | Frequency in sample | Support folder |
|---|---|---:|---|
| Routes | Attribute and conventional controller routes, `MapGroup` prefixes, route constraints, `MapMethods` | 1 conventional map; 5 groups; 31 route calls -> 30 nodes | `support/csharp/web/aspnet/`, `support/csharp/web/minimal-api/` |
| Controllers | MVC controller classes and actions, explicit verbs, no-verb `ANY` actions | 7 classes; 19 actions | `support/csharp/web/aspnet/` |
| Minimal APIs | Method groups, lambdas, named route receivers, groups, versioned duplicate address merge, `MapMethods` | 31 registrations; 30 endpoints; 31 handler links; 10 lambdas | `support/csharp/web/minimal-api/` + `rules/needs/offers.json` |

## Open

- Attribute controllers (`[Route]` + `[HttpGet]`) are covered by the support
  folder's example but have 0 occurrences in this sample, so their real-project
  frequency is not known.
- Custom middleware appears only in tests here; production frequency is not
  known from this sample.
- Razor forms mix MVC Tag Helpers (`.cshtml`) and Blazor components (`.razor`);
  the two need separate readers only if their form models differ after the first
  inventory task.
- No second public C# web repository was indexed, so the frequencies above are
  a bounded single-sample check, not a population estimate.
