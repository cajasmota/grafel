# Depth check: Jakarta CDI and JAX-RS

Checked 2026-12-31. Source truth was read from a public `quarkus-quickstarts` checkout, Java files under `src/main/java` only (385 files; tests excluded). The public `spring-petclinic` sample has 0 Jakarta CDI or JAX-RS forms. Counts mean annotation occurrences or declaration sites unless a row says otherwise. Imports alone are not coverage: "found" means a graph node, link or fact produced by a support rule.

## Commands (every number)

```sh
. tools/env.sh
Q=<public quarkus-quickstarts checkout>
T=<temp dir>
GRAFEL_METRICS=0 ./grafel index "$Q" "$T/q"

git -C "$Q" ls-files '*/src/main/java/*.java' | wc -l                       # 385
for a in ApplicationScoped RequestScoped Singleton Inject Observes PostConstruct PreDestroy Named; do
  printf '%s ' "$a"; git -C "$Q" grep -hoE "@$a\b" -- '*/src/main/java/*.java' | wc -l
done
# ApplicationScoped 97, RequestScoped 4, Singleton 3, Inject 143, Observes 28,
# PostConstruct 5, PreDestroy 1, Named 3
git -C "$Q" grep -hoE '@(GET|POST|PUT|DELETE|PATCH|HEAD|OPTIONS)\b' -- '*/src/main/java/*.java' | sort | uniq -c
# 224 GET, 79 POST, 23 PUT, 26 DELETE; 0 PATCH/HEAD/OPTIONS
git -C "$Q" grep -hoE '@(Produces|Consumes)\b' -- '*/src/main/java/*.java' | sort | uniq -c
# 149 @Produces (142 JAX-RS, 7 CDI), 35 @Consumes
git -C "$Q" grep -l 'import org.eclipse.microprofile.rest.client.inject.RegisterRestClient' -- '*/src/main/java/*.java' | wc -l
# 9 files, 16 HTTP-annotated client methods
sqlite3 "$T/q/graph.db" "select count(*) from node where kind=7 and extra='jaxrs-endpoint';"                    # 336
sqlite3 "$T/q/graph.db" "select count(*) from link l join node d on d.id=l.dst where l.kind=22;"              # 13 REQUESTS links
sqlite3 "$T/q/graph.db" "select count(*) from node where kind=10;"                                            # 1 job/bean node (Spring)
sqlite3 "$T/q/graph.db" "select key,count(*) from fact where key in ('bean','qualifier','ref','called by') group by key order by key;"
# called by 7, bean 2, qualifier 1; 6 of the 7 called-by facts are CDI lifecycle methods labelled Spring
```

Counted by reading without a command: the split of the 143 `@Inject` sites into 142 fields (111 files) and 1 constructor (1 file); the 7 unique client interface names in 9 files (three copies of `MyService`); the path-less 3 `MyService.get` methods; the one programmatic `RestClientBuilder` chain; the JAX-RS versus CDI split of `@Produces`; and the qualified-annotation imports used to exclude Spring `@Qualifier`.

## Counts

### Jakarta CDI beans, injection and qualifiers

| Form | Source count (files) | Current coverage | Support folder |
|---|---:|---|---|
| `@ApplicationScoped` bean class | 97 (97) | 0 bean/job nodes; imports only | none |
| `@RequestScoped` bean class | 4 (4) | 0 bean/job nodes; imports only | none |
| `@Singleton` bean class | 3 (3) | 0 bean/job nodes; imports only | none |
| `@Inject` field injection | 142 (111) | 0 injection facts/links | none |
| `@Inject` constructor injection | 1 (1) | 0 injection facts/links | none |
| `@Inject` method/initializer injection | 0 (0) | — | none |
| CDI `@Produces` producer method | 7 (3) | 0 bean nodes/facts; JAX-RS `@Produces` (142) is a separate form | none |
| `@Observes` event parameter | 28 (23) | 0 observer facts/links | none |
| `@Named` bean name | 3 (3) | 0 name facts; all 3 are function classes under `src/main/java` | none |
| `@Identifier` qualifier field | 2 (2) | 0 qualifier facts | none |
| `@RestClient` qualifier field | 9 (7) | 0 injection/qualifier facts; client rule covers methods only | none for CDI; `support/jvm/microprofile/rest-client/` for client methods |
| Custom Jakarta `@Qualifier` declaration/use | 0 (0); Spring `@Qualifier` has 2 fields in 1 file as a lookalike | 0 | none |
| `@PostConstruct` lifecycle callback | 5 (5) | 5 facts `called by = Spring, at the start` | `support/jvm/spring/context/` (applied to CDI files) |
| `@PreDestroy` lifecycle callback | 1 (1) | 1 fact `called by = Spring, at the end` | `support/jvm/spring/context/` (applied to CDI files) |
| `@ActivateRequestContext` | 1 (1) | 0 facts/links | none |

Totals: 104 scoped bean classes, 143 `@Inject` sites in 112 files (142 field, 1 constructor, 0 method), 7 CDI producers, 28 observers, 14 name/qualifier uses (3 `@Named`, 2 `@Identifier`, 9 `@RestClient`), and 6 lifecycle methods. The graph has 0 CDI bean nodes and 0 CDI facts; its single kind-10 job/bean node is Spring's `capitalizeFunction`. Other CDI scopes/qualifiers (`@SessionScoped`, `@ConversationScoped`, `@Dependent`, `@Default`, `@Alternative`, `@ObservesAsync`, `@Disposes`) have 0 observed uses.

### JAX-RS resources and clients

| Form | Source count (files) | Current coverage | Support folder |
|---|---:|---|---|
| Resource endpoint on a `@Path` class | 335 true server endpoints: GET 208, POST 78, PUT 23, DELETE 26; no PATCH/HEAD/OPTIONS | 336 `jaxrs-endpoint` nodes and `IMPLEMENTS` links: 335 correct server endpoints + 1 programmatic client interface mislabelled as a server endpoint | `support/jvm/jakarta/rest/` |
| JAX-RS `@Produces` / `@Consumes` | 142 (93 files) / 35 (30 files); the other 7 `@Produces` are CDI | 0 media-type facts or links | `support/jvm/jakarta/rest/` (no media rule) |
| Sub-resource locator (`@Path` method without HTTP verb) | 0 (0) | — | `support/jvm/jakarta/rest/` |
| `@ApplicationPath` | 0 (0) | — | `support/jvm/jakarta/rest/` |
| Declarative REST client `@RegisterRestClient` interface methods | 16 methods in 9 files (7 unique interface names; 15 GET, 1 POST) | 13/16 methods emit `REQUESTS` + `http` facts; 3 path-less `MyService.get` methods missing | `support/jvm/microprofile/rest-client/` |
| `@RestClient` injected client field | 9 (7 files; 5 also carry `@Inject`) | 0 injection facts/links; only client method addresses are covered | `support/jvm/microprofile/rest-client/` for methods; no CDI support folder |
| `@RegisterClientHeaders` | 1 (1) | 0 facts/links; header factory not modeled | `support/jvm/microprofile/rest-client/` |
| Programmatic REST client via `RestClientBuilder...build(Interface.class)` | 1 chain in 1 file; target interface has 1 method (`ResourceClient.hello`) | `ResourceClient.hello` is emitted as a server endpoint `IMPLEMENTS`; caller `chain` has `CALLS` to the interface method but 0 `REQUESTS` | none (`support/jvm/jakarta/rest/` accepts any `@Path` interface as a resource) |
| Core `jakarta.ws.rs.client` API (`ClientBuilder`, `WebTarget`, `Invocation.Builder`) | 0 (0) | — | none |
| `@ClientHeaderParam`, `@RegisterProvider` | 0 (0) | — | none |

The 13 declarative client `REQUESTS` links target 3 open request endpoints (`/extensions`, `/userName`, `/adminName`, shared by 12 links) and the `/echo` server endpoint (1 link). The missing three are `stork-dns-quickstart`, `stork-kubernetes-quickstart` and `stork-quickstart`: each `MyService` is an `@RegisterRestClient(baseUri = "stork://my-service")` interface with `@GET String get()` and no `@Path` on class or method.

## Ranked gaps

Ranked by value for an answer in 10–20 minutes: foundational bean model first, then highest real-use coverage, then existing-feature correctness. Frequencies are the counts above.

1. **CDI bean scopes, producer methods and names** — 104 scoped classes (`@ApplicationScoped` 97, `@RequestScoped` 4, `@Singleton` 3), 7 CDI `@Produces` methods, 3 `@Named` classes. Support folder: new `support/jvm/jakarta/cdi/` (`about.yaml`, `rules.yaml`, `example/`). Goal: emit the existing kind-10 bean/job node for each scoped class and producer method, `MAPS_TO` to the project class or unique return type, with `class`/`bean`/`qualifier` facts; a literal `@Named("x")` sets the name, and only `jakarta.enterprise.inject.Produces` is a producer. Proof sketch: input `@ApplicationScoped @Named("greeter") class GreeterService {}` and `@ApplicationScoped class KafkaProviders { @Produces KafkaConsumer<String,String> getConsumer() { ... } }` -> `job greeter`, `greeter -MAPS_TO-> GreeterService`, `job getConsumer` with `class = KafkaConsumer`; a JAX-RS `@Produces(MediaType.TEXT_PLAIN)` method gives no bean node; a plain class without scope/producer gives none; unknown or ambiguous producer return type keeps the node/fact without a guessed `MAPS_TO`; `@ActivateRequestContext` (1) is a fact only, not a scope. Edge cases: `@Named` from another package, duplicate literal bean names, and `@Produces` imported from `jakarta.ws.rs` must not match.

2. **CDI injection points and qualifier facts** — 143 `@Inject` sites in 112 files (142 fields in 111 files, 1 constructor in 1 file, 0 methods) plus 11 qualifier field sites (9 `@RestClient` in 7 files, 2 `@Identifier` in 2 files). Support folder: `support/jvm/jakarta/cdi/` (same new folder, after the bean model). Goal: record each `jakarta.inject.Inject` field or constructor parameter as an injection point on its enclosing type, and record literal qualifier values (`@Named`, `@Identifier`, `@RestClient`) as qualifier facts; no guessed target when the type is unknown or ambiguous. Proof sketch: input `@ApplicationScoped class Resource { @Inject Service service; @Inject @Identifier("primary") Repo repo; @Inject Resource(Client client) {} }` -> `fact Resource ref = Service;Repo;Client` in source order and a literal qualifier fact (`primary`, `RestClient`); a Spring `@Qualifier("noopFunction")` and a non-Jakarta `@Inject` lookalike give nothing; `Instance<T>`/`Provider<T>` records only a single written type argument, not an inferred bean. Edge cases: constructor and field forms both count; `@Inject @RestClient` is one injection point; `@ConfigProperty` without `@Inject` is not counted here.

3. **Declarative REST client root path** — 3 missing `REQUESTS` of 16 declarative client methods (`MyService.get` in 3 modules). Support folder: `support/jvm/microprofile/rest-client/rules.yaml`. Goal: when a `@RegisterRestClient` interface method has no class or method `@Path`, join the absent path pieces to `/`, emit the `http` fact (`GET /`) and `REQUESTS` link. Proof sketch: input `@RegisterRestClient(baseUri = "stork://my-service") interface MyService { @GET String get(); }` -> `fact MyService.get http = GET /`, `endpoint http:GET:/`, `MyService.get -REQUESTS-> http:GET:/`; existing `@Path("/catalog")` + `@Path("/items/{id}")` stays `/catalog/items/{id}`; a plain interface without `@RegisterRestClient` gives no client endpoint; `@RegisterClientHeaders` (1) remains a fact without a guessed factory link. Edge cases: a path `/` already present must not become `//`; `HEAD`/`OPTIONS` remain absent unless observed; dynamic `baseUri` stays as written on the fact.

4. **Programmatic REST client builder target** — 1 chain in 1 file, 1 target method (`ResourceClient.hello`); currently emitted as a server endpoint `IMPLEMENTS` instead of a client need. Folders: `support/jvm/microprofile/rest-client/` (`library.yaml`, `rules.yaml`) plus the Java `opens_class`/call handling and an exclusion from the `jakarta/rest` server endpoint rule when the interface is used only as a client build target. Goal: `RestClientBuilder.newBuilder().baseUri(...).build(ResourceClient.class)` and its method call make a `REQUESTS` link from the caller to the target method's address, with no server `IMPLEMENTS` for the client interface. Proof sketch: input `@Path("/") interface ResourceClient { @GET @Path("/hello") String hello(); }` and `@Path("/") class Caller { @GET @Path("/chain") String chain() { return RestClientBuilder.newBuilder().baseUri(uri).build(ResourceClient.class).hello(); } }` -> `Caller.chain -REQUESTS-> http:GET:/hello`; when no server offers `/hello`, the existing open request endpoint shape is used; a normal `@Path class ItemResource` stays a server endpoint; a plain `@Path` interface never built as a client keeps its current behavior; unknown class literal or dynamic builder target emits nothing.

5. **CDI lifecycle callbacks without the Spring label** — 6 methods in 5 files (5 `@PostConstruct`, 1 `@PreDestroy`), currently all 6 facts say `Spring`. Folders: `support/jvm/spring/context/rules.yaml` (gate the Spring lifecycle rules to Spring files/projects) and the new `support/jvm/jakarta/cdi/`. Goal: keep Spring examples byte-for-byte `Spring, at the start/end`, and in files with a CDI scope or `jakarta.inject` import emit `called by = CDI, at the start` / `CDI, at the end`. Proof sketch: input `@ApplicationScoped class AppLifecycleBean { @PostConstruct void init() {} @PreDestroy void close() {} }` -> facts `called by = CDI, at the start` and `called by = CDI, at the end`; the existing Spring `Setup` example remains `Spring, at the start/end`; a class with only `jakarta.annotation.PostConstruct` and no Spring/CDI marker gives no guessed framework. Edge cases: `jakarta.annotation` is shared by both frameworks; do not read `@PostConstruct` as Spring in a Quarkus file or as CDI in a Spring file.

6. **CDI event observers** — 28 `@Observes` parameters in 23 files. Support folder: new `support/jvm/jakarta/cdi/`. Goal: on a method parameter annotated `@Observes` from `jakarta.enterprise.event.Observes`, add an `observes` fact naming the written parameter type on the observer function; keep `@ObservesAsync` (0 observed) as the same rule only when it appears. Proof sketch: input `@ApplicationScoped class Starter { void onStart(@Observes StartupEvent ev) {} }` -> `fact Starter.onStart observes = StartupEvent`; a method with a plain `StartupEvent` parameter and no `@Observes` gives no fact; an imported lookalike `@Observes` from a non-CDI package gives nothing; an unknown/unwritten parameter type makes no guess. Edge cases: one method with two observed parameters gives both facts in source order; observer methods without a CDI bean annotation still count because CDI observes parameters, not scopes.

7. **JAX-RS media-type facts** — 142 JAX-RS `@Produces` occurrences in 93 files and 35 `@Consumes` occurrences in 30 files; no current graph facts. Support folder: `support/jvm/jakarta/rest/`. Goal: for a method-level literal string or `MediaType` constant in `jakarta.ws.rs.Produces`/`Consumes`, add a `produces` or `consumes` fact (joined with `;` in source order, unique) on the handler function; class-level annotation is inherited only when the method has no own annotation. Proof sketch: input `@GET @Produces(MediaType.TEXT_PLAIN) @Consumes(MediaType.APPLICATION_JSON) String hello()` -> `fact ... produces = text/plain`, `fact ... consumes = application/json`; a dynamic or placeholder value gives no fact; a CDI `jakarta.enterprise.inject.Produces` method gives nothing; endpoint address, verb and `IMPLEMENTS` are unchanged. Edge cases: class-level `@Produces("text/html")` applies to methods without their own `@Produces`; method annotation wins over class annotation; only this framework's package counts.
