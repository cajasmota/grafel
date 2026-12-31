# Check on C# depth: messaging, identity, JSON, tests and SDKs

Checked 2026-12-31 on the public eShop repository at `f75cb1d` (547 tracked `.cs` files, 28 `.csproj` files). It is the only C# repository in the local corpus; no private repository name or path is recorded here. Source counts are line counts from `git grep` unless marked declarations or occurrences. Graph coverage is from one index: `GRAFEL_METRICS=0 ./grafel index "$E" "$T/eshop"`. A graph `CALLS` link is one per source function and outside target, so repeated calls in one function collapse; they are called function-level links below.

## Commands (every number)

```sh
. tools/env.sh
E=<public eShop checkout at f75cb1d>
T=$(mktemp -d)
GRAFEL_METRICS=0 ./grafel index "$E" "$T/eshop"

# C# scope and MediatR / Wolverine / MassTransit
git -C "$E" ls-files '*.cs' | wc -l                                      # 547
git -C "$E" ls-files '*.csproj' | wc -l                                   # 28
git -C "$E" grep -n '<PackageReference Include="MediatR"' -- '*.csproj' | wc -l  # 1
git -C "$E" grep -l 'MediatR' -- '*.cs' | wc -l                           # 5
git -C "$E" grep -n 'IRequest<' -- '*.cs' | wc -l                         # 18 lines: 9 declarations, 3 behavior bounds, 2 generic bounds, 4 test uses
git -C "$E" grep -n 'IRequestHandler<' -- '*.cs' | wc -l                  # 9
git -C "$E" grep -n 'INotification' -- '*.cs' | wc -l                     # 19 lines: 7 declarations, 7 handlers, 5 Entity.cs uses
git -C "$E" grep -n 'INotificationHandler<' -- '*.cs' | wc -l             # 7
git -C "$E" grep -n 'IPipelineBehavior<' -- '*.cs' | wc -l                # 3
git -C "$E" grep -n 'IMediator' -- '*.cs' | wc -l                         # 27
git -C "$E" grep -nE '(_mediator|mediator|Mediator)\.Send\(' -- src | wc -l  # 10
git -C "$E" grep -nE '(_mediator|mediator|Mediator)\.Publish\(' -- src | wc -l # 1
git -C "$E" grep -n '\.Send(' -- tests | wc -l                            # 10
git -C "$E" grep -n 'Wolverine' -- '*.cs' '*.csproj' | wc -l              # 0
git -C "$E" grep -n 'MassTransit' -- '*.cs' '*.csproj' | wc -l            # 0

# ASP.NET Identity
git -C "$E" grep -n 'IdentityDbContext' -- '*.cs' | wc -l                 # 1
git -C "$E" grep -nE 'class .*: IdentityUser' -- '*.cs' | wc -l           # 1
git -C "$E" grep -n 'UserManager<' -- '*.cs' | wc -l                      # 9 lines, 5 files
git -C "$E" grep -l 'UserManager<' -- '*.cs' | wc -l                      # 5
git -C "$E" grep -n 'SignInManager<' -- '*.cs' | wc -l                    # 6 lines, 3 files
git -C "$E" grep -l 'SignInManager<' -- '*.cs' | wc -l                    # 3
git -C "$E" grep -nE '(userManager|_userManager|signInManager|_signInManager|roleManager|_roleManager)\.' -- '*.cs' | wc -l  # 22
git -C "$E" grep -lE '(userManager|_userManager|signInManager|_signInManager|roleManager|_roleManager)\.' -- '*.cs' | wc -l  # 5
git -C "$E" grep -nE 'AddIdentity<[^>]+>|AddAspNetIdentity|AddEntityFrameworkStores<ApplicationDbContext>|AddDefaultTokenProviders|AddIdentityServer' -- '*.cs' | wc -l  # 5

# System.Text.Json
git -C "$E" grep -nF 'JsonSerializer.Serialize(' -- '*.cs' | wc -l        # 13
git -C "$E" grep -n 'JsonSerializer.Deserialize' -- '*.cs' | wc -l        # 24: 19 generic Deserialize, 4 non-generic, 1 DeserializeAsync
git -C "$E" grep -nF 'JsonSerializer.SerializeToUtf8Bytes(' -- '*.cs' | wc -l  # 2
git -C "$E" grep -nF 'JsonSerializer.DeserializeAsync(' -- '*.cs' | wc -l # 1
git -C "$E" grep -nE 'class .*: JsonSerializerContext' -- '*.cs' | wc -l  # 5
for p in '[JsonSerializable' '[JsonSourceGenerationOptions' '[JsonPropertyName' '[JsonIgnore' '[JsonInclude' '[JsonConverter' 'JsonSerializerOptions' 'JsonStringEnumConverter' 'JsonNamingPolicy' 'JsonSerializerDefaults'; do
  printf '%-32s ' "$p"; git -C "$E" grep -nF "$p" -- '*.cs' | wc -l
done
# 18, 3, 34, 1, 2, 1, 10, 1, 1, 1

# xUnit / NUnit / MSTest
git -C "$E" grep -n 'xunit.v3.mtp-v2' -- '*.csproj' | wc -l              # 4
for p in '[Fact' '[Theory' '[InlineData' 'IAsyncLifetime' 'IClassFixture' 'WebApplicationFactory'; do
  printf '%-24s ' "$p"
  git -C "$E" grep -nF "$p" -- tests/Basket.FunctionalTests tests/Catalog.FunctionalTests tests/Ordering.FunctionalTests tests/Webhooks.FunctionalTests | wc -l
done
# 14, 19, 38, 4, 4, 5
git -C "$E" grep -nE 'Assert\.' -- tests/Basket.FunctionalTests tests/Catalog.FunctionalTests tests/Ordering.FunctionalTests tests/Webhooks.FunctionalTests | wc -l  # 81
git -C "$E" grep -n 'NUnit' -- '*.cs' '*.csproj' | wc -l                  # 0
git -C "$E" grep -n 'MSTest.Sdk' -- '*.csproj' | wc -l                    # 5
git -C "$E" grep -nE '\[TestMethod|\[DataRow|\[TestClass' -- '*.cs' | wc -l # 125 (89 + 13 + 23)
git -C "$E" grep -nE '(Assert|CollectionAssert)\.' -- tests/Application.UnitTests tests/Basket.UnitTests tests/ClientApp.UnitTests tests/Ordering.UnitTests tests/eShop.AppHost.UnitTests | wc -l  # 143

# SDKs actually used
for p in 'Include="Microsoft.Extensions' 'Include="OpenTelemetry' 'Include="Grpc' 'Include="Google.Protobuf' 'Include="Aspire' 'Include="Azure' 'Include="Amazon' 'Include="AWSSDK'; do
  printf '%-32s ' "$p"; git -C "$E" grep -n "$p" -- '*.csproj' | wc -l
done
# 8, 6, 5, 2, 27, 0, 0, 0
git -C "$E" grep -nE 'AddSingleton|AddScoped|AddTransient' -- '*.cs' | wc -l # 67
git -C "$E" grep -n 'GetRequiredService' -- '*.cs' | wc -l                 # 17
git -C "$E" grep -n 'GetService' -- '*.cs' | grep -v 'GetRequiredService' | wc -l # 2
git -C "$E" grep -n 'ILogger<' -- '*.cs' | wc -l                           # 76
git -C "$E" grep -n 'IOptions<' -- '*.cs' | wc -l                          # 8
git -C "$E" grep -n 'IConfiguration' -- '*.cs' | wc -l                     # 7
git -C "$E" grep -nE 'GetFromJsonAsync|PostAsJsonAsync|PutAsJsonAsync|ReadFromJsonAsync' -- '*.cs' | wc -l # 32
git -C "$E" grep -nE 'ChatClient|OllamaApiClient' -- '*.cs' | wc -l        # 8
git -C "$E" grep -n 'AddOpenTelemetry' -- '*.cs' | wc -l                   # 6
git -C "$E" grep -n 'StartActivity' -- '*.cs' | wc -l                      # 4
git -C "$E" grep -n 'DistributedApplication.CreateBuilder' -- '*.cs' | wc -l # 6
git -C "$E" grep -nE '\.(GetBasketAsync|UpdateBasketAsync|DeleteBasketAsync)\(' -- src/ClientApp/Services/Basket/BasketService.cs src/WebApp/Services/BasketService.cs | wc -l  # 6

# Graph coverage
sqlite3 "$T/eshop/graph.db" "select count(*) from node where kind=8;" # 13 integration-event topics; 0 from MediatR
sqlite3 "$T/eshop/graph.db" "select count(*) from link l join node d on d.id=l.dst where d.kind=9 and d.name like 'AspNet%' and l.kind=9;" # 8 identity MAPS_TO
sqlite3 "$T/eshop/graph.db" "select count(*) from link l join node d on d.id=l.dst where d.kind=9 and d.name like 'AspNet%';" # 8
sqlite3 "$T/eshop/graph.db" "select o.name,count(*) from link l join outside o on o.id=-l.dst where o.name like 'ext:System.Text.Json.JsonSerializer.%' group by o.name;"
# Deserialize 21, DeserializeAsync 1, Serialize 13, SerializeToUtf8Bytes 2
sqlite3 "$T/eshop/graph.db" "select count(*) from link l join outside o on o.id=-l.dst where o.name like 'ext:Xunit.Assert.%';" # 53
sqlite3 "$T/eshop/graph.db" "select count(*) from link l join outside o on o.id=-l.dst where o.name like 'ext:Assert.%' or o.name like 'ext:CollectionAssert.%';" # 116
sqlite3 "$T/eshop/graph.db" "select o.name,count(*) from link l join outside o on o.id=-l.dst where o.name in ('ext:IdentityDbContext','ext:IdentityUser','ext:JsonSerializerContext','ext:IRequest','ext:IRequestHandler','ext:INotification','ext:INotificationHandler','ext:MediatR') group by o.name;"
# IdentityDbContext 1, IdentityUser 1, JsonSerializerContext 5, IRequest 9, IRequestHandler 9, INotification 7, INotificationHandler 7, MediatR 4
```

Counted by reading, without a command: MediatR has 9 request declarations (8 concrete plus generic `IdentifiedCommand<T,R>`), 7 notification declarations (domain events), 16 handlers (9 request plus 7 notification), 3 pipeline behaviors, and 10 test Send lines; ASP.NET Identity has 7 standard `AspNet*` tables and 8 identity mappings; System.Text.Json has 5 source-generated context classes; xUnit's 81 assertion lines use 9 methods (`Equal` 59, `NotNull` 11, `NotEqual` 2, `True` 2, `Null` 2, `Contains` 2, `False` 1, `Empty` 1, `All` 1); the AI/Ollama packages (2 `Aspire.Azure.AI.Extensions.OpenAI`, 2 `CommunityToolkit.Aspire.OllamaSharp`), 1 gRPC channel factory, and the 13 integration-event topics with 13 `PUBLISHES_TO` and 10 `SUBSCRIBES_TO` links.

## Counts

### Wolverine / MediatR / MassTransit

| Form | Real count in eShop | Current coverage | Support folder |
|---|---:|---|---|
| MediatR package/import | 1 package ref; 5 `.cs` files import or configure it | `ext:MediatR` imports 4; `AddMediatR` outside call 1 | none (`support/csharp/messaging/mediatr/` absent) |
| MediatR request messages (`IRequest<T>`) | 9 declarations | 9 type links (`ext:IRequest`), 0 topics | none |
| MediatR notification messages (`INotification`) | 7 declarations | 7 type links (`ext:INotification`), 0 topics | none |
| MediatR handlers | 16 declarations (9 request + 7 notification) | 16 implementation links, 0 `SUBSCRIBES_TO` | none |
| MediatR pipeline behaviors | 3 classes | Classes exist; no behavior or order link | none |
| MediatR sends/publishes | 11 production calls (10 `Send`, 1 `Publish`) + 10 test `Send` lines | 0 mediator call links; only `AddMediatR` call | none |
| Wolverine | 0 package refs, imports or calls | Rules exist but not exercised here | `support/csharp/web/wolverine/` |
| MassTransit | 0 package refs, imports or calls | None | none (`support/csharp/messaging/masstransit/` absent) |

Wolverine's folder covers HTTP endpoint attributes, `IIntegrationEventHandler`, convention `*Handler`/`*Consumer` classes, `AddSubscription`, and `IMessageBus` `PublishAsync`/`SendAsync`/`InvokeAsync`. The 13 topics, 13 `PUBLISHES_TO` and 10 `SUBSCRIBES_TO` links in eShop are custom integration events, not MediatR. No Wolverine or MassTransit form is present to count.

### ASP.NET Identity

| Form | Real count in eShop | Current coverage | Support folder |
|---|---:|---|---|
| `IdentityDbContext<ApplicationUser>` | 1 context | 1 `EXTENDS`; 7 standard tables; 8 identity `MAPS_TO` links | `support/csharp/web/identity/` |
| Standard Identity tables | 7 (`AspNetUsers`, `AspNetRoles`, `AspNetUserClaims`, `AspNetUserLogins`, `AspNetUserRoles`, `AspNetUserTokens`, `AspNetRoleClaims`) | 7 table nodes and 8 mappings found | `support/csharp/web/identity/` |
| `ApplicationUser : IdentityUser` | 1 user type | 1 `EXTENDS` and `ApplicationUser -MAPS_TO-> AspNetUsers` | `support/csharp/web/identity/` |
| `UserManager<T>` / `SignInManager<T>` declarations | 9 `UserManager<` lines in 5 files; 6 `SignInManager<` lines in 3 files; 0 `RoleManager<` | Manager types not represented; no typed links | only table rules in `support/csharp/web/identity/` |
| Identity manager calls | 22 calls in 5 files | 4 unnamed outside links (`?SignInAsync` 2, `?FindByIdAsync` 2); 0 `READS`/`WRITES` to `AspNet*` | missing |
| Registration chain | 5 calls (`AddIdentity`, `AddEntityFrameworkStores`, `AddDefaultTokenProviders`, `AddIdentityServer`, `AddAspNetIdentity`) | 2 outside calls found (`builder.Services.AddIdentity`, `.AddIdentityServer`); 3 absent | missing |

The seven tables are covered by the existing rules; custom `ToTable` renames and non-generic contexts are in that folder's example. The 22 manager calls and registration chain are not covered.

### System.Text.Json

| Form | Real count in eShop | Current coverage | Support folder |
|---|---:|---|---|
| `JsonSerializer.Serialize` | 13 calls | 13 function-level `CALLS`; library knows `Serialize -> System.String` | `support/csharp/language/` (`library-text.yaml`) |
| `JsonSerializer.Deserialize` | 23 calls (19 generic, 4 non-generic) | 21 function-level `CALLS`; return type not in library | `support/csharp/language/` (partial) |
| `JsonSerializer.SerializeToUtf8Bytes` / `DeserializeAsync` | 2 / 1 calls | 2 / 1 function-level `CALLS` | `support/csharp/language/` (partial) |
| `: JsonSerializerContext` source-generated contexts | 5 classes | 5 `EXTENDS` links; serialized types not recorded | `support/csharp/language/` (context inheritance only) |
| `[JsonSerializable]` / `[JsonSourceGenerationOptions]` | 18 / 3 lines | 0 facts or links | missing |
| Contract attributes | `[JsonPropertyName]` 34, `[JsonIgnore]` 1, `[JsonInclude]` 2, `[JsonConverter]` 1 | 0 facts or links | missing |
| Serializer options | `JsonSerializerOptions` 10 lines; `JsonStringEnumConverter` 1; `JsonNamingPolicy` 1; `JsonSerializerDefaults.Web` 1 | No JSON option facts or links | missing |

Serializer calls are recorded by the generic C# extractor, but the support folder has only one method entry and no JSON rules or example. Attributes, source-generated type lists and option configuration are not represented.

### xUnit / NUnit

| Form | Real count in eShop | Current coverage | Support folder |
|---|---:|---|---|
| xUnit projects | 4 (`xunit.v3.mtp-v2`); 4 global `using Xunit` | Folder exists; package name `Xunit` vs `xunit.v3.mtp-v2`; no rules or example | `support/csharp/test/xunit/` |
| xUnit test declarations | `[Fact]` 14, `[Theory]` 19, `[InlineData]` 38, `IAsyncLifetime` 4, `IClassFixture` 4, `WebApplicationFactory` 5 | 0 test facts or links; methods are ordinary functions | missing |
| xUnit assertions | 81 calls in 9 methods | 53 function-level outside `CALLS` across all 9 methods; 4 `ext:Xunit` imports; library lists 15 old method names and omits `All` | `support/csharp/test/xunit/` (partial) |
| NUnit | 0 package refs, usings, attributes or calls | No folder | none |
| MSTest (actual eShop unit-test framework; NUnit is absent) | 5 projects; `[TestMethod]` 89, `[DataRow]` 13, `[TestClass]` 23; 143 assertion calls | 116 function-level outside `CALLS` under `ext:Assert.*`/`ext:CollectionAssert.*`; 0 test facts; names are unqualified | none (`support/csharp/test/mstest/` absent) |

The xUnit assertions found in the graph are generic outside call records; the library's methods are used for typing only. Test attributes and case data have no representation. NUnit has zero real forms in this repository; MSTest is the real unit-test framework and is counted separately.

### SDKs actually used

| Form | Real count in eShop | Current coverage | Support folder |
|---|---:|---|---|
| SDK package references | `Microsoft.Extensions.*` 8; `OpenTelemetry.*` 6; `Grpc.*`/`Google.Protobuf` 7; `Aspire.*` 27; direct `Azure.*` 0; direct `Amazon.*`/`AWSSDK` 0 | Generic C# extraction only; no SDK-specific folder or rule | none specific (`support/csharp/language/` only) |
| Microsoft.Extensions DI | 67 registrations (`AddSingleton` 32, `AddScoped` 10, `AddTransient` 25); 17 `GetRequiredService`; 2 `GetService` | 23 outside registration `CALLS`, 5 `GetRequiredService`; 0 `GetService`; many calls left out | none specific |
| Logging / options / configuration | `ILogger<` 76; `IOptions<` 8; `IConfiguration` 7 | 14 logging imports, 7 options imports; no typed member-service links; most calls unresolved | none specific |
| HTTP JSON extensions | 32 calls (`GetFromJsonAsync` 16, `PostAsJsonAsync` 6, `PutAsJsonAsync` 4, `ReadFromJsonAsync` 6) | 24 function-level `CALLS` (16/5/2/1) | none specific |
| Microsoft.Extensions.AI / Ollama | 8 lines (`ChatClient` 6, `OllamaApiClient` 2); packages `Aspire.Azure.AI.Extensions.OpenAI` 2, `CommunityToolkit.Aspire.OllamaSharp` 2 | 3 `ext:Microsoft.Extensions.AI` imports; 3 `?AddOllama` unknown calls; 0 typed `ChatClient`/`OllamaApiClient` links | none specific |
| gRPC generated clients | 6 handwritten calls in ClientApp and WebApp (3 + 3); 1 channel factory | 6 outside `CALLS` (both generated namespaces), 1 channel call, 2 registration calls; no proto endpoints | none specific |
| OpenTelemetry / Aspire | `AddOpenTelemetry` 6; `StartActivity` 4 calls; `DistributedApplication.CreateBuilder` 6 | 4 `AddOpenTelemetry` `CALLS` (2 helper calls unresolved), 2 function-level `StartActivity` links, 6 Aspire builder links | none specific |

Direct Azure and AWS SDKs are absent from this repository; the cloud-adjacent packages are Aspire and Microsoft.Extensions.AI wrappers. SDK forms are mostly visible as generic outside `CALLS`; only the unresolved subset has missing forms.

## Ranked gaps

1. **MediatR message topics, handlers and sends (Wolverine/MediatR/MassTransit).** Missing: 9 request topics, 7 notification topics, 16 handler `SUBSCRIBES_TO` links, and 11 production sender links (plus 10 test send lookalikes); current support has no MediatR folder. Bounded task: add `support/csharp/messaging/mediatr/` (`about.yaml`, `rules.yaml`, `example/`) mapping `IRequest`/`INotification` implementations to shared message topics, `IRequestHandler<TRequest,TResponse>`/`INotificationHandler<T>` methods to `SUBSCRIBES_TO`, and `IMediator.Send`/`Publish` arguments through typed locals to `PUBLISHES_TO`. Proof sketch: input `class CancelOrderCommand : IRequest<bool>;`, `class CancelOrderCommandHandler : IRequestHandler<CancelOrderCommand,bool> { Handle(...) }`, `class OrderCancelledDomainEvent : INotification;`, `await mediator.Send(command);`, `await mediator.Publish(domainEvent);`; output topics `CancelOrderCommand` and `OrderCancelledDomainEvent`, handler `SUBSCRIBES_TO` links, sender `PUBLISHES_TO` to the concrete command/event; edge cases: `IRequestManager`, `IRequest<bool>` inside `Arg.Any` tests, `Received().Send`, generic `IdentifiedCommand<T,R>`, and pipeline behavior classes must not make topics or sender links; unknown mediator receiver gives nothing. Keep `support/csharp/messaging/integration-events/` separate.

2. **System.Text.Json contracts and source-generated contexts.** Missing: 18 `[JsonSerializable]` and 3 source-generation options lines, 5 context type lists, 34 `[JsonPropertyName]` and 4 other contract attribute lines, plus 13 serializer-options lines; support only types `JsonSerializer.Serialize`. Bounded task: add `support/csharp/language/rules.yaml` and an example (the folder currently has no example/rules) emitting facts beside class/field nodes for `JsonSerializerContext` type lists, JSON names, ignored/included members and converter attributes. Proof sketch: input `[JsonSerializable(typeof(Order))] partial class OrdersContext : JsonSerializerContext {}` and `class Order { [JsonPropertyName("order_id")] public int Id; [JsonIgnore] public string Secret; }`; output `OrdersContext` has `json-types = Order`, `Order.Id` has `json-name = order_id`, `Order.Secret` has `json-ignore`; existing `EXTENDS` link remains; edge cases: `[Serializable]`, a custom `JsonName` attribute, a non-JSON `SerializerContext` base and `[JsonPropertyName]` outside a member emit no JSON facts; multiple `[JsonSerializable]` entries are sorted and deduplicated; no new framework name in shared code.

3. **ASP.NET Identity manager operations.** Missing: 22 `UserManager`/`SignInManager` calls in 5 files have only 4 unnamed outside links and no reads/writes to Identity tables; 5 registration calls have only 2 outside links; the 7 tables are already covered. Bounded task: extend `support/csharp/web/identity/rules.yaml` and its example so typed `UserManager<T>` find/check methods and `SignInManager<T>` sign-in checks emit `READS AspNetUsers`, and user creation/claim/login-adding methods emit `WRITES AspNetUsers` for the shared table; keep role-specific and child-table refinement out of this first task. Proof sketch: input `UserManager<ApplicationUser> _users; await _users.FindByNameAsync("alice"); await _users.CreateAsync(alice, "pw"); await _signInManager.PasswordSignInAsync(...);`; output `READS AspNetUsers` and `WRITES AspNetUsers` from those functions; edge cases: `IRequestManager.FindByNameAsync`, `RoleManager<T>`, `AddIdentity`/`AddAspNetIdentity` registration calls, unknown manager receiver and untyped arguments make no table links; `AddClaimsAsync`/`AddLoginAsync` must not be guessed as `AspNetUsers` writes beyond the bounded rule, or must be listed as a follow-up.

4. **Microsoft.Extensions DI, logging and options calls (SDKs).** Missing: 67 registration calls have 23 outside links, 17 `GetRequiredService` have 5, 2 `GetService` have 0, and 76 `ILogger<T>`/8 `IOptions<T>`/7 `IConfiguration` declarations have only imports or unresolved calls. Bounded task: add `support/csharp/extensions/microsoft-extensions/` (`about.yaml`, `library.yaml`, `rules.yaml`, `example/`) for the three extension families actually used: `IServiceCollection.AddSingleton/AddScoped/AddTransient`, `IServiceProvider.GetRequiredService/GetService`, and `ILogger<T>.LogInformation`/`LogDebug`; type the receiver through `builder.Services`/`app.Services`. Proof sketch: input `builder.Services.AddSingleton<IOrderStore, OrderStore>(); var store = app.Services.GetRequiredService<IOrderStore>(); logger.LogInformation("ready");`; output typed outside `CALLS` under `ext:Microsoft.Extensions.DependencyInjection...` and `ext:Microsoft.Extensions.Logging...` instead of `?` calls; edge cases: a custom class with its own `AddSingleton` or `LogInformation` must stay an unknown/non-Microsoft call, an untyped `IServiceProvider` variable gives only the unknown call, and no framework name enters shared `src/`. `IOptions<T>` configuration is counted here but may be a follow-up if the example cannot cover it in the same 20 minutes.

5. **Microsoft.Extensions.AI / Ollama calls (SDKs).** Missing: 8 `ChatClient`/`OllamaApiClient` lines have 3 imports and 3 `?AddOllama` calls, with no typed client call links. Bounded task: add `support/csharp/ai/microsoft-extensions-ai/` with library types for `ChatClientBuilder`, `IChatClient` and the Ollama registration extension used by `AddOllamaApiClient("chat").AddChatClient()`; emit typed outside `CALLS` for the registration chain and `GetResponseAsync`. Proof sketch: input `var chat = builder.AddOllamaApiClient("chat").AddChatClient(); await chat.GetResponseAsync("hello");`; output `CALLS outside ext:...AddOllamaApiClient`, `...AddChatClient`, `...IChatClient.GetResponseAsync`; edge cases: `AddOllamaApiClient` on an unrelated builder or local method stays `?AddOllama`, an untyped `chat` receiver gives nothing, and no network/package behavior is claimed.

6. **xUnit v3 test declarations and assertion library.** Missing: 14 `[Fact]`, 19 `[Theory]`, 38 `[InlineData]`, 4 `IAsyncLifetime`, 4 `IClassFixture` and 5 `WebApplicationFactory` forms have no facts/links; the library omits `Assert.All` (1 real call) and uses old method names; no example or rules exist. Bounded task: extend `support/csharp/test/xunit/library.yaml`, add `rules.yaml` and `example/` for `[Fact]`/`[Theory]` method facts and sorted `[InlineData]` data facts, and add `All` to the assertion library. Proof sketch: input `[Fact] public void A() {}` and `[Theory] [InlineData(1)] [InlineData(2)] public void B(int x) { Assert.All(items, x => Assert.NotNull(x)); }`; output method facts `xunit-kind = Fact`/`Theory`, `xunit-data = 1;2`, and `CALLS outside ext:Xunit.Assert.All`/`NotNull`; edge cases: `[Obsolete]`, a non-xUnit `FactAttribute` and `[InlineData]` without `[Theory]` emit no xUnit fact; no test of attribute wording or comments; package aliases `Xunit` and `xunit.v3.mtp-v2` are both accepted.

7. **MSTest support for the actual unit tests (not NUnit).** Missing: 5 projects use `MSTest.Sdk`; 89 `[TestMethod]`, 13 `[DataRow]` and 23 `[TestClass]` lines, plus 143 assertion calls, have no MSTest folder and assertions are named only `ext:Assert.*`/`ext:CollectionAssert.*`. NUnit has 0 real forms and needs no task. Bounded task: add `support/csharp/test/mstest/` (`about.yaml`, `library.yaml`, `rules.yaml`, `example/`) for `Microsoft.VisualStudio.TestTools.UnitTesting.Assert` methods used in eShop and `[TestClass]`/`[TestMethod]`/`[DataRow]` facts. Proof sketch: input `using Microsoft.VisualStudio.TestTools.UnitTesting; [TestClass] class T { [TestMethod] [DataRow(1)] public void M(int x) { Assert.AreEqual(1, x); } }`; output qualified `CALLS outside ext:Microsoft.VisualStudio.TestTools.UnitTesting.Assert.AreEqual`, method facts `mstest-kind = TestMethod`, `mstest-data = 1`; edge cases: `NUnit.Framework.Assert.AreEqual` and an unqualified custom `Assert` make no MSTest link; `Assert.AreSame`, `CollectionAssert.IsSubsetOf` and `ThrowsExactly` are included only where the example covers them; no NUnit folder is created without real NUnit forms.

## Open

- Only one C# repository is present in the local corpus. Wolverine, MassTransit and NUnit have zero real forms here; no second repository was available to count them, and no private repository was read or named. The existing Wolverine support folder is therefore unexercised by this check.
- eShop's unit tests use MSTest (`MSTest.Sdk`), not NUnit; NUnit is reported as 0 and MSTest is counted as the actual test framework. The xUnit projects use `xunit.v3.mtp-v2`, not the old `Xunit` package name in `about.yaml`.
- Direct Azure and AWS SDK packages/calls are absent (0); the counted SDK forms are Microsoft.Extensions, OpenTelemetry, gRPC, Aspire and Microsoft.Extensions.AI wrappers.
- Graph `CALLS` counts are function-level, not source-line counts; repeated calls in one function collapse. Source frequency remains the line counts in the Commands section. The graph records outside calls, not JSON contracts, test attributes or Identity manager operations, which is why those gaps are stated as missing forms.
