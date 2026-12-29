# Check on a real project: C#
Checked 2026-12-28. Project (read only): `~/Developer/grafel-work/corpora/eShop` at `f75cb1d` (547 tracked `.cs` files); it is the only project given and is present. "True" is read from source (`git grep` and reading), never from grafel.
Counting rules:
- Endpoints: controller actions using conventional or attribute routes, plus minimal API `MapGet`/`MapPost`/`MapPut`/`MapDelete`/`MapPatch`/`MapMethods` registrations; gRPC, Duende IdentityServer framework endpoints, UI pages and framework handlers (`MapHealthChecks`, `MapForwarder`) with no app function are not counted. "With function" = endpoint node with an `IMPLEMENTS` link.
- EF Core tables: current model tables in the latest `*ModelSnapshot.cs` (18 `ToTable` occurrences = 17 distinct names; dropped migrations ignored), including the 7 ASP.NET Identity tables. Links: one per named function, table and direction for an explicit EF query/write (`Where`/`Find`/`Single`/`Any`/`Count`/`ToList`, `Add`/`AddRange`/`Remove`/`RemoveRange`/`Update`, `Entry(...).State`, `Entry(...).Collection(...).LoadAsync`). Navigation `Include` is not a separate table; helpers are not expanded; mutating a tracked object without an explicit write call is not a write.
- Integration events: 13 logical names (31 `: IntegrationEvent` declarations across services). A sender creates and passes a concrete event to a bus/outbox wrapper; generic bus methods are not event-specific. A receiver is `Handle(TEvent)` on an `IIntegrationEventHandler<TEvent>` registered by `AddSubscription`.

## Commands (every number)
```sh
. tools/env.sh
T=/private/var/folders/6f/1pcqcm250bg1zc4w6yx1x5fm0000gn/T/opencode/t976
GRAFEL_METRICS=0 ./grafel index ~/Developer/grafel-work/corpora/eShop $T/eshop
E=~/Developer/grafel-work/corpora/eShop
git -C $E rev-parse --short HEAD                                      # f75cb1d
git -C $E ls-files '*.cs' | wc -l                                     # 547
git -C $E grep -nE '^[[:space:]]*public (async )?(Task<IActionResult>|IActionResult)' -- 'src/Identity.API' | wc -l  # 17
git -C $E grep -nE '\.Map(Get|Post|Put|Delete|Patch|Methods)\(' -- 'src/*.cs' 'src/**/*.cs' | wc -l  # 31
git -C $E grep -nE 'b\.ToTable\(' -- 'src/**/*ModelSnapshot.cs' | wc -l  # 18 occurrences
git -C $E grep -hE 'b\.ToTable\(' -- 'src/**/*ModelSnapshot.cs' | sed -E 's/.*ToTable\("([^"]+)".*/\1/' | sort -u | wc -l  # 17
git -C $E grep -hE '^[[:space:]]*public record .*IntegrationEvent.*: IntegrationEvent' -- 'src/**/*.cs' | wc -l  # 31
git -C $E grep -hE '^[[:space:]]*public record .*IntegrationEvent.*: IntegrationEvent' -- 'src/**/*.cs' | sed -E 's/^[[:space:]]*public record ([A-Za-z0-9_]+).*/\1/' | sort -u | wc -l  # 13
git -C $E grep -nE 'AddSubscription<' -- 'src/**/*.cs' | grep -v 'EventBus/Extensions' | wc -l  # 18
git -C $E grep -nE 'new [A-Za-z0-9_]*IntegrationEvent' -- 'src/**/*.cs' | wc -l  # 14 (13 sends + log entry)
# True EF links: reading the 139 hits above -> 38 links (26 reads, 12 writes); counted by reading, no command
git -C $E grep -nE '(Context|context|_context|db)\.(CatalogItems|CatalogBrands|CatalogTypes|Orders|Buyers|Subscriptions|Set<|FindAsync|Entry|Add\(|Remove\(|Update\()|\.Entry\(|Set<|Context\.' -- 'src/**/*.cs' | grep -vE 'Migrations/|Designer|Snapshot'
sqlite3 $T/eshop/graph.db "select 'endpoint_nodes',count(*) from node where kind=7 union all select 'endpoint_implements',count(*) from link l join node d on d.id=l.dst where l.kind=4 and d.kind=7 union all select 'table_nodes',count(*) from node where kind=9 union all select 'table_maps',count(*) from link where kind=9 union all select 'ef_reads',count(*) from link l join node d on d.id=l.dst where l.kind=14 and d.kind=9 union all select 'ef_writes',count(*) from link l join node d on d.id=l.dst where l.kind=15 and d.kind=9 union all select 'topic_nodes',count(*) from node where kind=8 union all select 'subs',count(*) from link l join node d on d.id=l.dst where l.kind=7 and d.kind=8 union all select 'pubs',count(*) from link l join node d on d.id=l.dst where l.kind=8 and d.kind=8 union all select 'routes_to_endpoints',count(*) from link l join node d on d.id=l.dst where l.kind=6 and d.kind=7;"
# 26, 0, 10, 10, 24, 10, 31, 37, 0, 0
python3 -c "import json;[print(f,sum(len([m for m in v if m.lower() in ('get','post','put','delete','patch','head','options','trace')]) for v in json.load(open(f)).get('paths',{}).values())) for f in ['src/Catalog.API/Catalog.API.json','src/Catalog.API/Catalog.API_v2.json']]"  # 14, 11 = 25
```

## Numbers
### Endpoints
| Item | True | Found | Missing | Wrong |
|---|---:|---:|---:|---:|
| Endpoints with function | 48 | 0 | 48 | 0 |
| — controllers | 17 | 0 | 17 | 0 |
| — minimal APIs | 31 | 0 | 31 | 0 |
Graph has 26 endpoint nodes but 0 `IMPLEMENTS` and 0 `ROUTES_TO`: 25 come from `Catalog.API.json` (14 flows) and `Catalog.API_v2.json` (11), and 1 is the minimal `GET /` lambda. None has a function; no endpoint has a wrong address or function.

### EF Core
| Item | True | Found | Missing | Wrong |
|---|---:|---:|---:|---:|
| Tables | 17 | 10 | 7 | 0 |
| App table `MAPS_TO` links | 10 | 10 | 0 | 0 |
| `READS`/`WRITES` links | 38 (R 26, W 12) | 34 (R 24, W 10) | 4 (R 2, W 2) | 0 |
All 10 app-table nodes and mappings and all 34 found links match source calls (including lambda bodies in `MapCatalogApi` and `MapWebHooksApiV1`).

### Integration events
| Item | True | Found | Missing | Wrong |
|---|---:|---:|---:|---:|
| Event topic names | 13 | 31 (13 correct) | 0 | 18 |
| Sender links (`PUBLISHES_TO`) | 13 | 0 | 13 | 0 |
| Receiver links (`SUBSCRIBES_TO`) | 18 | 37 (18 correct) | 0 | 19 |
The 18 true receivers match the 18 `AddSubscription` calls (`Basket.API/Extensions/Extensions.cs:19`, `Catalog.API/Extensions/Extensions.cs:32-33`, `Ordering.API/Extensions/Extensions.cs:57-61`, `PaymentProcessor/Program.cs:6`, `WebApp/Extensions/Extensions.cs:45-50`, `Webhooks.API/Extensions/Extensions.cs:21-23`) and their 18 handler classes.

## Every difference (file:line)
### Endpoints (48 missing)
- **Controllers (17):** `src/Identity.API/Program.cs:55` calls `MapDefaultControllerRoute()`, but all controllers lack `[Route]`/`[ApiController]`. Missing: `Quickstart/Account/AccountController.cs:39,59,146,165,196` (Login GET/POST, Logout GET/POST, AccessDenied GET); `Account/ExternalController.cs:33,63`; `Consent/ConsentController.cs:32,47`; `Device/DeviceController.cs:27,41,51`; `Grants/GrantsController.cs:32,41`; `Diagnostics/DiagnosticsController.cs:11`; `Home/HomeController.cs:24,39` (last three lack verb attributes; conventional path `/{controller}/{action}/{id?}`).
- **Minimal APIs (31):** `Catalog.API/Apis/CatalogApi.cs:22,27,32,37,42,47,53,60,67,74,79,84,91,100,105,110,114` (17; group `api/catalog`, versions v1/v2, lambdas at 84,91); `Ordering.API/Apis/OrdersApi.cs:10,11,12,13,14,15` (6; group `api/orders`); `Webhooks.API/Apis/WebHooksApi.cs:13,20,35,66` (4; group `/api/webhooks`, all lambdas); `WebhookClient/Endpoints/AuthenticationEndpoints.cs:12` (POST `/logout` lambda); `WebhookClient/Endpoints/WebhookEndpoints.cs:16,31` (OPTIONS `/check` via `MapMethods`, POST `/webhook-received`); `eShop.ServiceDefaults/OpenApi.Extensions.cs:41` (GET `/` lambda; endpoint node exists there, no function link).

### EF Core missing tables (7)
`Identity.API/Data/ApplicationDbContext.cs:8` extends `IdentityDbContext<ApplicationUser>`; the seven tables in `Identity.API/Data/Migrations/ApplicationDbContextModelSnapshot.cs:53,78,103,125,140,159,251` are missing: `AspNetRoles`, `AspNetRoleClaims`, `AspNetUserClaims`, `AspNetUserLogins`, `AspNetUserRoles`, `AspNetUserTokens`, `AspNetUsers`. No app entity class/DbSet names them.

### EF Core missing links (4)
- READ `orderItems`: `Ordering.Infrastructure/Repositories/OrderRepository.cs:27-28` (`GetAsync` -> `_context.Entry(order).Collection(i => i.OrderItems).LoadAsync()`).
- WRITE `orders`: `Ordering.Infrastructure/Repositories/OrderRepository.cs:36` (`Update` -> `_context.Entry(order).State = EntityState.Modified`).
- READ `requests`: `Ordering.Infrastructure/Idempotency/RequestManager.cs:15-16` (`ExistAsync` -> `_context.FindAsync<ClientRequest>(id)`).
- WRITE `requests`: `Ordering.Infrastructure/Idempotency/RequestManager.cs:34` (`CreateRequestForCommandAsync` -> `_context.Add(request)` after a conditional `var`).

### Integration events wrong (19 wrong receiver links, 18 wrong topic nodes)
- **9 command handlers (MediatR, not integration events):** `Ordering.API/Application/Commands/CancelOrderCommandHandler.cs:19` -> `CancelOrderCommand`; `CreateOrderCommandHandler.cs:29` -> `CreateOrderCommand`; `CreateOrderDraftCommandHandler.cs:10` -> `CreateOrderDraftCommand`; `IdentifiedCommandHandler.cs:39` -> `IdentifiedCommand`; `SetAwaitingValidationOrderStatusCommandHandler.cs:19` -> `SetAwaitingValidationOrderStatusCommand`; `SetPaidOrderStatusCommandHandler.cs:19` -> `SetPaidOrderStatusCommand`; `SetStockConfirmedOrderStatusCommandHandler.cs:19` -> `SetStockConfirmedOrderStatusCommand`; `SetStockRejectedOrderStatusCommandHandler.cs:19` -> `SetStockRejectedOrderStatusCommand`; `ShipOrderCommandHandler.cs:19` -> `ShipOrderCommand`.
- **7 domain-event handlers (not integration events):** `Ordering.API/Application/DomainEventHandlers/OrderCancelledDomainEventHandler.cs:23` -> `OrderCancelledDomainEvent`; `OrderShippedDomainEventHandler.cs:23` -> `OrderShippedDomainEvent`; `OrderStatusChangedToAwaitingValidationDomainEventHandler.cs:23` -> `OrderStatusChangedToAwaitingValidationDomainEvent`; `OrderStatusChangedToPaidDomainEventHandler.cs:22` -> `OrderStatusChangedToPaidDomainEvent`; `OrderStatusChangedToStockConfirmedDomainEventHandler.cs:23` -> `OrderStatusChangedToStockConfirmedDomainEvent`; `UpdateOrderWhenBuyerAndPaymentMethodVerifiedDomainEventHandler.cs:19` -> `BuyerAndPaymentMethodVerifiedDomainEvent`; `ValidateOrAddBuyerAggregateWhenOrderStartedDomainEventHandler.cs:20` -> `OrderStartedDomainEvent`.
- **3 interface declarations:** `EventBus/Abstractions/IIntegrationEventHandler.cs:6` -> `TIntegrationEvent`, `:8` -> `IntegrationEvent`, `:13` -> `IntegrationEvent`. These 19 links create 18 spurious topic nodes (9 commands, 7 domain events, `TIntegrationEvent`, `IntegrationEvent`).

### Integration events missing senders (13)
- `Catalog.API/Apis/CatalogApi.cs:399` `UpdateItem` -> `ProductPriceChangedIntegrationEvent` (saved/published at `:402,405`).
- `Catalog.API/IntegrationEvents/EventHandling/OrderStatusChangedToAwaitingValidationIntegrationEventHandler.cs:28,29` `Handle` -> `OrderStockRejectedIntegrationEvent`, `OrderStockConfirmedIntegrationEvent` (published at `:31-32`).
- `Ordering.API/Application/Commands/CreateOrderCommandHandler.cs:32` `Handle` -> `OrderStartedIntegrationEvent` (`:33`).
- `Ordering.API/Application/DomainEventHandlers/OrderCancelledDomainEventHandler.cs:30` -> `OrderStatusChangedToCancelledIntegrationEvent`; `OrderShippedDomainEventHandler.cs:30` -> `OrderStatusChangedToShippedIntegrationEvent`; `OrderStatusChangedToAwaitingValidationDomainEventHandler.cs:33` -> `OrderStatusChangedToAwaitingValidationIntegrationEvent`; `OrderStatusChangedToPaidDomainEventHandler.cs:32` -> `OrderStatusChangedToPaidIntegrationEvent`; `OrderStatusChangedToStockConfirmedDomainEventHandler.cs:30` -> `OrderStatusChangedToStockConfirmedIntegrationEvent`; `ValidateOrAddBuyerAggregateWhenOrderStartedDomainEventHandler.cs:45` -> `OrderStatusChangedToSubmittedIntegrationEvent`.
- `OrderProcessor/Services/GracePeriodManagerService.cs:56` `CheckConfirmedGracePeriodOrders` -> `GracePeriodConfirmedIntegrationEvent` (publish `:60`).
- `PaymentProcessor/IntegrationEvents/EventHandling/OrderStatusChangedToStockConfirmedIntegrationEventHandler.cs:23,27` `Handle` -> `OrderPaymentSucceededIntegrationEvent`, `OrderPaymentFailedIntegrationEvent` (publish `:32`).

## Causes, frequency, and where they belong
| Cause (form of writing) | Count | Belongs in |
|---|---:|---|
| Minimal APIs on `MapGroup` (`var api = app.MapGroup("api/...")`; receiver `RouteGroupBuilder`), extension parameter typed `IEndpointRouteBuilder`, and `MapMethods` | 30 missing endpoints | `src/languages/csharp/link_rules.blood` (`emit_minimal_api`, `receiver_is_app`) + `src/languages/csharp/calls.blood` (`method_group`) + `support/csharp/web/aspnet/example/` |
| Wolverine `class_ends: [Handler, Handlers, Consumer, Consumers]` + `method_name: [Handle, ...]` fires for every C# `*Handler.Handle`, without Wolverine or `IIntegrationEventHandler<T>` | 19 wrong receiver links + 18 wrong topic nodes | `support/csharp/web/wolverine/rules.yaml`; gate in `src/languages/csharp/link_nodes.blood` (`load_rules`) or add a narrow `implements` rule |
| Conventional controllers: class `Controller`, action `[HttpGet]`/`[HttpPost]` with no `[Route]`, `MapDefaultControllerRoute()` | 17 missing endpoints | `support/csharp/web/aspnet/rules.yaml` + `src/languages/csharp/link_rules.blood` |
| Custom `IEventBus.PublishAsync` / outbox wrappers `AddAndSaveEventAsync`, `SaveEventAndCatalogContextChangesAsync`, `PublishThroughEventBusAsync` with a concrete `new XIntegrationEvent` | 13 missing sender links | new `support/csharp/messaging/integration-events/` + `src/languages/csharp/link_rules.blood` call/argument typing |
| Minimal API lambda handlers `async (...) => ...` / `() => ...` have no function node to link | 10 missing function links | `src/languages/csharp/link_rules.blood` (minimal API handler node) |
| `ApplicationDbContext : IdentityDbContext<ApplicationUser>`: base context supplies 7 tables, no app `DbSet`/`ToTable` | 7 missing tables | new `support/csharp/web/identity/` + `src/languages/csharp/ef.blood` (`ef_is_context`, `build_ef_model`) |
| `DbContext.FindAsync<T>`, `context.Add(local)`, `Entry(...).Collection(...).LoadAsync()`, `Entry(...).State = EntityState.Modified` | 4 missing links | `src/languages/csharp/ef.blood`, `support/csharp/data/entity-framework/{model,library}.yaml` |

## Proposal (tasks, 10-20 minutes each, most frequent first)
1. **Minimal API groups, receiver types and `MapMethods`.** Goal: a `Map*` call on a `MapGroup` result or typed `IEndpointRouteBuilder` gives the full address and handler. Folders: `src/languages/csharp/link_rules.blood`, `support/csharp/web/aspnet/example/`. Input: `var api = app.MapGroup("/api/webhooks"); api.MapGet("/{id:int}", Get);` and `app.MapMethods("/check", [HttpMethods.Options], Handler);`. Output: `endpoint http:GET:/api/webhooks/{id}`, `Get -IMPLEMENTS->`; `http:OPTIONS:/check`, `Handler -IMPLEMENTS->`. Edge cases: nested groups join paths; `"/"` in a group is the group path; `{id:int}` -> `{id}`; unknown group value gives nothing; `MapMethods` makes one endpoint per listed verb, unknown method gives nothing; non-route receiver gives nothing.
2. **Gate and narrow Wolverine handlers.** Goal: only real message handlers make topics and `SUBSCRIBES_TO` links. Folders: `support/csharp/web/wolverine/rules.yaml`, `src/languages/csharp/link_nodes.blood` (`load_rules`). Input: `class CreateOrderCommandHandler : IRequestHandler<CreateOrderCommand,bool> { Handle(...) }` vs `class XHandler : IIntegrationEventHandler<XEvent> { Handle(XEvent e) }`. Output: first gives nothing; second gives `topic XEvent` and `XHandler.Handle -SUBSCRIBES_TO-> XEvent`. Edge cases: interface declaration `Handle(T)` gives nothing; project without Wolverine keeps only interface/`AddSubscription` handlers; Wolverine project still matches its convention handlers; same topic name across services is one shared node.
3. **Conventional MVC controllers.** Goal: a controller action with verb attributes and no `[Route]` gets the default `/{controller}/{action}` address when the app maps controllers. Folders: `support/csharp/web/aspnet/rules.yaml`, `src/languages/csharp/link_rules.blood`. Input: `class AccountController : Controller { [HttpGet] public IActionResult Login() }` plus `app.MapDefaultControllerRoute()`. Output: `endpoint http:GET:/Account/Login`, `AccountController.Login -IMPLEMENTS->`. Edge cases: GET and POST overloads give two endpoints at one path; action without a verb attribute gives `http:ANY:/Home/Index` (verb not guessed); class not ending `Controller` or not derived from `Controller`/`ControllerBase` gives nothing; `[Route]` still wins.
4. **Integration event publishes.** Goal: a concrete `new XIntegrationEvent` passed to `PublishAsync` or to a wrapper taking `IntegrationEvent` gives `PUBLISHES_TO` its topic. Folders: new `support/csharp/messaging/integration-events/`, `src/languages/csharp/link_rules.blood`. Input: `var e = new ProductPriceChangedIntegrationEvent(...); await eventBus.PublishAsync(e);` and `await _service.AddAndSaveEventAsync(orderStartedIntegrationEvent);`. Output: `UpdateItem -PUBLISHES_TO-> ProductPriceChangedIntegrationEvent`, `CreateOrderCommandHandler.Handle -PUBLISHES_TO-> OrderStartedIntegrationEvent`. Edge cases: conditional/if branches give both events; ternary cast gives two links; an `IntegrationEvent`-typed parameter with an unknown value gives nothing; generic `logEvt.IntegrationEvent` gives nothing; wrapper takes the event by parameter, not return.
5. **Lambda endpoint functions.** Goal: a minimal API lambda gets a function named after its verb and address and an `IMPLEMENTS` link. Folders: `src/languages/csharp/link_rules.blood`, `support/csharp/web/aspnet/example/`. Input: `app.MapPost("/logout", async (HttpContext c) => { ... });`. Output: `function handler of POST /logout`, `handler of POST /logout -IMPLEMENTS-> http:POST:/logout`. Edge cases: lambda in a group uses the full group path; same path with different verbs gives separate functions; method group handler keeps its named function; lambda with no endpoint due unknown group gives no function.
6. **ASP.NET Identity tables of EF Core.** Goal: `IdentityDbContext<T>` creates the seven standard `AspNet*` table nodes and mappings. Folders: new `support/csharp/web/identity/`, `src/languages/csharp/ef.blood`. Input: `class ApplicationDbContext : IdentityDbContext<ApplicationUser> {}`. Output: shared table nodes `AspNetRoles`, `AspNetUsers`, `AspNetRoleClaims`, `AspNetUserClaims`, `AspNetUserLogins`, `AspNetUserRoles`, `AspNetUserTokens`. Edge cases: custom `ToTable("Users")` replaces the default name; non-generic `IdentityDbContext` still gives the seven; plain `DbContext` unchanged; same table in two contexts is one shared node.
7. **EF calls on `DbContext` and `Entry`.** Goal: context-level `FindAsync<T>`, `Add(local)`, collection `LoadAsync` and `Entry(...).State` give `READS`/`WRITES` to their table. Folders: `src/languages/csharp/ef.blood`, `support/csharp/data/entity-framework/{model,library}.yaml`. Input: `_context.FindAsync<ClientRequest>(id)`, `_context.Add(request)`, `_context.Entry(order).Collection(i => i.OrderItems).LoadAsync()`, `_context.Entry(order).State = EntityState.Modified`. Output: `ExistAsync -READS-> requests`, `CreateRequestForCommandAsync -WRITES-> requests`, `GetAsync -READS-> orderItems`, `Update -WRITES-> orders`. Edge cases: `Unchanged`/`Detached` state gives no write; unknown `FindAsync<T>` type gives nothing; `Add` with a conditional/throw local resolves `ClientRequest`; unknown argument stays unresolved.

## Open
- Only one project is present; no second project was compared. eShop has no package reference to Dapper, Marten or Wolverine, so those three were not checked here.
- gRPC (`Basket.API/Grpc/BasketService.cs`), Duende IdentityServer endpoints and Razor/Blazor pages are outside the endpoint count. Identity tables have no direct app EF links because `UserManager` hides them.
- Tracked-object updates without an explicit write call are not counted (for example `CatalogApi.cs:373-410` `UpdateItem` reads `Catalog` and calls `SaveChangesAsync`, and `OrderStatusChangedToPaidIntegrationEventHandler.cs:15-20` mutates a loaded item).
- The 25 OpenAPI document endpoints have no function and no `ROUTES_TO` link; the 17 minimal API registrations produce 25 versioned operations (v1/v2), so joining them needs its own rule and is not counted as a source endpoint here.
