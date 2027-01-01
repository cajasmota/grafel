# C# gRPC, GraphQL/HotChocolate and SignalR depth check

Checked 2026-12-31 against one public C# sample, `dotnet/eShop` at `f75cb1d`
(547 `.cs` files, 557 indexed files). No private repository name or path is
used. This is one bounded sample, not a survey of all C# code; frequencies are
source sites unless marked as graph output. The sample has real gRPC forms and
zero GraphQL/HotChocolate or SignalR forms.

**Evidence limit.** Only one public C# repository was available. GraphQL,
HotChocolate and SignalR are absent here, so their real-project frequency is
not known. The gRPC counts below cover one server and two client consumers and
must not be read as a population estimate. No network access was used.

## Commands (every number)

```sh
. tools/env.sh
E=<public dotnet/eShop checkout at f75cb1d>        # 547 .cs files, 557 indexed files
T=$(mktemp -d)
GRAFEL_METRICS=0 ./grafel index "$E" "$T/eshop"    # 557 files, 2074 functions, 2417 calls

# Scope
git -C "$E" rev-parse --short HEAD                 # f75cb1d
git -C "$E" ls-files '*.cs' | wc -l                # 547
git -C "$E" ls-files '*.proto' | wc -l             # 2 (one server copy, one client copy)
git -C "$E" ls-files '*.proto'                     # src/Basket.API/Proto/basket.proto
                                                   # src/ClientApp/Services/Basket/Protos/basket.proto

# Proto declarations: service 2, rpc 6, message 12, stream 0
git -C "$E" grep -nE '^[[:space:]]*service[[:space:]]' -- '*.proto' | wc -l   # 2
git -C "$E" grep -nE '^[[:space:]]*rpc[[:space:]]' -- '*.proto' | wc -l       # 6 (3 per copy)
git -C "$E" grep -nE '^[[:space:]]*message[[:space:]]' -- '*.proto' | wc -l   # 12 (6 per copy)
git -C "$E" grep -nE '[[:space:]]stream[[:space:]]' -- '*.proto' | wc -l      # 0

# Build and generated forms
git -C "$E" grep -nE '<PackageReference Include="(Grpc|Google.Protobuf)' -- '*.csproj' | wc -l  # 7 in 3 projects
git -C "$E" grep -nE '<Protobuf ' -- '*.csproj' | wc -l                       # 3 (1 server, 2 client)
git -C "$E" grep -nE 'PackageVersion Include="(Grpc|Google.Protobuf)' -- 'Directory.Packages.props' | wc -l  # 4
git -C "$E" ls-files 'src/ClientApp/Services/Basket/Protos/*.cs' | wc -l      # 2 generated .cs files

# Server registration and implementation
git -C "$E" grep -nF 'builder.Services.AddGrpc();' -- '*.cs' | wc -l          # 1
git -C "$E" grep -nF 'MapGrpcService<BasketService>' -- '*.cs' | wc -l        # 1
git -C "$E" grep -nF 'AddGrpcClient<Basket.BasketClient>' -- '*.cs' | wc -l   # 1
git -C "$E" grep -nF 'AddGrpcClientInstrumentation' -- '*.cs' | wc -l         # 1
git -C "$E" grep -nF ': Basket.BasketBase' -- '*.cs' | wc -l                  # 1
git -C "$E" grep -nE 'public override async Task<' -- 'src/Basket.API/Grpc/BasketService.cs' | wc -l  # 3
git -C "$E" grep -nF 'new RpcException' -- '*.cs' | wc -l                     # 2
git -C "$E" grep -nF 'ServerCallContext context' -- 'src/Basket.API' | wc -l  # 5 (3 handlers + 2 helpers)

# Client forms
git -C "$E" grep -nF 'GrpcChannel.ForAddress' -- '*.cs' | wc -l              # 1
git -C "$E" grep -nF 'new BasketGrpcClient.Basket.BasketClient' -- '*.cs' | wc -l  # 1
git -C "$E" grep -nE '\.(GetBasketAsync|UpdateBasketAsync|DeleteBasketAsync)\(' \
  -- src/ClientApp/Services/Basket/BasketService.cs src/WebApp/Services/BasketService.cs | wc -l  # 6 (3 + 3)
git -C "$E" grep -nE 'new Metadata\(\)|headers\.Add' -- 'src/ClientApp/Services/Basket/BasketService.cs' | wc -l  # 2 lines

# GraphQL / HotChocolate and SignalR: 0 package refs, source hits or documents
git -C "$E" grep -niE 'graphql|hotchocolate' -- '*.cs' '*.csproj' '*.props' '*.json' | wc -l  # 0
git -C "$E" ls-files '*.graphql' '*.gql' | wc -l                              # 0
git -C "$E" grep -niE 'signalr|HubConnectionBuilder|MapHub|AddSignalR|IHubContext' \
  -- '*.cs' '*.csproj' '*.props' '*.json' | wc -l                             # 0

# Graph output
sqlite3 "$T/eshop/graph.db" "select count(*) from file where path like '%.proto';"  # 0
sqlite3 "$T/eshop/graph.db" \
  "select count(*) from link l join outside o on o.id=-l.dst
   where o.name like '%Grpc%' or o.name like '%grpc%' or o.name like '%BasketClient%'
      or o.name like '%ServerCallContext%' or o.name like '%RpcException%';"  # 19
# 19 = 9 CALLS + 8 imports + 2 EXTENDS (BasketClient -> grpc::ClientBase,
# TestServerCallContext -> ServerCallContext). The 9 CALLS are the 3 ClientApp
# RPC calls, 1 channel, 3 WebApp RPC calls, 1 AddGrpcClient and 1 AddGrpc;
# AddGrpcClientInstrumentation has no outside call link.
sqlite3 "$T/eshop/graph.db" "select count(*) from node where name like 'grpc:%';"  # 0
sqlite3 "$T/eshop/graph.db" "select count(*) from node where kind=7 and name like '%grpc%';"  # 0
```

## Counts

### gRPC/protobuf

| Form | Frequency in sample | Current support folder | Current coverage |
|---|---:|---|---|
| `.proto` `service`/`rpc` declarations | 2 files, 2 `service`, 6 `rpc` lines = 3 unique RPCs (`GetBasket`, `UpdateBasket`, `DeleteBasket`), 12 `message`, 0 streaming | none | Not read: `.proto` is not indexed and no service or RPC node exists. The two copies declare the same `BasketApi.Basket` service. |
| MSBuild package and protobuf items | 7 `PackageReference` lines in 3 projects; 4 central package versions; 3 `<Protobuf>` items (1 server, 2 client); 1 OpenTelemetry gRPC instrumentation package | none | Generic project extraction only; no gRPC package gate or code-generation rule. |
| Generated gRPC client files | 2 tracked generated `.cs` files (`Basket.cs`, `BasketGrpc.cs`) with 1 `BasketClient`; 0 server-generated files tracked | none | Generic class/import facts only; `BasketClient -EXTENDS-> ext:grpc::ClientBase` is recorded, but generated RPC methods have no RPC link. |
| Server implementation | 1 `BasketService : Basket.BasketBase`; 3 `override` unary handlers; 3 `ServerCallContext` handler parameters; 2 `RpcException` throws (`Unauthenticated`, `NotFound`); 1 `ServerCallContext` helper class with 2 extension methods | none | Generic extraction records the base-type `EXTENDS` link and imports; handlers are ordinary methods with 0 `IMPLEMENTS` or RPC links. |
| Server registration | 1 `builder.Services.AddGrpc()`; 1 `app.MapGrpcService<BasketService>()`; 1 `AddGrpcClientInstrumentation()` | none | `AddGrpc` is an ordinary outside call; `AddGrpcClientInstrumentation` has no outside call link; `MapGrpcService` has no graph call or endpoint node and no handler link. |
| Direct client channel and calls (ClientApp) | 1 `GrpcChannel.ForAddress`; 1 `new ...BasketClient`; 3 RPC call sites (`GetBasketAsync`, `UpdateBasketAsync`, `DeleteBasketAsync`); 1 `Metadata` authorization header creation | none | 3 generic outside `CALLS` to `ext:BasketGrpcClient.Basket.BasketClient.*` and 1 channel call; no RPC node or client-to-RPC link. |
| DI client registration and calls (WebApp) | 1 `AddGrpcClient<Basket.BasketClient>`; 1 injected client constructor; 3 RPC call sites; 1 `RpcException` catch with `Unauthenticated` | none | 3 generic outside `CALLS` to `ext:eShop.Basket.API.Grpc.Basket.BasketClient.*` and 1 registration call; no RPC node or client-to-RPC link. |
| gRPC server handler tests | 7 direct handler invocations in `Basket.UnitTests`; 1 `TestServerCallContext` deriving `ServerCallContext` | none | Generic extraction only; tests do not add RPC coverage. |

Current index totals for gRPC: 19 outside links (9 `CALLS`, 8 imports, 2
`EXTENDS`), 0 RPC nodes, 0 gRPC endpoint nodes, 0 server `IMPLEMENTS` links and
0 client-to-RPC links. The 9 `CALLS` exclude `AddGrpcClientInstrumentation`,
which has no outside call link in this graph. The 2 `.proto` files are absent from the indexed files.

### GraphQL / HotChocolate

| Form | Frequency in sample | Current support folder | Current coverage |
|---|---:|---|---|
| HotChocolate/GraphQL packages and imports (`HotChocolate.*`, `GraphQL.*`) | 0 | none | Not observed; no support folder or rule exists. |
| Server setup (`AddGraphQLServer()`, `AddQueryType<T>`, `AddMutationType<T>`, `AddSubscriptionType<T>`, `AddTypes`, `MapGraphQL`) | 0 | none | Not observed; no GraphQL endpoint, schema or operation node. |
| Resolver declarations and annotations (`[QueryType]`, `[ExtendObjectType]`, `[Query]`, `[Mutation]`, `[Subscription]`, `[GraphQLName]`) | 0 | none | Not observed; generic attributes are not attached to GraphQL operations. |
| GraphQL schema documents (`.graphql`/`.gql`) | 0 | none | No `.graphql`/`.gql` ending or document reader. |
| GraphQL client operations and HTTP calls (client package, `query`/`mutation`/`subscription` documents) | 0 | none | Not observed; no GraphQL operation fact or link. |

### SignalR

| Form | Frequency in sample | Current support folder | Current coverage |
|---|---:|---|---|
| SignalR packages and imports (`Microsoft.AspNetCore.SignalR`, `.Client`, protocols) | 0 | none | Not observed; no support folder or rule exists. |
| Server setup (`AddSignalR()`, `MapHub<THub>("/path")`) | 0 | none | Not observed; no SignalR endpoint or hub node. |
| Hub classes and handlers (`Hub`, `Hub<T>`, `IHubContext<T>`, `[HubMethodName]`) | 0 | none | Not observed; no hub or handler fact. |
| Server sends and groups (`Clients.All.SendAsync`, `Clients.Group(...)`, `Groups.AddToGroupAsync`, `Clients.Client(...)`) | 0 | none | Not observed; no client-group or message fact. |
| Client connections and calls (`HubConnectionBuilder`, `WithUrl`, `Build`, `StartAsync`, `On`, `InvokeAsync`, `SendAsync`, `StopAsync`) | 0 | none | Not observed; no connection request, handler link or message fact. |

### Covered forms, no dedicated gap

| Area | Covered forms | Frequency in sample | Support folder |
|---|---|---:|---|
| gRPC baseline only | General C# imports, class inheritance and ordinary outside calls; no RPC, endpoint or handler semantics | 19 outside links (9 `CALLS`, 8 imports, 2 `EXTENDS`) | `support/csharp/language/` (generic C# types); `support/csharp/web/minimal-api/` has a `MapGrpcService<Greeting>()` lookalike in its example, but its route engine emits no endpoint for it |
| GraphQL/HotChocolate | None | 0 | none |
| SignalR | None | 0 | none |

There is no dedicated support folder for gRPC, GraphQL/HotChocolate or SignalR.

## Ranked gaps

Active gaps are ranked by observed frequency first, then by the breadth of
missing graph forms. GraphQL/HotChocolate and SignalR have zero observed forms,
so their candidates are bounded but must be checked against a real repository
before implementation. All proof sketches keep dynamic or lookalike names out
of the graph and compare a fresh index with an edited index where an edit is
claimed.

1. **`.proto` service and RPC reader (gRPC; highest observed frequency: 2
   files, 2 services, 6 rpc lines = 3 unique RPCs, 12 messages, 0 streaming).**
   Current support: none; `.proto` is not indexed. First bounded task: add a
   minimal `.proto` reader (candidate `src/documents/proto/`, added to the
   documents candidate in `src/systems/documents/unit.blood`) and a
   `support/csharp/rpc/grpc/` example for the C# naming
   used by generated code. Read only `package`, `service` and `rpc`
   declarations, including a streaming marker, and emit one canonical RPC node
   `grpc:/<package>.<Service>/<Method>` per declaration; ignore message fields,
   options, services without RPCs and comments. Proof sketch: the sample's
   `package BasketApi; service Basket { rpc GetBasket(...) returns (...); }`
   produces `grpc:/BasketApi.Basket/GetBasket`, `.../UpdateBasket` and
   `.../DeleteBasket`; the duplicate server/client copies produce the same three
   nodes, not six; a comment containing `rpc`, a message field, an empty service
   and a malformed file produce nothing; `stream` marks the node without
   inventing an HTTP endpoint. Check the sample's two `.proto` files and an
   edit test that adds/removes one `rpc`.

2. **gRPC server registration and handler links (frequency: 1 service class,
   3 override handlers, 1 `AddGrpc`, 1 `MapGrpcService<BasketService>`, 3
   `ServerCallContext` handler parameters).** Current support: none; handlers
   are ordinary methods and `MapGrpcService` is absent from the graph. First
   bounded task: in `support/csharp/rpc/grpc/` plus the C# linker, recognize
   `AddGrpc()`/`MapGrpcService<T>()` under the gRPC package gate and link
   override methods on a class deriving `<Service>.<Service>Base` to the
   matching RPC node from gap 1. Proof sketch: `class BasketService :
   Basket.BasketBase` with `GetBasket`, `UpdateBasket` and `DeleteBasket`
   produces three handler-to-RPC `IMPLEMENTS` links and records the
   registration; a same-named method on a class that does not derive the base,
   an `Unimplemented...Base` override, a helper method, an unknown service name
   and a project-local `MapGrpcService` lookalike produce no RPC link or
   endpoint. Re-run on the sample and inspect every new link.

3. **gRPC client calls and client construction (frequency: 6 handwritten RPC
   calls, 3 in ClientApp and 3 in WebApp; 1 `GrpcChannel.ForAddress`; 1
   `new ...BasketClient`; 1 `AddGrpcClient<Basket.BasketClient>`; 1 metadata
   authorization header).** Current support: none; all 6 calls are only
   generic outside `CALLS` to generated client names. First bounded task:
   extend `support/csharp/rpc/grpc/` with a small library/rule for generated
   `XClient` types and the two observed construction forms (direct channel and
   `AddGrpcClient<T>`) so each literal call links to the canonical RPC node from
   gap 1, keeping the ordinary C# call fact when the client is unresolved. Proof
   sketch: `_channel = GrpcChannel.ForAddress(url); _client = new
   Basket.BasketClient(_channel); await _client.GetBasketAsync(req);` and the
   injected `BasketClient` WebApp form produce client-to-RPC links to
   `grpc:/BasketApi.Basket/GetBasket`, `.../UpdateBasket` and `.../DeleteBasket`;
   a local class with the same method names, an untyped or dynamically typed
   client, a non-gRPC `AddGrpcClient<T>` lookalike and a dynamic method name
   produce no RPC link. Check the 6 sample call sites and the edit test.

4. **gRPC status, error and metadata facts (frequency: 2 `RpcException` throws
   with `Unauthenticated`/`NotFound`, 1 client `RpcException` catch, 1
   `Metadata` header creation with `authorization`).** Current support: none;
   these are only ordinary calls/new expressions. First bounded task after gaps
   1-3: in `support/csharp/rpc/grpc/`, record the literal `StatusCode` on a
   handler as a `grpc-status` fact and the literal metadata key on a client
   call as a header fact, without storing a guessed token value. Proof sketch:
   `throw new RpcException(new Status(StatusCode.Unauthenticated, "x"))` sets
   `grpc-status = Unauthenticated` on the enclosing handler;
   `var h = new Metadata(); h.Add("authorization", $"Bearer {token}");
   await client.GetBasketAsync(req, h);` records header `authorization` on that
   call; a local `Status`/`StatusCode` type, an `HttpStatusCode` lookalike, a
   dynamic header name and an unknown status produce no gRPC fact. Verify on
   the sample and with fresh-vs-edit comparison.

5. **HotChocolate server setup, schema and resolver links (GraphQL frequency:
   0 packages, 0 setup calls, 0 resolver annotations, 0 `.graphql` files in the
   sample; real frequency not known).** Current support: none. First bounded
   task after finding a public HotChocolate repository: add
   `support/csharp/web/hotchocolate/` (using shared `support/api/graphql/` for
   schema/document facts only if another language reads the same form) with
   rules for `AddGraphQLServer()`, `AddQueryType<T>()`, `AddMutationType<T>()`,
   `AddSubscriptionType<T>()`, `MapGraphQL("/graphql")` and `[QueryType]`/
   `[ExtendObjectType]` resolver methods, plus a `.graphql` document example.
   Proof sketch: a minimal server with `builder.Services.AddGraphQLServer()
   .AddQueryType<Query>(); app.MapGraphQL("/graphql");` and `[QueryType] class
   Query { public Book GetBook(int id) => ...; }` yields one GraphQL endpoint
   `/graphql`, schema operation `Query.getBook`, and a resolver link from
   `GetBook` to that operation (public/internal operation name remains a normal
   form); a local `AddGraphQLServer` method, `[QueryType]` from an unrelated
   namespace, a `[ExtendObjectType]` on a non-query type, a string/comment
   containing `type Query`, and a dynamic `MapGraphQL(path)` produce nothing.
   Confirm the exact frequency on that repository before ranking above the
   observed gRPC gaps.

6. **GraphQL client operations and HTTP documents (GraphQL frequency: 0
   client packages, 0 `query`/`mutation`/`subscription` documents, 0 `.graphql`
   operations in the sample; real frequency not known).** Current support:
   none. First bounded task after a real hit: add shared GraphQL operation facts
   under the GraphQL support folder and link a literal operation document to
   the GraphQL endpoint or client call. Proof sketch: a C# client with a literal
   `query GetBook($id: Int!) { book(id: $id) { title } }` and a literal
   `/graphql` request produces one operation node `GetBook` and one request link
   to `/graphql`; a `query` string in a comment, a dynamic concatenated document,
   a non-GraphQL POST and a project-local `GetBook` method produce no GraphQL
   operation or link. Check the real repository and an edit test before adding
   rules.

7. **SignalR server hubs and groups (SignalR frequency: 0 packages, 0
   `AddSignalR`, 0 `MapHub`, 0 `Hub`/`Hub<T>` classes, 0 sends/groups in the
   sample; real frequency not known).** Current support: none. First bounded
   task after finding a public SignalR repository: add
   `support/csharp/web/signalr/` for `AddSignalR()`, `MapHub<THub>("/path")`,
   hub classes deriving `Hub`/`Hub<T>`, `[HubMethodName]`, literal
   `Clients.*.SendAsync("method", ...)` and `Groups.AddToGroupAsync`. Proof
   sketch: `builder.Services.AddSignalR(); app.MapHub<ChatHub>("/chat");
   public class ChatHub : Hub { public Task Send(string m) =>
   Clients.All.SendAsync("ReceiveMessage", m); }` yields one hub endpoint
   `/chat`, one hub method `Send`, and one client-call fact to method
   `ReceiveMessage` with group `All`; a local `ChatHub` not deriving `Hub`,
   `MapHub<Unrelated>`, `SendAsync` on a non-hub object, a dynamic method name
   and a commented `MapHub` produce no hub or send fact. Check the real
   repository before implementation.

8. **SignalR client connections, handlers and typed hubs (SignalR frequency: 0
   `HubConnectionBuilder`/`WithUrl`/`Build`/`StartAsync`/`On`/`InvokeAsync`/
   `SendAsync` calls, 0 typed hub interfaces in the sample; real frequency not
   known).** Current support: none. First bounded task after a real hit: extend
   `support/csharp/web/signalr/` to record a client connection to a literal hub
   URL, `On<T>("method", handler)` registrations, literal `InvokeAsync`/
   `SendAsync` method names, and typed hub contracts (`Hub<IClient>` plus the
   client interface methods). Proof sketch: `new HubConnectionBuilder()
   .WithUrl("/chat").Build(); await connection.StartAsync();
   connection.On<string>("ReceiveMessage", Handle);
   await connection.InvokeAsync("Send", "hello");` yields one connection to
   `/chat`, one handler link `Handle -> ReceiveMessage`, and one client send
   fact `Send`; a local `HubConnectionBuilder` lookalike, a dynamic URL, a
   dynamic method name, a handler whose method is not on the typed interface
   and a non-SignalR `IHubContext` lookalike produce nothing. Check the real
   repository and an edit test.

## Open

- Only one public C# repository was available; no second repository was
  indexed. GraphQL/HotChocolate, SignalR and gRPC streaming frequencies are
  therefore 0 or measured only on one bounded sample, not known across C#.
- The two `.proto` files are client and server copies of the same
  `BasketApi.Basket` service with 3 unary RPCs; unique RPC frequency is 3, not
  6 source declarations.
- Two tracked client-generated `.cs` files are in the sample; no server-generated
  files are tracked. Generic C# extraction sees their imports/classes but no
  RPC semantics.
- `support/csharp/web/minimal-api/example/Program.cs` contains
  `MapGrpcService<Greeting>()` as a lookalike, but the route engine emits no
  gRPC endpoint from it; this is not gRPC coverage.
- All support folders named in the ranked candidates are proposals. This check
  changed no program, support rule or example; a real public repository is
  required before opening any zero-frequency GraphQL or SignalR implementation
  task.
