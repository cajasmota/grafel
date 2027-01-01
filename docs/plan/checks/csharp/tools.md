# Depth check: C# logging, validation, mapping and configuration binding

Checked 2026-12-31 against the public `dotnet/eShop` sample at `f75cb1d`
(547 tracked `.cs` files, 557 files indexed). It is the only C# repository in
the local corpus; no private repository name or path is recorded. Source counts
are line counts from `git grep` unless marked call sites or classes; graph
counts are from one index. No framework support folder exists for any form
below: the generic C# extractor covers imports, base types and some outside
calls only.

## Commands (every number)

```sh
. tools/env.sh
E=<public eShop checkout at f75cb1d>
OUT=<temporary index folder>
GRAFEL_METRICS=0 ./grafel index "$E" "$OUT/eshop"   # 557 files, 2074 functions, 2417 calls
git -C "$E" ls-files '*.cs' | wc -l                  # 547

# Serilog, AutoMapper, NLog and log4net (all tracked files)
git -C "$E" grep -niE 'serilog|automapper' | wc -l   # 0
git -C "$E" grep -nE '(^|[^A-Za-z])(NLog|log4net)([^A-Za-z]|$)' -- '*.cs' | wc -l  # 0

# FluentValidation
git -C "$E" grep -nE 'PackageReference.*FluentValidation|PackageVersion.*FluentValidation' -- '*.csproj' '*.props' | wc -l  # 4 (2 refs, 2 versions)
git -C "$E" grep -nE 'FluentValidation' -- '*.cs' | wc -l      # 3 lines (1 using, 1 global using, 1 comment)
for p in AbstractValidator RuleFor NotEmpty MaximumLength WithMessage Must ValidateAsync AddValidatorsFromAssemblyContaining IValidator\< ValidationException; do
  printf '%-36s ' "$p"; git -C "$E" grep -nE "$p" -- '*.cs' | wc -l
done
# 4, 10, 9, 1, 3, 1, 1, 1, 2, 1

# Logging
for p in 'ILogger<' 'ILogger ' 'ILoggerFactory' 'LogInformation(' 'LogWarning(' 'LogDebug(' 'LogTrace(' 'LogError(' 'IsEnabled(' 'BeginScope(' 'LoggerMessage' 'builder\.Logging' 'mauiAppBuilder\.Logging' 'using Microsoft\.Extensions\.Logging'; do
  printf '%-34s ' "$p"; git -C "$E" grep -nE "$p" -- '*.cs' | wc -l
done
# 76, 13, 1, 57, 8, 15, 12, 9, 28, 2, 3, 2, 1, 14

# Configuration and options
for p in 'IOptions<' 'IOptionsMonitor<' 'IConfiguration' 'AddOptions<' 'BindConfiguration\(' '\.Configure<' 'GetSection\(' 'GetConnectionString\(' 'GetRequiredValue\(' 'using Microsoft\.Extensions\.Configuration' 'ConfigurationBuilder'; do
  printf '%-28s ' "$p"; git -C "$E" grep -nE "$p" -- '*.cs' | wc -l
done
# 8, 2, 7, 4, 4, 4, 6, 3, 9, 10, 2
git -C "$E" grep -nF 'GetValue(' -- '*.cs' | wc -l          # 45 lines; 2 are configuration reads, rest UI/try-get
git -C "$E" grep -nE '(Configuration|configuration)\[' -- '*.cs' | wc -l  # 23 indexer lines
```

Graph counts used:

```sh
sqlite3 "$OUT/eshop/graph.db" "select count(*) from link l join outside o on o.id=abs(l.dst) where l.dst<0 and o.name='ext:FluentValidation';"   # 2 imports
sqlite3 "$OUT/eshop/graph.db" "select count(*) from link l join outside o on o.id=abs(l.dst) where l.dst<0 and o.name='ext:AbstractValidator';" # 4 base links
sqlite3 "$OUT/eshop/graph.db" "select count(*) from link l join outside o on o.id=abs(l.dst) where l.dst<0 and o.name like '%AddValidatorsFromAssemblyContaining%';" # 1
sqlite3 "$OUT/eshop/graph.db" "select count(*) from link l join outside o on o.id=abs(l.dst) where l.dst<0 and o.name like '%RuleFor%';"        # 0
sqlite3 "$OUT/eshop/graph.db" "select count(*) from link l join outside o on o.id=abs(l.dst) where l.dst<0 and (o.name like '%Serilog%' or o.name like '%AutoMapper%');" # 0
sqlite3 "$OUT/eshop/graph.db" "select count(*) from link l join outside o on o.id=abs(l.dst) where l.dst<0 and o.name in ('ext:Microsoft.Extensions.Options','ext:Microsoft.Extensions.Logging','ext:Microsoft.Extensions.Logging.Abstractions');" # 21 imports (7 options, 14 logging)
sqlite3 "$OUT/eshop/graph.db" "select o.name, count(*) from link l join outside o on o.id=abs(l.dst) where l.dst<0 and o.name in ('ext:builder.Services.Configure','ext:System.Text.Json.Serialization.IServiceCollection.Configure') group by o.name;"
# ext:System.Text.Json.Serialization.IServiceCollection.Configure|2
# ext:builder.Services.Configure|2
sqlite3 "$OUT/eshop/graph.db" "select count(*) from link l join outside o on o.id=abs(l.dst) where l.dst<0 and o.name='ext:builder.Services.AddOptions';" # 4
sqlite3 "$OUT/eshop/graph.db" "select count(*) from link l join outside o on o.id=abs(l.dst) where l.dst<0 and o.name like '%BindConfiguration%';" # 0
sqlite3 "$OUT/eshop/graph.db" "select count(*) from link l join outside o on o.id=abs(l.dst) where l.dst<0 and o.name like '%Configuration.GetSection%';" # 4 links
sqlite3 "$OUT/eshop/graph.db" "select count(*) from link l join outside o on o.id=abs(l.dst) where l.dst<0 and o.name like '%Configuration.GetValue';"      # 2
sqlite3 "$OUT/eshop/graph.db" "select count(*) from link l join outside o on o.id=abs(l.dst) where l.dst<0 and o.name like '%Configuration.GetConnectionString';" # 3
sqlite3 "$OUT/eshop/graph.db" "select count(*) from link l join outside o on o.id=abs(l.dst) where l.dst<0 and o.name like '%GetRequiredValue%';" # 5
sqlite3 "$OUT/eshop/graph.db" "select count(*) from link l join outside o on o.id=abs(l.dst) where l.dst<0 and o.name like '%ILogger.Log%';"      # 7 misattributed LogInformation links
```

## Counts

### Serilog and built-in logging

| Form | Frequency | Current support folder | Coverage now |
|---|---:|---|---|
| Serilog packages, usings, configuration and logger calls | 0 | none (`support/csharp/logging/serilog/` absent; same for NLog/log4net) | Not observed; 0 graph links. NLog and log4net are also 0. |
| `ILogger<T>` / non-generic `ILogger` / `ILoggerFactory` declarations | 76 / 13 / 1 lines | none (`support/csharp/language/` has no logging entries) | Generic imports only: 14 outside import links (`Microsoft.Extensions.Logging` 8, `.Abstractions` 6); 0 typed declaration or member links. |
| Logging level calls (`LogInformation`, `LogWarning`, `LogDebug`, `LogTrace`, `LogError`) | 57 / 8 / 15 / 12 / 9 lines (101 total) | none | Only 7 `LogInformation` outside links exist, misattributed to `ext:eShop.WebApp.Components.ILogger.LogInformation` (6) and `ext:Microsoft.Extensions.Options.ILogger.LogInformation` (1); other level calls have 0 typed links. |
| `IsEnabled` / `BeginScope` calls | 28 / 2 lines | none | 0 typed logger links. |
| `[LoggerMessage]` source-generated logging | 3 declarations | none | 0 facts or typed links; methods stay ordinary partial methods. |
| Logging pipeline calls (`builder.Logging.AddOpenTelemetry`, `builder.Logging.AddDebug`, `mauiAppBuilder.Logging.AddDebug`) | 3 lines (1 each; 2 match `builder\.Logging`, 1 matches `mauiAppBuilder\.Logging`) | none | 3 generic outside calls (`ext:builder.Logging.AddOpenTelemetry`, `ext:builder.Logging.AddDebug`, `ext:mauiAppBuilder.Logging.AddDebug`); no provider or sink fact. |

### FluentValidation

| Form | Frequency | Current support folder | Coverage now |
|---|---:|---|---|
| Package references (`FluentValidation`, `FluentValidation.DependencyInjectionExtensions`) | 2 refs in 1 project; 2 central versions | none (`support/csharp/validation/fluentvalidation/` absent) | No framework rule; package files are not extracted as graph facts. |
| `using FluentValidation` | 2 lines (1 local, 1 global) | none (generic C# extractor) | 2 outside import links: `ext:FluentValidation` (2/2). |
| `AbstractValidator<T>` subclasses | 4 classes | none (generic C# base link) | 4 `EXTENDS` links to `ext:AbstractValidator` (4/4); generic argument/target type is not recorded. |
| `RuleFor` rules and validator clauses | 10 `RuleFor`; 9 `NotEmpty`, 1 `MaximumLength`, 3 `WithMessage`, 1 `Must` | none | 0 rule facts or typed links. |
| `IValidator<T>` declarations | 2 lines (field + constructor parameter in `ValidatorBehavior<TRequest,TResponse>`) | none | 0 typed `IValidator` links. |
| `ValidateAsync` call | 1 call in `ValidatorBehavior` | none | 0 typed call links. |
| `AddValidatorsFromAssemblyContaining` registration | 1 call | none (generic outside call) | 1 outside call link: `ext:builder.Services.AddValidatorsFromAssemblyContaining`. |
| `ValidationException` construction | 1 | none | 0 typed link; the exception type stays unresolved. |

### AutoMapper

| Form | Frequency | Current support folder | Coverage now |
|---|---:|---|---|
| AutoMapper packages, usings, profiles | 0 | none (`support/csharp/mapping/automapper/` absent) | Not observed; 0 graph links. |
| `CreateMap<TSource,TDestination>`, `ForMember`, `IMapper`, `Map<T>`, `ProjectTo<T>` | 0 / 0 / 0 / 0 / 0 | none | Not observed; no mapping facts or links. |

### Configuration binding and options

| Form | Frequency | Current support folder | Coverage now |
|---|---:|---|---|
| `IConfiguration` declarations/injections | 7 lines | none | 0 typed `IConfiguration` links. |
| `using Microsoft.Extensions.Configuration` | 10 lines | none | 0 outside import links for this namespace. |
| `IOptions<T>` declarations/injections | 8 lines in 5 files | none | 0 typed `IOptions<T>` links; option type arguments are not recorded. |
| `IOptionsMonitor<T>` declarations/injections | 2 lines (1 production constructor injection, 1 test substitute) | none | 0 typed `IOptionsMonitor<T>` links; the test also yields an unrelated `ext:options.CurrentValue.Returns` outside call. |
| `AddOptions<T>().BindConfiguration(...)` | 4 registrations (`CatalogOptions`, `BackgroundTaskOptions`, `PaymentOptions`, `WebhookClientOptions`) | none (generic outside call) | 4 generic `ext:builder.Services.AddOptions` calls (4/4), but 0 `BindConfiguration` links and 0 binding facts. |
| `Configure<T>` | 4 calls (2 `EventBusSubscriptionInfo` actions, 1 `EventBusOptions` from a section, 1 `OpenTelemetryLoggerOptions` action) | none (generic outside call) | 4 generic outside calls under `ext:builder.Services.Configure` and `ext:System.Text.Json.Serialization.IServiceCollection.Configure`; no typed option target or binding fact. |
| `GetSection` | 6 calls | none (partial generic outside calls) | 4 unique links (`builder.Configuration.GetSection` 3, `app.Configuration.GetSection` 1) covering 5/6 call sites; the local `configuration.GetSection` in the transformer has no link. |
| `GetValue` configuration reads | 2 calls (45 total `GetValue(` lines include 43 UI/try-get lines) | none (generic outside call) | 2 `ext:builder.Configuration.GetValue` links (2/2). |
| `GetConnectionString` | 3 calls | none (generic outside call) | 3 `ext:builder.Configuration.GetConnectionString` links (3/3). |
| Local `GetRequiredValue` extension | 1 declaration + 8 call lines (9 call sites) | not a support-folder form | 5 unique links over 9 call sites: 2 `ext:builder.Configuration.GetRequiredValue`, 3 `?GetRequiredValue`; no link to the local extension declaration. Project namespace equals framework namespace, so this is a generic C# resolution gap, not support scope. |
| Direct configuration indexer `configuration[...]` | 23 lines (including 2 test writes) | none | 0 typed read/write links or key facts. |
| Option classes bound by registration | 5 `*Options` classes plus `EventBusSubscriptionInfo` | none | Type nodes exist (6), but no binding facts or binding links; ordinary type-use links are unrelated. |
| `Bind(...)` / `IOptionsSnapshot<T>` / `GetRequiredSection` | 0 | none | Not observed in this corpus. |

## Ranked gaps

1. **Configuration binding and typed configuration/options.**
   Missing: 4 `AddOptions<T>().BindConfiguration`, 4 `Configure<T>`, 8 `IOptions<T>`, 2 `IOptionsMonitor<T>`, 7 `IConfiguration`, 6 `GetSection` and 23 indexer lines have only partial generic outside calls and 0 typed option/configuration links or binding facts. First bounded task: share the single folder `support/csharp/extensions/microsoft-extensions/` named in `docs/plan/checks/csharp/other-depth.md` (this check supersedes any separate `extensions/configuration/` or `extensions/logging/` folder) for `Microsoft.Extensions.Configuration.IConfiguration`/`IConfigurationSection`, `Microsoft.Extensions.Options.IOptions<T>`/`IOptionsMonitor<T>`, `AddOptions`/`Configure`/`BindConfiguration`, `GetSection`/`GetValue`/`GetConnectionString`; emit typed outside calls plus sorted binding facts on literals. Proof sketch: input `builder.Services.AddOptions<OrderOptions>().BindConfiguration("Order");`, `builder.Services.Configure<EventBusOptions>(builder.Configuration.GetSection("EventBus"));` and constructor `IOptions<OrderOptions> options`; expect typed calls and binding facts `OrderOptions <- Order`, `EventBusOptions <- EventBus`, plus `IOptions<T>` dependency links; lookalike: MAUI `view.GetValue(CircleProperty)`, the 43 non-configuration `GetValue`/`TryGetValue` lines, a project-local `BindConfiguration` method and dynamic section names stay unresolved; no framework name enters shared `src/`. The project-local `GetRequiredValue` extension (9 call lines, 5 links; local extension ignored) is out of support scope: the project namespace equals the framework namespace and hides import links, a generic C# resolution gap.

2. **Microsoft.Extensions.Logging typed calls and logger declarations.**
   Missing: 76 `ILogger<T>` and 13 non-generic `ILogger` declarations, 1 `ILoggerFactory`, 101 level-method call lines, 28 `IsEnabled`, 2 `BeginScope` and 3 `[LoggerMessage]` declarations have only imports and 7 misattributed `LogInformation` links. First bounded task: extend the shared `support/csharp/extensions/microsoft-extensions/` folder named in `docs/plan/checks/csharp/other-depth.md` for `Microsoft.Extensions.Logging.ILogger`/`ILogger<T>`/`ILoggerFactory` and the used members `LogInformation`/`LogWarning`/`LogDebug`/`LogTrace`/`LogError`/`IsEnabled`/`BeginScope`, typing the receiver through constructor or property declarations; add `[LoggerMessage]` facts only if the same example covers them. Proof sketch: input `class OrderService(ILogger<OrderService> logger) { void M() { if (logger.IsEnabled(LogLevel.Debug)) logger.LogInformation("created {Id}", 1); } }`; expect `CALLS outside ext:Microsoft.Extensions.Logging.ILogger.IsEnabled` and `...LogInformation` from `M`, with the `ext:Microsoft.Extensions.Logging` import unchanged; lookalike: a project `class ILogger` with its own `LogInformation`, an untyped logger receiver and MAUI `GetValue` give no Microsoft link; do not add a Serilog rule from this task.

3. **FluentValidation validator targets and rule facts.**
   Missing: 4 `AbstractValidator<T>` target types, 10 `RuleFor` rules (9 `NotEmpty`, 1 `MaximumLength`, 3 `WithMessage`, 1 `Must`), 2 `IValidator<T>` mentions, 1 `ValidateAsync` call, 1 `ValidationException` construction and the registration call have only generic base/import/registration links. First bounded task: add `support/csharp/validation/fluentvalidation/` (`about.yaml`, `library.yaml`, `rules.yaml`, `example/`) for `AbstractValidator<T>`, `IValidator<T>`, `ValidationException`, `RuleFor`/`ValidateAsync` and `AddValidatorsFromAssemblyContaining`; emit a validator target fact and sorted rule facts (property plus validator method/literal) on existing nodes. Proof sketch: input `class CreateOrderValidator : AbstractValidator<CreateOrder> { public CreateOrderValidator() { RuleFor(x => x.City).NotEmpty().MaximumLength(50); RuleFor(x => x.Items).Must(HaveItems).WithMessage("none"); } }` and `ValidatorBehavior` calling `ValidateAsync(request, ct)` through `IEnumerable<IValidator<TRequest>>`; expect validator fact `CreateOrder`, sorted rule facts for `City` and `Items`, and typed calls to `ext:FluentValidation...`; lookalike: local `class AbstractValidator<T>`, local `RuleFor` extension and DataAnnotations `Validator.TryValidateObject` stay non-FluentValidation; unknown chained rule methods stay unresolved.

4. **AutoMapper mapping profiles and map calls (deferred; 0 observed).**
   Missing: 0 package refs, usings, profiles, `CreateMap`, `IMapper`, `Map` or `ProjectTo` sites and 0 graph links. First bounded task (blocked until a public C# repository with AutoMapper is added): add `support/csharp/mapping/automapper/` (`about.yaml`, `library.yaml`, `rules.yaml`, `example/`) for `Profile`, `CreateMap<TSource,TDestination>()`, `ForMember`, `IMapper.Map<T>` and `ProjectTo<T>`; emit a source-to-destination mapping fact and typed outside calls. Proof sketch: input `class OrderProfile : Profile { public OrderProfile() { CreateMap<Order, OrderDto>().ForMember(d => d.Id, o => o.MapFrom(s => s.OrderId)); } }` and `class Handler(IMapper mapper) { OrderDto M(Order o) => mapper.Map<OrderDto>(o); }`; expect one mapping fact `Order -> OrderDto` and `CALLS outside ext:AutoMapper.IMapper.Map`; lookalike: local `CreateMap`/`Map` helper, Mapster or manual mapping and an unresolved destination type give no AutoMapper fact or link; do not create a synthetic-only rule while the corpus has zero AutoMapper.

5. **Serilog structured logging (deferred; 0 observed).**
   Missing: 0 package refs, `using Serilog`, `UseSerilog`, `Log.Logger` calls or appsettings sinks and 0 graph links. First bounded task (blocked until a public C# repository with Serilog is added): add `support/csharp/logging/serilog/` (`about.yaml`, `rules.yaml`, `example/`) for `UseSerilog`, `Log.Logger` and `ILogger` calls, `ReadFrom.Configuration`, and literal sinks/levels in `appsettings.json`; emit typed outside calls and configuration facts for literal values. Proof sketch: input `builder.Host.UseSerilog((ctx, cfg) => cfg.ReadFrom.Configuration(ctx.Configuration).WriteTo.Console());` and `Log.Information("Order {Id} created", id);` with `appsettings.json` `Serilog:WriteTo:0:Name=Console`; expect typed `CALLS outside ext:Serilog...UseSerilog` and `...Log.Information` plus sink facts; lookalike: a project `UseSerilog` extension and `Microsoft.Extensions.Logging.LogInformation` give no Serilog link; do not create a synthetic-only rule while the corpus has zero Serilog.

## Open

- Only one public C# repository is available; Serilog and AutoMapper have zero real forms, and FluentValidation appears only in `Ordering.API` (4 validators). Frequencies are a bounded single-sample check, not a C# population estimate.
- Graph `CALLS` counts are function-level links: repeated calls in one function collapse. Thus 9 `GetRequiredValue` call sites give 5 links, and 6 `GetSection` call sites give 4 links; source line counts remain the counts in the Commands section.
- No framework support folder covers these forms; `support/csharp/language/library*.yaml` has no logging, configuration or options entries. The built-in `Microsoft.Extensions.Logging` forms are counted only as the adjacent logging baseline because Serilog is absent.
- No `docs/plan` change is made outside this document, and no private repository name or path is used.
- Source counts were re-run against the local eShop corpus copy; every frequency corresponds to a shown command above. Graph counts retain the saved index values because no index was rebuilt here.
