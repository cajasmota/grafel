# MicroProfile depth check

Checked 2026-12-31. Public source read: `quarkus-quickstarts` at `89a14d4` (649 Java files; 107 modules with main Java sources). No private repository was read. "True" is counted from source with `git grep` plus reading; graph numbers are from the current `./grafel index` on that checkout. Test files are excluded; `src/main/java` includes all quickstart modules. No other public corpus contains any `org.eclipse.microprofile.*` import, so Metrics and OpenAPI are reported as not observed rather than guessed.

## Commands (every number)

```sh
. tools/env.sh
Q=<quarkus-quickstarts checkout>
T=<temp index folder>
GRAFEL_METRICS=0 ./grafel index "$Q" "$T/q"
sqlite3 "$T/q/graph.db" "select count(*) from link where kind=22;"   # 13 REQUESTS
sqlite3 "$T/q/graph.db" "select l.kind,count(*) from link l join node d on d.id=l.dst where d.kind=8 and l.kind in (7,8) group by l.kind;" # 7:16, 8:18 = 34
sqlite3 "$T/q/graph.db" "select count(*) from fact where key='http';" # 13 REST Client method facts
```

Counted by reading, without a graph command: the 17 REST Client methods (13 found, 4 missing), 39 MicroProfile Config sites, 4 Health checks, 4 Fault Tolerance annotations, and the absence of Metrics/OpenAPI source forms. A query over `fact` keys confirms no `config-key`, `health-check`, `fault-tolerance`, `metrics`, or `openapi` facts are currently emitted.

## Counts

### MicroProfile REST Client

| Form | Count | Modules/files | Current coverage |
|---|---:|---|---|
| `@RegisterRestClient` interface | 9 (plain 5, `configKey` 1, `baseUri` 3) | 7 modules, 9 files | `support/jvm/microprofile/rest-client/`; request facts for 6 of the 9 interfaces |
| Client verb method (`@GET`/`@POST`) | 17 total: 16 in annotated interfaces (15 GET, 1 POST) + 1 GET in a programmatic client | 8 modules, 10 interfaces | 13/17 found as `REQUESTS`; 4 missing, 0 wrong |
| `@RestClient` injection field | 9 | 7 modules, 7 files | Java field/import extraction only; no separate request edge needed |
| Programmatic `RestClientBuilder.newBuilder().baseUri(...).build(X.class)` | 1 call, 1 client interface/method (`GET /hello`) | 1 module | Not covered: no `@RegisterRestClient`, so no request fact |
| `@RegisterClientHeaders` + `ClientHeadersFactory` | 1 interface + 1 factory class | 1 module | Parsed as imports/types; headers are not graph addresses |
| Root-path client (`@RegisterRestClient(baseUri=...)`, no class/method `@Path`) | 3 methods (`GET /` by JAX-RS default) | 3 modules | Not covered: empty path join emits nothing |

Found request links: 13 (`GET /extensions` x3, `POST /echo`, `GET /extensions` x3 in the classic client sample, and `GET /userName`/`GET /adminName` x3 each in the OIDC client sample). Missing: the 3 Stork `@GET` methods with no `@Path`, and `ResourceClient.hello` in the OpenTelemetry programmatic client. Wrong: 0.

### MicroProfile Config

| Form | Count | Modules/files | Current coverage |
|---|---:|---|---|
| `@ConfigProperty` on a field | 36 (15 with literal `defaultValue`, 1 `Optional<String>`) | 17 modules, 28 files total with the form | None: no `support/jvm/microprofile/config/` and 0 `config-key` facts |
| `@ConfigProperty` on a constructor parameter | 2 (both with `defaultValue`) | 2 modules | None |
| `ConfigProvider.getConfig().getValue("key", type)` | 1 | 1 module | None |
| `@ConfigMapping` / `@ConfigProperties` / `ConfigSource` | 0 | — | No real form in the corpus |

Total: 39 Config sites in 18 modules (38 annotations in 17 modules, plus 1 programmatic lookup in a separate module). Found: 0; missing: 39.

### MicroProfile Reactive Messaging

| Form | Count | Modules/files | Current coverage |
|---|---:|---|---|
| `@Incoming("topic")` method | 8 | 8 modules, 8 files | `support/jvm/microprofile/reactive-messaging/` (`rules.yaml`, `library.yaml`): 8/8 `SUBSCRIBES_TO` |
| `@Outgoing("topic")` method | 11 | 9 modules, 10 files | Same folder: 11/11 `PUBLISHES_TO` |
| `@Channel` field typed `Emitter`/`MutinyEmitter` | 7 | 8 modules, 10 files total with `@Channel` | Same folder: 7/7 `PUBLISHES_TO` |
| `@Channel` field typed `Multi`/`Publisher` | 8 | same | Same folder: 8/8 `SUBSCRIBES_TO` |

Total: 34 source forms, 34 correct links in the current graph (kind 7: 16, kind 8: 18), 12 shared topic nodes, 0 missing, 0 wrong. Field links start at the declaring class, matching the example normal form; `@Incoming`/`@Outgoing` links start at the method.

### MicroProfile Health

| Form | Count | Modules/files | Current coverage |
|---|---:|---|---|
| Class implementing `org.eclipse.microprofile.health.HealthCheck` | 4 | 1 module, 4 files | Classes/functions only; no health marker |
| `@Liveness` on a health check | 2 | same | `support/jvm/microprofile/health/` does not exist; 0 facts |
| `@Readiness` on a health check | 1 | same | None; 0 facts |
| `@Startup` on a health check | 1 | same | None; 0 facts |

Expected: 4 health-check facts (2 liveness, 1 readiness, 1 startup). Found: 0; missing: 4. A separate `@Startup` in `awt-graphics-rest-quickstart` is not from MicroProfile Health and is not counted.

### MicroProfile Metrics

| Form | Count | Modules/files | Current coverage |
|---|---:|---|---|
| `org.eclipse.microprofile.metrics` imports / annotations (`@Counted`, `@Timed`, `@Gauge`, `@Metered`, `@ConcurrentGauge`, `@SimplyTimed`) | 0 | — | None; no form observed |
| `micrometer-quickstart` Micrometer API (`MeterRegistry`, `Timer`, `counter`, `gaugeCollectionSize`) | 1 module (not MicroProfile Metrics) | 1 module | Out of scope; not counted as a MicroProfile form |

Expected: 0; found: 0; missing: 0. No support folder exists and no candidate is justified without a real MicroProfile Metrics repository.

### MicroProfile OpenAPI

| Form | Count | Modules/files | Current coverage |
|---|---:|---|---|
| `org.eclipse.microprofile.openapi` imports / annotations (`@Operation`, `@APIResponse`, `@RequestBody`, `@Content`, `@Tag`, `@SecurityRequirement`, `@Schema`, `@OpenAPIDefinition`) | 0 | — | None; no annotation form observed |
| Module with `quarkus-smallrye-openapi` dependency | 1 (`openapi-swaggerui-quickstart`) | 1 module | Its 3 JAX-RS endpoints (`GET/POST/DELETE /fruits`) are found by `support/jvm/jakarta/rest/` |
| Test request to generated `/q/openapi` | 1 | 1 test file | Runtime generated document; not a source form |

Expected annotation facts: 0; found: 0; missing: 0. The generated OpenAPI document is a runtime output from the already-covered JAX-RS endpoints; no support folder exists and no candidate is justified without a real annotated source use.

### MicroProfile Fault Tolerance

| Form | Count | Modules/files | Current coverage |
|---|---:|---|---|
| `@Retry` | 1 (`CoffeeResource.coffees`) | 1 module, 2 files total | None: no `support/jvm/microprofile/fault-tolerance/` and 0 facts |
| `@CircuitBreaker` | 1 (`CoffeeRepositoryService.getAvailability`) | same | None; 0 facts |
| `@Timeout` | 1 (`CoffeeResource.recommendations`) | same | None; 0 facts |
| `@Fallback` | 1 (`CoffeeResource.recommendations`, `fallbackMethod="fallbackRecommendations"`) | same | None; 0 facts |
| `@Bulkhead` / `@Asynchronous` | 0 | — | No real form in the corpus |

Expected: 4 policy annotations on 3 methods in 2 classes. Found: 0; missing: 4. The plain `fallbackRecommendations` method has no annotation and is not counted as a fifth site.

## Ranked gaps

| Rank | Area | Missing form | Frequency | First bounded task candidate |
|---:|---|---|---:|---|
| 1 | MicroProfile Config | `@ConfigProperty` field and constructor injection | 38 sites, 17 modules | Add `support/jvm/microprofile/config/` annotation rules and example emitting literal `config-key` facts |
| 2 | MicroProfile Health | `HealthCheck` classes with `@Liveness`/`@Readiness`/`@Startup` | 4 classes/annotations, 1 module | Add `support/jvm/microprofile/health/` class rules and example emitting `health-check` facts |
| 3 | MicroProfile Fault Tolerance | `@Retry`/`@CircuitBreaker`/`@Timeout`/`@Fallback` | 4 annotations, 3 methods, 2 classes, 1 module | Add `support/jvm/microprofile/fault-tolerance/` method rules and example emitting policy facts |
| 4 | MicroProfile REST Client | Root-path `@RegisterRestClient` method with no `@Path` | 3 methods, 3 modules | Make the REST Client path join use `/` when neither class nor method has `@Path` |
| 5 | MicroProfile REST Client | Programmatic `RestClientBuilder...build(X.class)` client | 1 interface/method, 1 module | Recognize builder clients in Java linking and emit `REQUESTS` for their verb methods |
| 6 | MicroProfile Config | `ConfigProvider.getConfig().getValue` lookup | 1 call, 1 module | Add a call rule/example emitting a literal `config-key` fact on the caller |
| — | MicroProfile Reactive Messaging | None | 34/34 links correct | No gap; keep `support/jvm/microprofile/reactive-messaging/` unchanged |
| — | MicroProfile Metrics | None observed | 0 source forms | No candidate until a real MicroProfile Metrics repository exists |
| — | MicroProfile OpenAPI | None observed | 0 annotation forms | No candidate until a real annotated OpenAPI repository exists |

### 1. MicroProfile Config: `@ConfigProperty` sites

Goal: each literal `@ConfigProperty(name="...")` on a field or constructor parameter gives a `config-key` fact on the owning type, recording the key and whether a literal default exists; never record the value itself. Folders: new `support/jvm/microprofile/config/` (`about.yaml`, `rules.yaml`, `example/`).

Input: `@ConfigProperty(name="greeting.message") String message;`, `@ConfigProperty(name="greeting.suffix", defaultValue="!") String suffix;`, and `@ConfigProperty(name="flag", defaultValue="true") boolean flag` as a constructor parameter. Output: `fact GreetingResource config-key = greeting.message`, `greeting.suffix (default)`, and `flag (default)`; 3 facts, 0 values. Edge cases: `@Value` or another framework's annotation gives nothing; a dynamic key expression gives nothing; `Optional<String>` still counts as the key; no `@ConfigMapping` rule until a real use is found.

Proof sketch: add the three sites plus a same-named non-MicroProfile lookup to `support/jvm/microprofile/config/example/`; run `python3 tools/examples.py --write jvm/microprofile/config`; check the expected graph has exactly three facts and no emitted default value, and that a fresh and edited index agree.

### 2. MicroProfile Health: health-check registrations

Goal: a class implementing `org.eclipse.microprofile.health.HealthCheck` with `@Liveness`, `@Readiness`, or `@Startup` gives one `health-check` fact on the class with its category; classes without the interface or with another package's `@Startup` give nothing. Folders: new `support/jvm/microprofile/health/` (`about.yaml`, `rules.yaml`, `example/`).

Input: `@Liveness class DataHealthCheck implements HealthCheck { ... }`, `@Readiness class DbCheck implements HealthCheck`, `@Startup class BootCheck implements HealthCheck`. Output: facts `health-check = liveness`, `readiness`, `startup` on the three types. Edge cases: an annotation with no `HealthCheck` implementation gives nothing; a class with two category annotations gets one fact per category; ordinary methods and response-builder calls make no health node; a non-MicroProfile `@Startup` gives nothing.

Proof sketch: add the three classes plus a negative class to `support/jvm/microprofile/health/example/`; run `python3 tools/examples.py --write jvm/microprofile/health`; expected graph has exactly three facts, no guessed check names, and the example's edit test preserves them.

### 3. MicroProfile Fault Tolerance: policy facts

Goal: `@Retry`, `@CircuitBreaker`, `@Timeout`, and `@Fallback` on a method give one fact per annotation on that method with the policy name and literal arguments; an unknown/dynamic argument stays unguessed, and a plain method gives nothing. Folders: new `support/jvm/microprofile/fault-tolerance/` (`about.yaml`, `rules.yaml`, `example/`).

Input: `@Retry(maxRetries=4, retryOn=RuntimeException.class) coffees()`, `@CircuitBreaker(requestVolumeThreshold=4) getAvailability()`, and `@Timeout(250) @Fallback(fallbackMethod="fallbackRecommendations") recommendations()`. Output: four facts on the three methods (`retry`, `circuit-breaker`, `timeout`, `fallback`). Edge cases: two annotations on one method give two facts; `@Bulkhead`/`@Asynchronous` appear only when a real corpus uses them; the fallback method is not linked or invented when the named method is absent; annotations from another package give nothing.

Proof sketch: add the three positive methods and a plain method to `support/jvm/microprofile/fault-tolerance/example/`; run `python3 tools/examples.py --write jvm/microprofile/fault-tolerance`; expected graph has four facts over three methods, no extra fact on `fallbackRecommendations`, and a clean edit comparison.

### 4. MicroProfile REST Client: root-path request methods

Goal: a `@RegisterRestClient` interface method with a verb annotation and neither a class nor a method `@Path` asks for `http:<VERB>:/`; existing `@Path` joins stay unchanged. Folders: `support/jvm/microprofile/rest-client/` (`rules.yaml`, `example/`); adjust the Java path join only if the rule table cannot express the `/` default.

Input: `@RegisterRestClient(baseUri="stork://my-service") interface MyService { @GET String get(); }`. Output: `MyService.get -REQUESTS-> http:GET:/`; 3 such Stork methods in the corpus become found. Edge cases: class `@Path("/x")` with a verb and no method path stays `/x`; method `@Path("/y")` joins `/x/y`; a method with no verb gives nothing; a non-client JAX-RS resource is unchanged.

Proof sketch: extend `support/jvm/microprofile/rest-client/example/` with the Stork-like client and a resource-like negative; run `python3 tools/examples.py --write jvm/microprofile/rest-client`; expected graph has `REQUESTS` to `http:GET:/` and no duplicate request for the negative. Re-run on `quarkus-quickstarts` and check `kind=22` rises from 13 to 16 with 0 wrong.

### 5. MicroProfile REST Client: programmatic builder clients

Goal: when a method calls `RestClientBuilder.newBuilder()...build(X.class)` and `X` is a project interface with JAX-RS verb methods, its verb methods ask for their declared addresses; no `@RegisterRestClient` is required. Folders: `src/languages/java/` (client-builder recognition) and `support/jvm/microprofile/rest-client/example/`.

Input: `ResourceClient c = RestClientBuilder.newBuilder().baseUri(uriInfo.getBaseUri()).build(ResourceClient.class); c.hello();` with `@Path("/") interface ResourceClient { @GET @Path("/hello") String hello(); }`. Output: `ResourceClient.hello -REQUESTS-> http:GET:/hello`; the 1 OpenTelemetry client method in the corpus becomes found. Edge cases: builder without a literal class argument gives nothing; `build(SomeResource.class)` on an unannotated class with no verb methods gives nothing; existing `@RegisterRestClient` clients keep their current links; a resource that is not built as a client is not guessed.

Proof sketch: add the interface and builder call to the REST Client example; run `python3 tools/examples.py --write jvm/microprofile/rest-client`; expected graph has one new request and no link for a builder call with an unknown class. Re-run the corpus and check `kind=22` rises to 17.

### 6. MicroProfile Config: programmatic `ConfigProvider` lookup

Goal: a literal key passed to `ConfigProvider.getConfig().getValue("key", Type.class)` gives a `config-key` fact on the calling function/type; a dynamic key gives nothing and the returned value is never emitted. Folders: `support/jvm/microprofile/config/` (`rules.yaml`, `example/`).

Input: `String keycloakUrl = ConfigProvider.getConfig().getValue("keycloak.url", String.class);`. Output: `fact CustomTenantResolver.resolve config-key = keycloak.url`; the 1 corpus call becomes found. Edge cases: `getOptionalValue` uses a literal key the same way when a real use appears; `getValue(dynamicName, String.class)` gives nothing; unrelated `getValue` calls on maps/other types give nothing; no config value is read or stored.

Proof sketch: add the literal call and a dynamic-key negative to the Config example; run `python3 tools/examples.py --write jvm/microprofile/config`; expected graph has one `config-key` fact at the caller and no fact for the negative. Re-run the corpus and check the one `ConfigProvider` site is counted.

### Checked with no gap

- **MicroProfile Reactive Messaging:** all 34 real forms are covered by `support/jvm/microprofile/reactive-messaging/` and the current graph has 34 correct links, 0 missing and 0 wrong. Do not add a rule.
- **MicroProfile Metrics:** 0 MicroProfile Metrics forms appear in the available public source. `micrometer-quickstart` is Micrometer, not MicroProfile Metrics, and is not a candidate.
- **MicroProfile OpenAPI:** 0 explicit MicroProfile OpenAPI annotations appear. The one OpenAPI module generates a document from 3 JAX-RS endpoints already covered by `support/jvm/jakarta/rest/`; a candidate can be written only after a real repository with OpenAPI annotations or document inputs is checked.
