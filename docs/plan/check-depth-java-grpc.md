# Check on real projects: Java gRPC and protobuf

Checked 2026-12-31. Scope: Java gRPC servers, injected clients, generated
blocking/async stubs, channel builders, `.proto` service declarations, protobuf
messages/builders and Maven gRPC build markers. No program, support table or
example was changed.

**Evidence limit.** The available public Java corpora are `quarkus-quickstarts`
(385 main Java files, 263 test Java files) and `spring-petclinic` (no
gRPC/protobuf). Only two modules of `quarkus-quickstarts` use gRPC:
`grpc-plain-text-quickstart` and `grpc-tls-quickstart` (2 modules, 4 main Java
files, 2 test files with direct gRPC calls, 2 `.proto` files). `spring-petclinic`
has 0 matching Java/pom/Gradle forms. Two more `.proto` files exist in the local
C# `eShop` corpus and are excluded from the Java counts. Network access was not
used; forms marked 0 below are absent from these corpora, not proven absent from
all Java projects.

Counting rules:
- `main` is `src/main/java`; `test` is `src/test/java`. Website/example counts
  are occurrences of the written form (often one per call site or declaration),
  not graph nodes.
- `.proto` counts are declarations per declaration line in the two files; a
  `.proto` option/package/import is not an RPC declaration.
- Build counts are literal Maven module/dependency declarations, not effective
  POM dependencies inherited from a BOM.
- Coverage means nodes, links or facts in grafel's graph. Ordinary Java classes
  and methods are extracted, but a gRPC-looking annotation, type or call that
  produces no RPC node/link is **not covered**.

## Commands (every number)

```sh
. tools/env.sh
Q=<public quarkus-quickstarts checkout>
S=<public spring-petclinic checkout>
T=<temp dir>
GRAFEL_METRICS=0 ./grafel index "$Q" "$T/quarkus"    # 703 files, 1453 functions, 3578 calls
GRAFEL_METRICS=0 ./grafel index "$S" "$T/petclinic"  # 58 files, 195 functions, 823 calls

# Corpus and file totals
git -C "$Q" ls-files '*/src/main/java/*.java' | wc -l  # 385
git -C "$Q" ls-files '*/src/test/java/*.java' | wc -l  # 263
git -C "$Q" grep -lE 'io\.quarkus\.grpc\.(GrpcService|GrpcClient)|examples\.Greeter|GreeterGrpc|HelloRequest|HelloReply' \
  -- '*/src/main/java/*.java' | wc -l                 # 4
git -C "$Q" grep -lE 'GreeterGrpc|MutinyGreeterGrpc|ManagedChannel|NettyChannelBuilder|HelloRequest|HelloReply' \
  -- '*/src/test/java/*.java' | wc -l                 # 2
git -C "$Q" ls-files '*.proto' | wc -l                # 2
git -C "$Q" grep -l 'quarkus-grpc' -- '*pom.xml' | wc -l  # 2
git -C "$Q" grep -E '<module>grpc-' -- 'pom.xml' | wc -l  # 2
git -C "$Q" grep -lE 'protobuf-maven-plugin|protoc-maven-plugin|com\.google\.protobuf:protoc' \
  -- '*pom.xml' 'build.gradle*' | wc -l               # 0
git -C "$Q" ls-files | grep -E 'GreeterGrpc\.java|HelloRequest\.java|HelloReply\.java' | wc -l  # 0
git -C "$S" grep -lEi 'grpc|protobuf|proto3|streamobserver|managedchannel' \
  -- '*.java' '*.xml' '*.gradle*' | wc -l             # 0
find "$S" -name '*.proto' | wc -l                     # 0

# Java gRPC/protobuf forms
for p in '@GrpcService' '@GrpcClient' 'implements Greeter' 'GreeterGrpc\.GreeterBlockingStub' \
  'GreeterGrpc\.newBlockingStub' 'MutinyGreeterGrpc\.newMutinyStub' '\.sayHello\(' \
  'HelloRequest\.newBuilder\(' 'HelloReply\.newBuilder\(' \
  'ManagedChannelBuilder\.forAddress' 'NettyChannelBuilder\.forAddress' 'GrpcSslContexts\.forClient'; do
  printf '%s main=' "$p"; git -C "$Q" grep -hoE "$p" -- '*/src/main/java/*.java' | wc -l
  printf '%s test=' "$p"; git -C "$Q" grep -hoE "$p" -- '*/src/test/java/*.java' | wc -l
done
# @GrpcService 2/0; @GrpcClient 4/0; implements Greeter 2/0;
# GreeterGrpc.GreeterBlockingStub 2/2; newBlockingStub 0/2;
# MutinyGreeterGrpc.newMutinyStub 0/2; .sayHello( 4/4;
# HelloRequest.newBuilder( 4/4; HelloReply.newBuilder( 2/0;
# ManagedChannelBuilder.forAddress 0/1; NettyChannelBuilder.forAddress 0/1;
# GrpcSslContexts.forClient 0/1

# Proto declarations
git -C "$Q" grep -c '^service ' -- '*.proto' | awk -F: '{s+=$2} END{print s}'            # 2
git -C "$Q" grep -cE '^[[:space:]]*rpc ' -- '*.proto' | awk -F: '{s+=$2} END{print s}'   # 2
git -C "$Q" grep -c '^message ' -- '*.proto' | awk -F: '{s+=$2} END{print s}'            # 4
git -C "$Q" grep -cE '^[[:space:]]+(string|int32|bool|int64|bytes|repeated) ' -- '*.proto' \
  | awk -F: '{s+=$2} END{print s}'                                                       # 5
git -C "$Q" grep -oE '\bstream\b' -- '*.proto' | wc -l                                   # 0
git -C "$Q" grep -o 'google\.api\.http' -- '*.proto' | wc -l                             # 0

# Graph evidence: no protobuf/gRPC nodes, links or facts
sqlite3 "$T/quarkus/graph.db" "select count(*) from file where path like '%.proto';"       # 0
sqlite3 "$T/quarkus/graph.db" "select count(*) from node where name like 'grpc:%';"        # 0
sqlite3 "$T/quarkus/graph.db" "select count(*) from node where name in ('Greeter','GreeterGrpc','HelloRequest','HelloReply','MutinyGreeterGrpc');"  # 0
sqlite3 "$T/quarkus/graph.db" "select count(*) from link l join node s on s.id=l.src join node d on d.id=l.dst where s.name in ('helloBlocking','helloMutiny') and d.name='sayHello';"       # 0
sqlite3 "$T/quarkus/graph.db" "select count(*) from link l join node s on s.id=l.src join node d on d.id=l.dst where s.name in ('helloBlocking','helloMutiny') and d.name='generateResponse';" # 2
sqlite3 "$T/quarkus/graph.db" "select count(*) from fact where key like '%rpc%' or key like '%proto%' or key like '%grpc%';"  # 0

# Existing ordinary nodes in the two gRPC modules (kind 3 class, 4 function, 7 HTTP endpoint)
sqlite3 "$T/quarkus/graph.db" "select n.kind,count(*) from node n join file f on f.node=n.file where (f.path like 'grpc-plain-text-quickstart/src/main/java/%' or f.path like 'grpc-tls-quickstart/src/main/java/%') group by n.kind;"  # 3|4, 4|7, 7|4
sqlite3 "$T/quarkus/graph.db" "select count(*) from link l join node s on s.id=l.src join node d on d.id=l.dst join file f on f.node=s.file where l.kind=4 and d.kind=7 and (f.path like 'grpc-plain-text-quickstart/src/main/java/%' or f.path like 'grpc-tls-quickstart/src/main/java/%');"  # 4
```

The 4 REST endpoint nodes and 4 handler `IMPLEMENTS` links come from the
existing `support/jvm/jakarta/rest/` rule: `HelloWorldEndpoint` and
`HelloWorldTlsEndpoint` expose `GET /hello/blocking/{name}` and
`GET /hello/mutiny/{name}` through `@Path`/`@GET`. Those annotations are
ordinary JAX-RS, not gRPC endpoints. The graph has 4 class nodes and 7 function
nodes in these modules (two service `sayHello` methods among them), but the
gRPC annotations and generated types produce no extra node or link.

## Counts

### Coverage

| Form | True | Found | Missing | Wrong | Support folder |
|---|---:|---:|---:|---:|---|
| `.proto` service/RPC inventory | 2 files, 2 services, 2 RPCs | 0 files, 0 RPC nodes | 2 services / 2 RPCs | 0 | none (candidate `support/jvm/grpc/`) |
| Quarkus gRPC server implementations (`@GrpcService` class + service method) | 2 classes, 2 methods | 0 links to RPC | 2 methods | 0 | none (candidate `support/jvm/quarkus/grpc/`) |
| Quarkus gRPC client fields and calls (`@GrpcClient` + `.sayHello`) | 4 fields, 4 calls | 0 client-to-RPC links | 4 calls | 0 | none (candidate `support/jvm/quarkus/grpc/`) |
| Direct Java gRPC test clients (`ManagedChannel`/`NettyChannelBuilder`, `newBlockingStub`, `newMutinyStub`) | 2 channels, 4 calls | 0 client-to-RPC links | 4 calls | 0 | none (candidate `support/jvm/grpc/`) |
| Protobuf message builders (`HelloRequest.newBuilder`, `HelloReply.newBuilder`) | 10 builder sites (8 request, 2 reply) | 0 message nodes/links | 10 sites | 0 | none (candidate `support/jvm/grpc/`) |
| Maven gRPC build markers (`quarkus-grpc`, root modules) | 2 dependencies, 2 module entries | 0 build facts | 4 declarations | 0 | none (candidate `support/jvm/build/maven/`) |
| Adjacent JAX-RS REST endpoints in the same demo classes | 4 endpoints | 4 endpoints, 4 handler links | 0 | 0 | `support/jvm/jakarta/rest/` |

### Java gRPC stubs, services and protobuf forms

| Form | Frequency (main / test) | Current coverage | Support folder |
|---|---:|---|---|
| `@GrpcService` class | 2 / 0 | Missing: ordinary class node; no gRPC service node | none (candidate `support/jvm/quarkus/grpc/`) |
| `implements Greeter` on a service class | 2 / 0 | Missing: generated interface is external and absent from graph; no service link | none (candidate `support/jvm/quarkus/grpc/`) |
| Service method `Uni<HelloReply> sayHello(HelloRequest)` | 2 / 0 | Ordinary Java function node only; not linked to an RPC | none (candidate `support/jvm/quarkus/grpc/`) |
| `@GrpcClient("hello")` injected field | 4 / 0 | Missing: field annotation/type ignored; 2 fields typed `GreeterBlockingStub`, 2 typed generated `Greeter` | none (candidate `support/jvm/quarkus/grpc/`) |
| Production blocking client call `blockingHelloService.sayHello(...)` | 2 / 0 | Missing: external receiver type not resolved; 0 links | none (candidate `support/jvm/quarkus/grpc/`) |
| Production async/interface client call `helloService.sayHello(...)` | 2 / 0 | Missing: external receiver type not resolved; 0 links | none (candidate `support/jvm/quarkus/grpc/`) |
| Test `ManagedChannelBuilder.forAddress(...).usePlaintext().build()` | 0 / 1 | Missing: ordinary call chain only; no channel node/fact | none (candidate `support/jvm/grpc/`) |
| Test TLS channel `NettyChannelBuilder.forAddress(...).sslContext(...).build()` + `GrpcSslContexts.forClient()` | 0 / 1 | Missing: ordinary calls only; no TLS/client facts | none (candidate `support/jvm/grpc/`) |
| `GreeterGrpc.GreeterBlockingStub` variable/field | 2 / 2 | Missing: type is external; no stub binding | none (candidate `support/jvm/grpc/`) |
| `GreeterGrpc.newBlockingStub(channel)` | 0 / 2 | Missing: no stub-to-RPC mapping | none (candidate `support/jvm/grpc/`) |
| `MutinyGreeterGrpc.newMutinyStub(channel)` | 0 / 2 | Missing: no stub-to-RPC mapping | none (candidate `support/jvm/grpc/`) |
| Test client `.sayHello(...)` calls | 0 / 4 | Missing: 0 CALLS/REQUESTS links to RPC | none (candidate `support/jvm/grpc/`) |
| `HelloRequest.newBuilder()` | 4 / 4 | Missing: 0 protobuf message nodes/links | none (candidate `support/jvm/grpc/`) |
| `HelloReply.newBuilder()` | 2 / 0 | Missing: 0 protobuf message nodes/links | none (candidate `support/jvm/grpc/`) |

### Proto and build files

| Form | Frequency | Current coverage | Support folder |
|---|---:|---|---|
| `.proto` files (`proto3`, package `helloworld`, `java_package = "examples"`, `java_multiple_files = true`, outer class `HelloWorldProto`) | 2 files (both modules) | Missing: `.proto` is not read or indexed; 0 file rows | none (candidate `support/jvm/grpc/`) |
| `service Greeter` | 2 (1 per proto) | Missing: no service node | none (candidate `support/jvm/grpc/`) |
| `rpc SayHello (HelloRequest) returns (HelloReply)` | 2 (1 per proto) | Missing: no RPC node | none (candidate `support/jvm/grpc/`) |
| `message HelloRequest` / `message HelloReply` | 4 (2 per proto) | Missing: no message node | none (candidate `support/jvm/grpc/`) |
| Message fields (`name`, `message`, and `count` in plain text) | 5 (plain 3, TLS 2) | Missing: fields not read | none (candidate `support/jvm/grpc/`) |
| Streaming RPC modifier `stream` | 0 | Not observed; no streaming support | none (candidate `support/jvm/grpc/`) |
| gRPC HTTP gateway option `google.api.http` | 0 | Not observed; no gateway/HTTP mapping | none (candidate `support/jvm/grpc/`) |
| Maven `quarkus-grpc` dependency | 2 module poms | Missing: pom build markers not read | none (candidate `support/jvm/build/maven/`) |
| Root aggregator `<module>grpc-*</module>` entries | 2 root pom entries | Missing: module graph not read | none (candidate `support/jvm/build/maven/`) |
| Explicit protobuf compiler plugin (`protobuf-maven-plugin`/`protoc-maven-plugin`) | 0 | Not observed | none |
| Checked-in generated Java (`GreeterGrpc.java`, `HelloRequest.java`, `HelloReply.java`) | 0 | Not observed; code is generated by `quarkus-grpc` | none |

Observed graph result: 0 `.proto` files, 0 RPC/service/message nodes, 0 gRPC
links and 0 gRPC/protobuf facts. The only service-method nodes are the two
ordinary `sayHello` function nodes; client calls in the endpoints resolve to 0
edges, while the 2 local `generateResponse` calls and 4 JAX-RS endpoint links
remain. No wrong gRPC link was found because none is emitted.

## Ranked gaps

Ranking is by foundation first, then observed production frequency in the two
available Java projects, then test-only/generic forms. Each candidate is a
bounded first task, not a full gRPC/protobuf model.

1. **`.proto` service and RPC inventory reader (foundation).**
   Frequency: 2 `.proto` files, 2 `service Greeter`, 2 `rpc SayHello`, 4
   `message` declarations (5 fields); 0 read today. Support folder: none;
   candidate `support/jvm/grpc/` with the reader under `src/documents/proto/`.
   First bounded task: register `.proto` as a document, read only `package`,
   `service` and unary `rpc` declarations, and emit one RPC node per rpc with
   normal name `grpc:/<package>.<Service>/<Method>` (so the observed pair is
   `grpc:/helloworld.Greeter/SayHello`); do not read messages, fields, options
   or comments into nodes, and add no handler links. Proof sketch: fixture
   `package shop; service Orders { rpc Get(Req) returns (Resp); }` ->
   `grpc:/shop.Orders/Get`; a service without rpc, a commented `rpc`, an
   unclosed service and a `message` field named `rpc` -> no node; both real
   modules gain one RPC node and no existing JAX-RS link changes. Edge cases:
   `java_package`/`java_outer_classname` do not replace the proto package;
   multiple services and packages keep distinct names; malformed files emit no
   guessed RPC. Streaming is deliberately left to gap 8.

2. **Quarkus gRPC server implementation links.**
   Frequency: 2 `@GrpcService` classes, 2 `implements Greeter`, 2 service
   `sayHello` methods; currently 0 links. Support folder: none; candidate
   `support/jvm/quarkus/grpc/` (`about.yaml` package `io.quarkus.grpc`,
   `library.yaml`/`rules.yaml` and `example/`), using the RPC nodes from gap 1.
   First bounded task: for a class annotated `io.quarkus.grpc.GrpcService`
   implementing a generated service interface whose simple name matches a proto
   service, resolve an implementation method to the matching proto rpc
   (`sayHello` -> `SayHello` only when the case-insensitive/lower-camel match is
   unique) and emit an `IMPLEMENTS` link from the Java method to the RPC node.
   Proof sketch: fixture proto `service Greeter { rpc SayHello (...) returns
   (...); }` plus `@GrpcService class HelloWorldService implements Greeter {
   Uni<HelloReply> sayHello(HelloRequest req) { ... } }` ->
   `HelloWorldService.sayHello -IMPLEMENTS-> grpc:/helloworld.Greeter/SayHello`;
   negative controls: plain class implementing `Greeter`, `@GrpcService` class
   with no matching interface/method, same method name on a non-service class,
   missing proto, and an annotation/import from another package -> no link.
   Edge cases: service and rpc names must match the proto package/service, not
   only a class named `Greeter`; unresolved overloads emit nothing rather than
   guessing; the existing REST endpoints in the same class stay byte-identical.

3. **Quarkus gRPC client injection and calls.**
   Frequency: 4 `@GrpcClient("hello")` fields (2 blocking-stub type, 2 generated
   interface type) and 4 production `.sayHello(...)` calls (2 blocking, 2
   async/interface); 0 client links. Support folder: none; candidate
   `support/jvm/quarkus/grpc/` after gaps 1–2. First bounded task: resolve a
   field annotated `@GrpcClient("literal")` whose type is a recognized generated
   stub (`GreeterGrpc.GreeterBlockingStub`) or generated service interface
   (`Greeter`) to the matching RPC, and emit a caller-to-RPC `REQUESTS` link from
   the enclosing method on a client call; record the literal client name as a
   fact without guessing when absent. Proof sketch: fixture `@GrpcClient("hello")
   GreeterGrpc.GreeterBlockingStub blocking; void call() {
   blocking.sayHello(HelloRequest.newBuilder().build()); }` ->
   `call -REQUESTS-> grpc:/helloworld.Greeter/SayHello` and a literal `hello`
   client fact; negative controls: field without `@GrpcClient`, unrelated stub
   type, dynamic/unresolved client name, project class with its own `sayHello`,
   and missing proto -> no link; the same fixture with `Greeter service` (the
   observed async field) gives the same RPC target. Edge cases: two clients to
   different services; literal name is optional metadata, never a guessed
   destination; existing REST client `REQUESTS` links remain unchanged.

4. **Classic Java gRPC channel and stub forms (observed in tests; generic).**
   Frequency: `GreeterGrpc.GreeterBlockingStub` 2 main + 2 test; test
   `GreeterGrpc.newBlockingStub(channel)` 2; `MutinyGreeterGrpc.newMutinyStub(channel)`
   2; channel builders `ManagedChannelBuilder.forAddress...usePlaintext().build()`
   1 and `NettyChannelBuilder.forAddress...sslContext(...).build()` +
   `GrpcSslContexts.forClient()` 1; test `.sayHello` calls 4. Support folder:
   none; candidate `support/jvm/grpc/` (`about.yaml` packages `io.grpc` and
   `com.google.protobuf`, `library.yaml`/`rules.yaml`, `example/`) after gap 1.
   First bounded task: bind a local variable assigned from
   `XGrpc.newBlockingStub(channel)` or `XGrpc.newMutinyStub(channel)` to the
   matching proto service, and resolve `client.sayHello(...)` to the RPC node
   with an existing client-to-RPC link; do not model channel addresses or TLS as
   graph endpoints. Proof sketch: fixture proto + test method
   `ManagedChannel channel = ManagedChannelBuilder.forAddress("localhost", port)
   .usePlaintext().build(); GreeterGrpc.GreeterBlockingStub client =
   GreeterGrpc.newBlockingStub(channel); client.sayHello(HelloRequest.newBuilder()
   .build());` -> caller -> `grpc:/helloworld.Greeter/SayHello`; negative
   controls: dynamic/unresolved stub factory, different service, project
   `sayHello` method, unknown channel and no proto -> no link; the TLS
   `NettyChannelBuilder` test gives the same target and no guessed address.
   Edge cases: stub stored in a field/local, chained `newMutinyStub(channel)
   .sayHello(...)`, multiple generated services in one module.

5. **Protobuf messages and generated builder links.**
   Frequency: 4 `message` declarations, 5 fields; Java builders
   `HelloRequest.newBuilder()` 4 main + 4 test, `HelloReply.newBuilder()` 2 main
   (10 total); 0 message nodes/links today. Support folder: none; candidate
   `support/jvm/grpc/` after gap 1 (extend the proto reader beyond service/RPC).
   First bounded task: read top-level `message` declarations and exact field
   names/types into message nodes, then link a Java
   `Message.newBuilder()...build()` chain to the message when the import/package
   resolves to that proto; do not infer fields from getter/setter calls when the
   type is unresolved. Proof sketch: proto `package helloworld; message
   HelloRequest { string name = 1; }` plus Java
   `HelloRequest.newBuilder().setName("neo").build()` -> `CREATES` link/call-site
   fact for `HelloRequest`; negative controls: project class named `HelloRequest`,
   dynamic builder class, missing proto and a builder with no literal message ->
   no link; both observed messages and the 5 fields appear once per declaration.
   Edge cases: `java_multiple_files` names map by `java_package`; nested/same
   simple names in different packages stay distinct; no guessed field type.

6. **Maven gRPC build markers.**
   Frequency: 2 module poms with `quarkus-grpc`, 2 root aggregator module
   entries; 0 explicit protobuf compiler plugin and 0 checked-in generated Java.
   Support folder: none; candidate `support/jvm/build/maven/` (the intended
   build folder in `docs/plan/support-folders.md`, or a minimal marker file under
   `support/jvm/grpc/` if only gRPC needs it). First bounded task: read an exact
   literal `<artifactId>quarkus-grpc</artifactId>` dependency and literal
   `<module>grpc-*</module>` aggregator entries, recording a gRPC build marker
   on the module/file; ignore versions, properties, BOM imports, profiles and
   plugins in this slice. Proof sketch: fixture root pom with
   `<module>grpc-demo</module>` and module pom with
   `<artifactId>quarkus-grpc</artifactId>` -> one module marker; negative
   controls: `quarkus-grpc-test`, `protobuf-java`, property-derived artifactId
   and a sibling module with no dependency -> none. Edge cases: duplicate
   dependency/entry is one marker; a root module with no `.proto` still gets the
   build marker but no RPC node; no build node is guessed when Maven parsing is
   not present.

7. **Classic Java gRPC servers (`GreeterGrpc.GreeterImplBase` / `ServerBuilder`).**
   Frequency: 0 observed in the available Java corpora (both real modules use
   Quarkus `@GrpcService implements Greeter`, not `ImplBase`); real-use
   frequency is not known, so hold implementation below observed forms. Support
   folder: none; candidate `support/jvm/grpc/` after gap 1. First bounded task:
   recognize a class `extends GreeterGrpc.GreeterImplBase` with a `sayHello`
   override and link it to the matching RPC node; optionally recognize
   `ServerBuilder...addService(new GreeterImpl())` only as a registration fact,
   not a new endpoint. Proof sketch: fixture proto + `class GreeterImpl extends
   GreeterGrpc.GreeterImplBase { void sayHello(HelloRequest req,
   StreamObserver<HelloReply> out) {} }` -> handler link to
   `grpc:/helloworld.Greeter/SayHello`; negative controls: plain `GreeterImpl`
   class, missing proto, wrong service base, `UnimplementedGreeterImplBase`
   registration without an implementation -> no guessed link. Edge cases:
   `ImplBase` from a different generated service, overloaded method names, and
   server registration before/without a proto remain unresolved.

8. **Streaming RPCs and HTTP gateway (watchlist; 0 observed).**
   Frequency: 0 `stream` markers and 0 `google.api.http` options in the two
   `.proto` files. Support folder: none; candidate `support/jvm/grpc/` extending
   the gap-1 reader. First bounded task: recognize `stream` on either request or
   response of an rpc and record a streaming marker on the same RPC node; never
   turn `google.api.http` into an HTTP endpoint in this task. Proof sketch:
   fixture `service Events { rpc Watch(Req) returns (stream Event); }` -> one
   RPC node marked streaming; unary `SayHello` remains unchanged; a commented
   `rpc`, a `stream` in a message field and a gateway option alone -> no extra
   node or HTTP route. Edge cases: bidirectional streaming is one RPC with both
   directions marked; malformed/extra options do not create endpoints; hold
   until a public Java gRPC repository uses streaming or a gateway.

## Open

- Real-project frequency is limited to the two available public Java corpora;
  `spring-petclinic` has no gRPC/protobuf forms, and no public non-Quarkus Java
  gRPC repository is available offline. Index a classic grpc-java or Spring gRPC
  project before promoting gaps 4, 7 or Spring-specific forms (`org.springframework.grpc`)
  into implementation.
- All observed production service/client forms are Quarkus-specific
  (`@GrpcService`, `@GrpcClient`), while the only direct stub/channel construction
  is in tests. The grammar and generated Java types are absent from the graph
  because no generated sources are checked in and `.proto` files are not read.
- The two gRPC modules' four JAX-RS REST endpoints are already covered by
  `support/jvm/jakarta/rest/`; they are included as an adjacent control, not as
  gRPC coverage.
