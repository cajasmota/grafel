# Java HTTP clients depth check: OkHttp, Retrofit, Apache HttpClient, RestTemplate and WebClient

Checked 2026-12-31. Source truth was read from two public checkouts
(`spring-petclinic` at `3be767b`, 30 main Java files; `quarkus-quickstarts` at
`89a14d4`, 385 main Java files under `*/src/main/java`) and the checked-in
examples. No private repository or path was read. Test files are excluded from
the true counts. No program, support table or example was changed.

Counting rule: one row per written client form; frequency is source occurrences
in the checked-in samples plus main code of the two public corpora. "Found"
means a graph request link, request endpoint or HTTP fact produced by the
current index, not an import or a function declaration. A call with a dynamic
address that cannot be decided stays unresolved and is not guessed; a helper
whose literal address comes from its caller is attributed to that caller.

Checked-in samples:

- Retrofit: `support/jvm/android/retrofit/example/` (2 Retrofit interfaces, 6
  annotated methods, plus 1 JAX-RS lookalike interface).
- RestTemplate: 4 Java files in `examples/calls-values/`,
  `examples/values-java/`, `examples/env-files/` and
  `examples/together/versioned-base-url-join/` (13 client call sites: 4
  `getForObject`, 9 `exchange`).
- OkHttp, Apache HttpClient and Spring WebClient: 0 occurrences in the
  checked-in samples and in the two public corpora.

Lookalikes not counted as client calls: quarkus main has 1 file importing
`org.apache.hc.core5.http.io.entity.EntityUtils` (no client execution) and 8
test files importing `org.apache.http.*` status/cookie classes; petclinic has
4 test files using Spring `RestClient`; quarkus has 2 main files using the
different Vert.x `WebClient` (`io.vertx.mutiny.ext.web.client.WebClient`, 2
request calls, 0 found).

## Commands (every number)

```sh
. tools/env.sh
T=<temporary index folder>
P=<public spring-petclinic checkout>
Q=<public quarkus-quickstarts checkout>

GRAFEL_METRICS=0 ./grafel index "$P" "$T/petclinic"
GRAFEL_METRICS=0 ./grafel index "$Q" "$T/quarkus"
GRAFEL_METRICS=0 ./grafel index support/jvm/android/retrofit/example "$T/retrofit"
GRAFEL_METRICS=0 ./grafel index examples/calls-values "$T/calls-values"
GRAFEL_METRICS=0 ./grafel index examples/values-java "$T/values-java"
GRAFEL_METRICS=0 ./grafel index examples/env-files "$T/env-files"
GRAFEL_METRICS=0 ./grafel index examples/together/versioned-base-url-join "$T/vbuj"

find "$P" -name '*.java' -not -path '*/src/test/*' | wc -l          # 30
find "$Q" -path '*/src/main/java/*.java' | wc -l                    # 385
for pat in 'okhttp3|OkHttpClient' 'retrofit2' 'org\.apache\.(http|hc)' \
  'RestTemplate' 'org\.springframework\.web\.reactive\.function\.client\.WebClient' \
  'io\.vertx\..*WebClient'; do
  printf '%s ' "$pat"
  grep -RIlE "$pat" "$P" "$Q" --include='*.java' | grep -v '/src/test/' | wc -l
done
# 0, 0, 1, 0, 0, 2 (the 1 is EntityUtils only; the 2 are Vert.x WebClient)
grep -RIlE 'org\.apache\.(http|hc)' "$Q" --include='*.java' | grep '/src/test/' | wc -l  # 8
grep -RIlE 'org\.springframework\.web\.client\.RestClient' "$P" --include='*.java' | wc -l # 4
grep -RIlE 'io\.vertx\..*WebClient' "$Q" --include='*.java' | grep -v '/src/test/' | wc -l # 2

grep -Rl 'retrofit2' support/jvm/android/retrofit/example --include='*.java' \
  | xargs grep -hE '@(GET|POST|PUT|DELETE|PATCH|HEAD|HTTP)(\(|$|[[:space:]])' | wc -l  # 6
grep -Rl 'org.springframework.web.client.RestTemplate' examples --include='*.java' \
  | xargs grep -hE '\.(getForObject|getForEntity|postForObject|postForEntity|postForLocation|put|delete|patchForObject|headForHeaders|optionsForAllow|exchange|execute)\(' | wc -l  # 13

sqlite3 "$T/petclinic/graph.db" "select count(*) from link where kind=22;"   # 0
sqlite3 "$T/quarkus/graph.db" "select count(*) from link where kind=22;"    # 13, all MicroProfile REST Client
sqlite3 "$T/retrofit/graph.db" "select count(*) from link where kind=22;"   # 5
sqlite3 "$T/retrofit/graph.db" "select count(*) from fact where key='http';" # 5
sqlite3 "$T/retrofit/graph.db" "select count(*) from node where kind=7;"    # 6 (5 Retrofit + 1 JAX-RS lookalike)
sqlite3 "$T/retrofit/graph.db" "select count(*) from link l join node d on d.id=l.dst where l.kind=4 and d.kind=7;" # 1
sqlite3 "$T/calls-values/graph.db" "select count(*) from link l join node s on s.id=l.src join file f on f.node=s.file where l.kind=22 and f.path like '%VisitClient.java%';" # 9
sqlite3 "$T/calls-values/graph.db" "select count(*) from fact where key='http';" # 0
sqlite3 "$T/values-java/graph.db" "select count(*) from link where kind=22;" # 2
sqlite3 "$T/env-files/graph.db" "select count(*) from link l join node s on s.id=l.src join file f on f.node=s.file where l.kind=22 and f.path='javaapp/App.java';" # 1
sqlite3 "$T/env-files/graph.db" "select count(*) from fact where key='base';" # 19 (1 Java App base fact)
sqlite3 "$T/vbuj/graph.db" "select count(*) from link l join node s on s.id=l.src join file f on f.node=s.file where l.kind=22 and f.path='client/OrderClient.java';" # 1
```

Counted by reading without a command: the Retrofit annotation breakdown
(`@GET` 3, `@PUT` 1, `@POST` 1, `@HTTP` 1, with 1 path-less `@Url` method);
the RestTemplate call breakdown (4 `getForObject`, 9 `exchange`), the 4
`RestTemplate` fields and 1 constructor parameter across 4 Java files, and the
conditional append in `VisitClient.appendIf` (2 source paths, 1 emitted).

## Counts

### Coverage summary

| Client | Public main files | Checked-in source forms | Found | Current support folder / owner |
|---|---:|---|---:|---|
| OkHttp | 0 | 0 observed | 0 | none; intended `support/jvm/web/okhttp/` |
| Retrofit | 0 | 6 annotated methods in 2 interfaces | 5/6 addressable; 1 dynamic `@Url` unresolved; 0 wrong | `support/jvm/android/retrofit/` |
| Apache HttpClient | 0 client files (1 EntityUtils import) | 0 observed | 0 | none; intended `support/jvm/web/apache-httpclient/` |
| RestTemplate | 0 | 4 files, 13 call sites | 13 request links; 1 uncertain branch missing; 1 unknown address unresolved; 0 wrong | no support folder; shared value follower `rules/needs/http.json` + `src/systems/values/` |
| Spring WebClient | 0 | 0 observed | 0 | no support folder; shared value follower `rules/needs/http.json` + `src/systems/values/` |
| Vert.x WebClient (not Spring; out of count) | 2 files, 2 request calls | 0 | 0 | none |

### Retrofit forms and coverage

Current support: `support/jvm/android/retrofit/` (`about.yaml`, `rules.yaml`,
`example/`). The rule reads `retrofit2.http` method annotations, joins literal
or class-constant path parts and emits an `http` fact plus `REQUESTS` to the
request endpoint. Dynamic paths are not invented.

| Form | Frequency | Found | Current support folder / coverage |
|---|---:|---:|---|
| `@GET("items")` literal relative path | 1 | 1 | `support/jvm/android/retrofit/` |
| `@POST("/orders")` with wildcard `retrofit2.http.*` import | 1 | 1 | same folder |
| `@GET(API + V2 + "/checklists")` constant concatenation | 1 | 1 | same folder; class constants resolved |
| `@PUT(API + V2 + "/inspections/{id}")` placeholder path | 1 | 1 | same folder; request path `{}` and fact keeps `{id}` |
| `@HTTP(method = "DELETE", path = "/x", hasBody = true)` | 1 | 1 | same folder; explicit verb from `method` |
| `@GET` with `@Url String url` dynamic URL parameter | 1 | 0 | same folder; correctly unresolved, no guessed address |
| `@OPTIONS` method | 0 observed | 0 | same folder; `OPTIONS` is absent from the annotation map |
| `@DELETE`, `@PATCH`, `@HEAD` | 0 observed | 0 | rule declares them; not sampled |
| `Retrofit.Builder().baseUrl(...)`, `retrofit.create(Api.class)`, `Call.execute/enqueue` | 0 observed | 0 | not modeled; interface method already carries its address |

Retrofit total: 6 annotated methods, 5 `http` facts, 5 `REQUESTS` links, 5
request endpoint nodes; 1 dynamic `@Url` method unresolved; 0 wrong. The
Retrofit example index has 6 kind-7 nodes because its JAX-RS `Jaxish` lookalike
emits its own `IMPLEMENTS` endpoint (1 link), which is not a Retrofit form.

### OkHttp forms and coverage (0 observed)

No OkHttp library type, rule or example exists; no `support/jvm/web/okhttp/`
folder exists. Every form below has observed frequency 0 in the available
samples, so real-project frequency is unknown, not a measured zero.

| Form | Frequency | Found | Current support folder / coverage |
|---|---:|---:|---|
| `new OkHttpClient()` or `new OkHttpClient.Builder()...build()` | 0 | 0 | none; needs new `support/jvm/web/okhttp/` |
| `new Request.Builder().url("https://...").get()/post(RequestBody)...build()` | 0 | 0 | none; same folder |
| Synchronous `client.newCall(request).execute()` | 0 | 0 | none; same folder |
| Asynchronous `client.newCall(request).enqueue(Callback)` | 0 | 0 | none; same folder |
| `HttpUrl.parse` / `HttpUrl.Builder`, `newBuilder`, interceptors, authenticators | 0 | 0 | none; address/auxiliary forms not modeled |

### Apache HttpClient forms and coverage (0 observed)

No Apache HttpClient library type, rule, folder or example exists. The main
quarkus hit imports `EntityUtils` only; the 8 test-file hits use `HttpStatus`
and cookie helpers, not a request execution.

| Form | Frequency | Found | Current support folder / coverage |
|---|---:|---:|---|
| 4.x `HttpClients.createDefault()` / `HttpClients.custom().build()` with `CloseableHttpClient` | 0 | 0 | none; needs new `support/jvm/web/apache-httpclient/` |
| 4.x `HttpGet`/`HttpPost`/`HttpPut`/`HttpDelete`/`HttpPatch`/`HttpHead`/`HttpOptions` + `client.execute(request)` | 0 | 0 | none; same folder |
| `execute(HttpHost, HttpRequest)`, `RequestConfig`, connection manager, interceptors | 0 | 0 | none; same folder |
| 5.x `org.apache.hc.client5.http.impl.classic.HttpClients` + `CloseableHttpClient` + `ClassicHttpRequest` | 0 | 0 | none; same folder |
| Async `HttpAsyncClients...execute(..., FutureCallback)` and fluent `Request.Get(url).execute()` | 0 | 0 | none; same folder |

### RestTemplate forms and coverage

Current support: no `support/` folder. The shared value follower
(`rules/needs/http.json`, types/verbs/`rest` map, and `src/systems/values/`)
recognizes `RestTemplate` and emits `REQUESTS` links and open request endpoints;
it does not emit an `http` fact for RestTemplate calls.

| Form | Frequency | Found | Current support folder / coverage |
|---|---:|---:|---|
| `RestTemplate rt = new RestTemplate()` field initializer | 1 | 1 | shared value follower; calls on `rt` typed |
| Constructor-injected `private final RestTemplate` field | 1 | 1 | shared value follower; field type is known |
| Uninitialized `RestTemplate` fields | 2 | 2 | shared value follower; declared type is known |
| `getForObject` literal path | 1 | 1 | shared value follower (`GET /items`) |
| `getForObject` static-final constant + placeholder (`BASE + "/orders/" + id`) | 1 | 1 | shared value follower (`GET /api/v1/orders/{id}`) |
| `getForObject` environment prefix + literal (`System.getenv("JAVA_API") + "/orders"`) | 1 | 1 | shared value follower (`GET /orders`; one `base = ${JAVA_API}` fact) |
| `getForObject` parameter path through a helper | 1 site + caller | 1 | link attributed to literal caller `useFetch` (`GET /orders`); helper itself has no link |
| `exchange` URL from `StringBuilder` (literal appends) | 3 | 3 links | 2 full paths; `appendIf` keeps only `/items/longer/path`, missing true branch `/items/a` |
| `exchange` URL from `String.format` / `URI.create` | 2 | 2 | `GET`/`PUT` paths with placeholders (`/x/{}/y`, `/assessment/{}/complete`) |
| `exchange` URL from `UriComponentsBuilder...toUriString()` | 1 | 1 | `GET /types`; query parameter ignored |
| `exchange` helper URL + literal `HttpMethod` (`report` -> `call`) | 1 | 1 | link attributed to caller `report` (`POST /reports/visit`) |
| `exchange` helper URL + method parameter (`reportMethod`/`reportPut` -> `callMethod`) | 1 site, 2 callers | 2 | `POST`/`PUT /reports/visit` links attributed to both callers |
| `exchange(whole, HttpMethod.GET, ...)` unknown address parameter | 1 | 0 | correctly unresolved; no guessed link |
| `getForEntity`, `postForObject`, `postForEntity`, `postForLocation`, `put`, `delete`, `patchForObject`, `headForHeaders`, `optionsForAllow`, `execute` with literal | 0 observed | 0 | declared in `rules/needs/http.json`; not sampled here |
| `new RestTemplateBuilder().rootUri(".../api").build()`, `exchange(RequestEntity, ...)`, custom `ClientHttpRequestFactory` | 0 observed | 0 | not modeled/partial; builder base path is not joined by current follower |

RestTemplate total from the 4 checked-in Java files: 13 call sites -> 13
`REQUESTS` links (9 in `VisitClient`, 2 in `Service`, 1 in `App`, 1 in
`OrderClient`); 1 unknown-address site unresolved; 1 conditional branch path
missing; 0 wrong addresses.

### Spring WebClient forms and coverage (0 observed)

Current support: no `support/` folder. The same shared value follower has a
`WebClient` type entry, a `webclient` kind and `WebClient.builder()` /
`WebClient.create()` base-URL handling plus a verb + `.uri(...)` chain. Those
code paths are present but have no checked-in or public sample occurrence; no
real-project frequency is claimed.

| Form | Frequency | Found | Current support folder / coverage |
|---|---:|---:|---|
| `WebClient.builder().baseUrl("...").build()` + `.get()/.post()/... .uri("...")` | 0 | 0 | no support folder; code path in shared value follower |
| `WebClient.create("http://base")` + verb + `.uri("...")` | 0 | 0 | same shared value follower |
| Injected `WebClient` field or `WebClient.Builder` field used to build the client | 0 | 0 | missing for `WebClient.Builder` fields: a builder field gives no link, and a `WebClient` field built with `baseUrl` keeps only the `.uri` path |
| `.uri(uriBuilder -> uriBuilder.path("...").build())` lambda | 0 | 0 | missing; no lambda URI handling |
| `defaultUriBuilderFactory`, dynamic/parameter `.uri(value)` | 0 | 0 | unresolved by design when value is unknown |
| Vert.x `io.vertx...WebClient` | 2 files, 2 calls (not Spring) | 0 | different client; out of Spring WebClient count |

## Ranked gaps

Ranked by observed missing addresses first; the remaining rows have frequency
0 in the available samples and are ordered by boundedness and likely value, not
by a measured real-project frequency. New support folders follow the existing
JVM type layout (`support/jvm/web/...` for non-family web libraries,
`support/jvm/spring/...` for Spring).

| Rank | Missing form | Frequency | Current support folder | First bounded task candidate | Proof sketch |
|---:|---|---:|---|---|---|
| 1 | RestTemplate conditional `StringBuilder` append branches keep only one path (`appendIf` emits `/items/longer/path`, missing `/items/a`) | 1 missing branch | no support folder; shared value follower `src/systems/values/` + `rules/needs/http.json` | Preserve all literal branch alternatives appended to a URL string; folders `src/systems/values/`, `examples/calls-values/` (and write its expected graph with the tool) | `new StringBuilder(host + "/items")` with `if (flag) append("/a"); else append("/longer/path"); exchange(...)` -> two requests `GET /items/a` and `GET /items/longer/path`; the 40 same-text `if` conditions still give one `GET /many/conditions`; appending a dynamic value adds no guessed path; existing 13 RestTemplate links stay, except the repaired `appendIf` gains `/items/a`. |
| 2 | Retrofit `@OPTIONS` annotation (and unsampled `@DELETE`/`@PATCH`/`@HEAD` remain rule-declared) | 0 observed | `support/jvm/android/retrofit/` | Add `OPTIONS: {verb: OPTIONS}` to the annotation map and the path join in `support/jvm/android/retrofit/rules.yaml`; update `support/jvm/android/retrofit/example/` and its expected graph | Input `@OPTIONS("/stats") Call<String> stats();` -> `fact API.stats http = OPTIONS /stats` and `API.stats -REQUESTS-> http:OPTIONS:/stats`; a JAX-RS `@OPTIONS @Path("/server")` lookalike is not picked up by the Retrofit rule; existing 6 Retrofit methods keep 5 found + 1 dynamic unresolved. |
| 3 | Spring WebClient lambda URI builder `.uri(uriBuilder -> uriBuilder.path("/items").build())` | 0 observed | no support folder; shared value follower `src/systems/values/` | Follow a single-expression lambda passed to `.uri(...)` when it has literal `.path("...")`; folders `src/systems/values/`, new `support/jvm/spring/webclient/example/` for the example | `WebClient.create("http://svc").get().uri(u -> u.path("/items").build()).retrieve()` -> `GET /items`; `WebClient.builder().baseUrl("http://svc/api").build().get().uri("/items")` stays `GET /api/items`; `uri(dynamic)` and a non-WebClient lambda give nothing; no existing WebClient sample changes (0 observed). |
| 4 | RestTemplate builder base path and `RequestEntity` exchange (`new RestTemplateBuilder().rootUri("http://svc/api").build()`, `exchange(RequestEntity, ...)`) | 0 observed | no support folder; shared value follower `src/systems/values/` | Join literal `rootUri` path into calls on the built `RestTemplate`, and read literal URL/method from `RequestEntity` in `exchange`; folders `src/systems/values/`, new `support/jvm/spring/resttemplate/example/` | `rootUri("http://svc/api").build()` with `getForObject("/items", ...)` -> `GET /api/items` (current output loses `/api`); `exchange(new RequestEntity<>(HttpMethod.POST, URI.create("http://svc/orders")), String.class)` -> `POST /orders`; dynamic root URL or request entity gives no guessed link; existing 13 RestTemplate links stay. |
| 5 | OkHttp literal client builder + `Request.Builder` + synchronous `execute()` | 0 observed (frequency unknown) | none; new `support/jvm/web/okhttp/` | Add minimal OkHttp support (`about.yaml`, `library.yaml`, `rules.yaml`, `example/`) and a shared HTTP value entry if the rule form cannot follow `Request` variables; only literal URL/method first, no interceptors | `OkHttpClient c = new OkHttpClient(); Request r = new Request.Builder().url("https://api.example/orders").get().build(); c.newCall(r).execute();` -> `caller -REQUESTS-> http:GET:/orders`; `.post(RequestBody)` yields `POST`; `.enqueue(cb)` keeps the same address; a project lookalike `Request.Builder` or `url(dynamic)` gives no link; Retrofit/MicroProfile/Feign outputs unchanged. |
| 6 | Apache HttpClient classic builder + `HttpGet` + `execute()` | 0 observed (frequency unknown) | none; new `support/jvm/web/apache-httpclient/` | Add minimal classic Apache HttpClient support (`about.yaml`, `library.yaml`, `rules.yaml`, `example/`), starting with 4.x `HttpClients.createDefault()` and `CloseableHttpClient.execute(new HttpGet/HttpPost("http://..."))`; 5.x/async later | `CloseableHttpClient c = HttpClients.createDefault(); c.execute(new HttpGet("https://api.example/orders"));` -> `caller -REQUESTS-> http:GET:/orders`; `new HttpPost(".../orders")` yields `POST`; `new HttpGet(dynamicUrl)` gives no link; an `EntityUtils`-only import or project `HttpGet` lookalike gives nothing; existing examples unchanged. |

### Notes

- OkHttp and Apache HttpClient have no local sample (0 observed), so their
  ranks 5 and 6 mean "not measured, bounded new-folder candidates", not rare
  real use. Measure one public repository using each before more than the
  first literal slice.
- RestTemplate and Spring WebClient are covered by the shared value follower,
  not by a `support/` folder; the ranked candidates for them are value-follower
  fixes plus examples in the intended Spring folders.
- `examples/together/versioned-base-url-join/expected/open.txt` still exists,
  although the current index emits both client requests for that example; it
  was left untouched because this check changes only this document.
