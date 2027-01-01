# Depth check: ASP.NET Core routing and endpoints

Checked 2026-12-31 on one public repository, `dotnet/eShop` at `f75cb1d`
(547 tracked `.cs` files; 557 indexed files). This is a bounded sample, not a
second-project comparison.

Counting rules:
- Controller endpoint: public instance method on a class derived from
  `Controller` or `ControllerBase` that is mapped by
  `MapDefaultControllerRoute()`. It counts with a verb attribute, or as `ANY`
  when it has no verb attribute. Public helper methods without `[NonAction]`
  are counted because ASP.NET action discovery exposes them under conventional
  routing. Attribute-routed controllers need a class `[Route]` to be counted.
- Minimal API endpoint: one `MapGet`, `MapPost`, `MapPut`, `MapDelete`,
  `MapPatch`, `MapMethods` registration on `WebApplication`, a route group, or
  an `IEndpointRouteBuilder` extension. A unique endpoint node is verb plus
  normal form path; two registrations with the same verb and path share a node
  and keep one `IMPLEMENTS` link each.
- Attributes: controller HTTP-method and route attributes. Minimal API
  parameter attributes (`[FromHeader]`, `[AsParameters]`, `[ProducesResponseType]`,
  `[Description]`) do not define routes and are not counted.
- Route conventions: group prefix joining, leading/no-leading slash prefixes,
  root `/` inside a group, route parameter constraints and optional markers,
  and controller `[controller]` / `[action]` / `[Route]` templates. OpenAPI
  operations are reported separately as described endpoint offers.
- Out of scope: gRPC (`MapGrpcService`), health checks/default endpoints,
  IdentityServer/UI pages, static files, and `MapDefaultEndpoints`.

## Commands (every number)

```sh
. tools/env.sh
E=<checkout of public dotnet/eShop at f75cb1d>
OUT=<temporary index folder>
GRAFEL_METRICS=0 ./grafel index "$E" "$OUT/eshop"
# eShop: 557 files, 2074 functions, 2417 calls; csharp, docs, typescript; 0.7 s

git -C "$E" rev-parse --short HEAD                                      # f75cb1d
git -C "$E" ls-files '*.cs' | wc -l                                    # 547
grep -RIlE 'class [A-Za-z0-9_]+Controller\s*:\s*Controller(Base)?\b' \
  "$E/src" --include='*.cs' | wc -l                                    # 7
grep -RhoE '\[(HttpGet|HttpPost|HttpPut|HttpDelete|HttpPatch|HttpHead|HttpOptions|AcceptVerbs)(\(|\])' \
  "$E/src" --include='*.cs' | sort | uniq -c                           # 8 HttpGet, 6 HttpPost
grep -RhoE '\.Map(Get|Post|Put|Delete|Patch|Methods)\(' \
  "$E/src" --include='*.cs' | sort | uniq -c                           # 18 Get, 6 Post, 4 Put, 2 Delete, 1 Methods
grep -RInE '\.MapGroup\(' "$E/src" --include='*.cs' | wc -l            # 5
grep -RInE '\.Map(Get|Post|Put|Delete|Patch|Methods)\("[^"]*\{' \
  "$E/src" --include='*.cs' | wc -l                                    # 11
grep -RInE '\.Map(Get|Post|Put|Delete|Patch|Methods)\("[^"]*\{' \
  "$E/src" --include='*.cs' | grep -o '{[^}]*}' | wc -l                # 13 parameter occurrences

sqlite3 "$OUT/eshop/graph.db" "
select 'source_endpoint_nodes', count(*) from node
  where kind=7 and coalesce(extra,'')!=''
union all select 'source_implements', count(*) from link l join node d on d.id=l.dst
  where l.kind=4 and d.kind=7 and coalesce(d.extra,'')!=''
union all select 'controller_nodes', count(*) from node
  where kind=7 and extra='aspnet-conventional-endpoint'
union all select 'minimal_nodes', count(*) from node
  where kind=7 and extra='aspnet-minimal-api'
union all select 'minimal_links', count(*) from link l join node d on d.id=l.dst
  where l.kind=4 and d.kind=7 and d.extra='aspnet-minimal-api'
union all select 'minimal_named_handlers', count(*) from link l join node d on d.id=l.dst join node s on s.id=l.src
  where l.kind=4 and d.kind=7 and d.extra='aspnet-minimal-api' and s.name not like 'handler of %'
union all select 'minimal_lambda_handlers', count(*) from link l join node d on d.id=l.dst join node s on s.id=l.src
  where l.kind=4 and d.kind=7 and d.extra='aspnet-minimal-api' and s.name like 'handler of %'
union all select 'minimal_names_with_empty_param', count(*) from node
  where kind=7 and extra='aspnet-minimal-api' and name like '%{}%'
union all select 'openapi_doc_nodes', count(*) from node
  where kind=7 and coalesce(extra,'')=''
union all select 'openapi_routes_to_source', count(*) from link l join node s on s.id=l.src join node d on d.id=l.dst
  where l.kind=6 and s.kind=7 and coalesce(s.extra,'')='' and d.kind=7 and coalesce(d.extra,'')!=''
union all select 'openapi_distinct_source', count(distinct d.id) from link l join node s on s.id=l.src join node d on d.id=l.dst
  where l.kind=6 and s.kind=7 and coalesce(s.extra,'')='' and d.kind=7 and coalesce(d.extra,'')!='';
"
# source_endpoint_nodes|49
# source_implements|50
# controller_nodes|19
# minimal_nodes|30
# minimal_links|31
# minimal_named_handlers|21
# minimal_lambda_handlers|10
# minimal_names_with_empty_param|11
# openapi_doc_nodes|25
# openapi_routes_to_source|25
# openapi_distinct_source|16
```

## Counts

### Endpoint totals

| Item | True | Found | Missing | Wrong |
|---|---:|---:|---:|---:|
| Source endpoint nodes (unique verb + path) | 49 | 49 | 0 | 0 |
| `IMPLEMENTS` links from source endpoints | 50 | 50 | 0 | 0 |
| — controller endpoints (conventional) | 19 | 19 | 0 | 0 |
| — controller actions returning `IActionResult` | 17 | 17 | 0 | 0 |
| — public controller helper methods emitted as `ANY` | 2 | 2 | 0 | 0 |
| — minimal API endpoint nodes (unique verb + path) | 30 | 30 | 0 | 0 |
| — minimal API handler links (`IMPLEMENTS`) | 31 | 31 | 0 | 0 |
| Minimal API endpoints whose named route parameters keep names | 11 | 0 | 11 | 0 |

The 31 minimal API registrations collapse to 30 endpoint nodes because
`GET /api/catalog/items` is registered for both v1 and v2; that node has two
`IMPLEMENTS` links. The 19 controller endpoints are the 17 `IActionResult`
actions plus `CreateScopeViewModel` in `ConsentController` and
`DeviceController`, which are public methods without `[NonAction]` and are
therefore conventional actions under ASP.NET action discovery.

### Forms and current coverage

| Area | Form observed in eShop | Frequency | Found / coverage | Current support folder |
|---|---|---:|---|---|
| Controllers | Conventional controller classes mapped by `MapDefaultControllerRoute()` | 7 classes, 19 endpoints | 19/19 endpoints and links, paths `/{Controller}/{Action}`, no class `[Route]` | `support/csharp/web/aspnet/` (`rules.yaml`, `example/`) |
| Controllers | `[HttpGet]` / `[HttpPost]` on conventional actions | 8 GET, 6 POST | 14/14 endpoints correct | `support/csharp/web/aspnet/` |
| Controllers | Public conventional method without a verb attribute → `ANY` | 5 (3 actions + 2 helpers) | 5/5 correct; verb not guessed | `support/csharp/web/aspnet/` |
| Controllers | Class `[Route]`, `[ApiController]`, `[controller]` / `[action]` tokens, inherited/partial `[Route]` | 0 | Covered by the support example, not exercised by eShop | `support/csharp/web/aspnet/` |
| Attributes | `[HttpPut]`, `[HttpDelete]`, `[HttpPatch]` | 0 | Listed in `rules.yaml` only, not in the support example or eShop | `support/csharp/web/aspnet/` |
| Attributes | `[HttpHead]`, `[HttpOptions]`, `[AcceptVerbs]`, `[NonAction]` | 0 | Covered by the support example, not exercised by eShop | `support/csharp/web/aspnet/` |
| Attributes | Action-level route template without a class `[Route]` | 0 | Skipped in the support example; ranked gap 2 | `support/csharp/web/aspnet/` |
| Minimal APIs | `MapGet` / `MapPost` / `MapPut` / `MapDelete` / `MapMethods` | 18 / 6 / 4 / 2 / 1 = 31 registrations | 31/31 handler links on 30 nodes; verbs and paths joined correctly | `support/csharp/web/minimal-api/` + `rules/needs/offers.json` |
| Minimal APIs | `MapGroup` prefixes from `WebApplication`, `IEndpointRouteBuilder` extension parameter, `RouteGroupBuilder`, `NewVersionedApi` result | 5 groups; 27 registrations inside groups | 27/27 paths correct (except named parameter text below); prefixes with and without leading `/` and group route `/` handled | `support/csharp/web/minimal-api/` + `src/languages/csharp/link_minimal.blood`, `link_routes.blood`, `link_rules.blood` |
| Minimal APIs | Named method-group handler | 21 | 21/21 links correct | `support/csharp/web/minimal-api/` |
| Minimal APIs | Lambda handler (inline expression/block; stored local in support example) | 10 | 10/10 handler nodes and links correct | `support/csharp/web/minimal-api/` |
| Minimal APIs | `MapPatch`, `MapHead`, `MapOptions` | 0 | Covered by the support example, not exercised by eShop | `support/csharp/web/minimal-api/` |
| Route conventions | Named route parameters with constraints and optional markers | 11 endpoints, 13 occurrences (8 with `:int`, 2 with `:minlength(1)`, 1 bare name, 2 optional `?`) | 0/13 names preserved: every `{...}` becomes `{}`; ranked gap 1 | Missing; current code in `src/languages/csharp/link_rules.blood` |
| Route joining | OpenAPI operations in `Catalog.API.json` and `Catalog.API_v2.json` | 25 described operations | 25 `ROUTES_TO` links to 16 distinct minimal API source nodes; no missing join | described-offer route join |

## Ranked gaps

### 1. Minimal API named route parameters are erased

- **Frequency:** 11/31 minimal API endpoints, 13 parameter occurrences in
  eShop: `{id:int}`, `{orderId:int}`, `{name:minlength(1)}`,
  `{text:minlength(1)}`, `{typeId}`, `{brandId?}`, `{brandId:int?}`.
- **Current behavior:** `route_path_norm` in
  `src/languages/csharp/link_rules.blood` calls `route_text` and then replaces
  every `{...}` with `{}`. Endpoint names and lambda handler names become
  `http:GET:/api/catalog/items/{}`, `handler of DELETE /api/webhooks/{}`, and
  so on. Controllers already preserve names via `route_text` (`{id:int}` →
  `{id}`).
- **Bounded task candidate:** preserve parameter names and strip constraints
  and optional `?` in the minimal API path normalizer only, keeping existing
  literal path normalization and handlers. Files:
  `src/languages/csharp/link_rules.blood` (`route_path_norm` / shared
  `route_text`), `support/csharp/web/minimal-api/example/expected/graph.txt`.
  Input: `api.MapGet("/items/{id:int}", Get);` and
  `api.MapGet("/items/type/{typeId}/brand/{brandId?}", List);`. Output:
  `http:GET:/api/catalog/items/{id}` and
  `http:GET:/api/catalog/items/type/{typeId}/brand/{brandId}`.
- **Edge cases to keep in the example:** `{id:int}` → `{id}`;
  `{id:int?}`, `{brandId?}` → `{id}`, `{brandId}`; `{name:minlength(1)}` →
  `{name}`; multiple parameters in one path stay in order; unknown/dynamic
  path gives no endpoint; literal `{}` in a non-parameter path is unchanged;
  controller `route_text` behavior is unchanged; Go path normalization is
  unchanged.
- **Proof sketch:** rebuild, index eShop, and assert
  `select count(*) from node where kind=7 and extra='aspnet-minimal-api' and name like '%{}%'`
  is 0; assert the 11 source paths carry `{id}`, `{name}`, `{text}`,
  `{typeId}`, `{brandId}`, `{orderId}` as written; assert 30 minimal endpoint
  nodes and 31 handler links still match; assert OpenAPI still has 25
  `ROUTES_TO` links to 16 source nodes; update the minimal API example with
  `python3 tools/examples.py --write minimal-api` and run that example.

### 2. Action-level attribute route without a class `[Route]` is skipped

- **Frequency:** 0 in eShop. This is an attribute-routing form that the
  current support example explicitly leaves out (`HelperController.TemplateAction`,
  `NoRouteController.Orphan`, `AttrController.Routed`). Do not open an
  implementation task from this sample alone; open it when a real repository
  uses the form.
- **Current behavior:** `apply_conventional` skips a conventional action when
  an HTTP verb attribute has a template, and the `aspnet-endpoint` table rule
  requires `class_any: [Route]`. An action such as
  `[HttpGet("template/{id}")]` on a controller without a class `[Route]` gives
  no endpoint.
- **Bounded task candidate:** emit an attribute-routed endpoint when a verb
  attribute has a literal action template and the class has no `[Route]`,
  using the action template as the route path; keep the existing class-route
  join for classes that have `[Route]`. Files:
  `support/csharp/web/aspnet/rules.yaml` (or a small rule split),
  `src/languages/csharp/link_conventional.blood`, and
  `support/csharp/web/aspnet/example/expected/graph.txt`. Input:
  `class HelperController : Controller { [HttpGet("template/{id}")] public
  IActionResult TemplateAction(int id) => null; }`. Output:
  `http:GET:/template/{id}` with `HelperController.TemplateAction` →
  `IMPLEMENTS`.
- **Edge cases:** class `[Route]` still joins first (existing behavior);
  leading `/` action template stays absolute; `{id:int}` keeps `{id}`;
  multiple templates/verbs are not guessed; `[NonAction]` still skips;
  controller without `MapDefaultControllerRoute()` gives no conventional
  endpoint but action-level attribute routes are still attribute routes.
- **Proof sketch:** add the form to the ASP.NET support example and its
  lookalike (class route, private method, `[NonAction]`); rebuild and run
  `python3 tools/examples.py aspnet`; assert the skipped cases stay absent and
  existing 19 eShop conventional endpoints do not change.

### 3. Custom conventional controller route patterns are ignored

- **Frequency:** 0 in eShop. eShop uses only `MapDefaultControllerRoute()`
  and the support example covers only that call. Open this only after a real
  repository uses `MapControllerRoute` or `MapAreaControllerRoute`.
- **Current behavior:** the controller gate recognizes `MapDefaultControllerRoute()`,
  `AddControllers*`, and `AddMvc*`; the conventional rule always emits
  `/{Controller}/{Action}`. There is no gate or template handling for
  `app.MapControllerRoute(name, pattern)` or
  `app.MapAreaControllerRoute(...)`.
- **Bounded task candidate:** parse a literal `MapControllerRoute` pattern
  and use its tokens for conventional controller endpoints; support
  `{controller}`, `{action}`, literal prefix parts, and optional `{id?}`
  without guessing dynamic patterns. Files:
  `src/languages/csharp/link_minimal.blood` (gate),
  `src/languages/csharp/link_conventional.blood`,
  `support/csharp/web/aspnet/rules.yaml`, and the ASP.NET support example.
  Input: `app.MapControllerRoute("default", "api/{controller}/{action}");` and
  `class HomeController : Controller { [HttpGet] public IActionResult Index()
  => null; }`. Output: `http:GET:/api/Home/Index` with
  `HomeController.Index` → `IMPLEMENTS`.
- **Edge cases:** `{controller=Home}/{action=Index}/{id?}` matches the default
  route; a literal prefix is kept; unknown/dynamic pattern gives no
  conventional endpoints; an area route is not guessed without its area
  values; `MapDefaultControllerRoute` unchanged; attribute-routed controllers
  unchanged; controllers not mapped by any route call produce nothing.
- **Proof sketch:** add `MapControllerRoute` with a literal prefix and a
  dynamic-pattern lookalike to the support example; rebuild and run
  `python3 tools/examples.py aspnet`; index eShop and assert the 19
  conventional endpoints and all minimal API results are unchanged when no
  custom route pattern exists.

## Open

- Only the public `dotnet/eShop` repository was available for this check. Forms
  absent here (attribute-routed controllers, `[ApiController]`, `[Route]`
  tokens, `MapPatch`/`MapHead`, custom route patterns, nested `MapGroup`
  calls, `MapControllers()`) are covered by support examples where noted, not
  by real-use frequency; another public ASP.NET Core project would be needed
  to rank them.
- eShop has no `[Route]` or `[ApiController]` controller and no
  `[NonAction]`; its conventional controllers rely on
  `MapDefaultControllerRoute()` and `AddControllersWithViews()`.
- The two public `CreateScopeViewModel` helper methods in the Identity
  controllers are emitted as `ANY` conventional endpoints. ASP.NET action
  discovery treats public methods without `[NonAction]` as actions, so they
  are counted true here; whether to filter helpers by return type is a
  separate product decision, not a routing bug found by this check.
- OpenAPI source and described endpoint nodes currently join through
  `ROUTES_TO` despite minimal API paths displaying `{}`; preserving parameter
  names in gap 1 should make those labels exact without changing the join
  count.
