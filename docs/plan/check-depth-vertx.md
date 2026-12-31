# Vert.x depth check

Checked 2026-12-31 on the public repository `quarkus-quickstarts`, main Java
sources only (`src/main/java`; tests excluded). This is the only local corpus with
Vert.x use. Counts come from source and from a fresh `./grafel index`; no private
repository names or paths are used.

## Commands (every number)

```sh
. tools/env.sh
Q=<a local checkout of public quarkus-quickstarts>
T=<temporary directory>
GRAFEL_METRICS=0 ./grafel index "$Q" "$T/quarkus"
DB="$T/quarkus/graph.db"

# @Route handlers: 9 @Route annotations and 1 @RouteBase annotation
grep -RInE '@Route\(' --include='*.java' "$Q" | grep '/src/main/' | wc -l
grep -RInE '@RouteBase\(' --include='*.java' "$Q" | grep '/src/main/' | wc -l

# Programmatic web router: 2 route registrations
grep -RInE 'router\.(get|post|put|delete|patch|route|routeWithRegex|getWithRegex|postWithRegex)\(' \
  --include='*.java' "$Q" | grep '/src/main/'

# Event bus: 1 @ConsumeEvent, 1 request, 1 publish, 1 SockJS bridge address
for pat in '@ConsumeEvent' 'request\(' '\.publish\(' 'setAddress\('; do
  grep -RInE "$pat" --include='*.java' "$Q/vertx-quickstart/src/main/java" | wc -l
done

# Reactive SQL clients: 13 query, 8 preparedQuery, 21 execute calls
for pat in '\.query\(' '\.preparedQuery\(' '\.execute\('; do
  grep -RInE "$pat" --include='*.java' "$Q" | grep '/src/main/' \
    | grep -E 'getting-started-reactive-crud|vertx-quickstart' | wc -l
done

# Service proxies: 0 exact annotations, builders or service imports
grep -RInE '@ProxyGen|@VertxGen|ServiceBinder|ProxyBuilder|import io\.vertx\.serviceproxy\.' \
  --include='*.java' "$Q" | grep '/src/main/' | wc -l

# Current graph
sqlite3 "$DB" "select count(*) from node where kind=7 and extra='quarkus-reactive-route';"
sqlite3 "$DB" "select count(*) from link l join node d on d.id=l.dst where l.kind=4 and d.kind=7 and d.extra='quarkus-reactive-route';"
sqlite3 "$DB" "select count(*) from node where kind=7 and (name like '%my-route%' or name like '%eventbus%');"
sqlite3 "$DB" "select count(*) from node where kind=8 and name in ('greetings','ticks');"
sqlite3 "$DB" "select count(*) from link l join node d on d.id=l.dst where d.kind=8 and d.name in ('greetings','ticks');"
sqlite3 "$DB" "select l.kind,count(*) from link l join node s on s.id=l.src join node d on d.id=l.dst join file f on f.node=s.file where l.kind in (14,15) and d.kind=9 and d.name='fruits' and (f.path like 'getting-started-reactive-crud/%' or f.path like 'vertx-quickstart/%') group by l.kind order by l.kind;"
```

Counted by reading, without a command: file and module counts, verb and SQL forms; measure again before use.

The graph commands return `8`, `8`, `0`, `0`, `0` and `15|8`. The last line
means 8 `WRITES` links (kind 15) to `fruits` and 0 `READS` links (kind 14).

## Counts

| Area | Real forms observed (frequency) | Current support folder | Current coverage |
|---|---|---|---|
| Vert.x web router | 2 programmatic registrations in 2 files, 1 module: `router.get(path).handler(lambda)` x1; `router.route(path).subRouter(bridge)` x1 | none (`support/jvm/vertx/web/` does not exist; `rules/needs/offers.json` has no Vert.x entry) | 0 endpoints found; missing `GET /my-route`; `/eventbus/*` is a subrouter mount, not a direct endpoint |
| `@Route` handlers | 9 `@Route` methods in 3 files, 3 modules + 1 `@RouteBase`: GET x5, POST, PUT, DELETE; static-import enum x6, `Route.HttpMethod.GET` x2; 1 `FAILURE` route without a verb | `support/jvm/quarkus/reactive-routes/` (`about.yaml`, `rules.yaml`, `example/`) | 8/8 verb endpoints found with 8 `IMPLEMENTS` links; 1 `FAILURE` route skipped as designed; 0 missing, 0 wrong |
| Vert.x event bus | 4 sites in 3 files, 1 module: `@ConsumeEvent("greetings")` x1; `bus.<String>request("greetings", name)` x1; `vertx.eventBus().publish("ticks", ...)` x1; `PermittedOptions().setAddress("ticks")` bridge x1 | none (`support/jvm/vertx/event-bus/` does not exist) | 0 message nodes and 0 links for `greetings`/`ticks`; 3 core links missing; bridge direction not counted yet |
| Reactive SQL clients | 21 SQL call sites in 5 files, 2 modules: `Pool.query` x13 (SELECT x2, DROP/CREATE x4, INSERT x7) and `Pool.preparedQuery` x8 (SELECT x2, INSERT x2, UPDATE x2, DELETE x2); 17 write statements, 4 read statements | none (`support/jvm/vertx/sql-client/` does not exist); generic Java literal-SQL rule gives writes only | 8 function/table `WRITES` links to `fruits` found; 4 function/table `READS` links missing (`findAll`/`findById` in both modules); 0 wrong; 12 true function/table/direction links expected |
| Vert.x service proxies | 0 exact forms in main Java (`@ProxyGen`, `@VertxGen`, `ServiceBinder`, `ProxyBuilder`, `io.vertx.*.service.*` imports all absent) | none (`support/jvm/vertx/service-proxy/` does not exist) | 0 links expected from this corpus; current coverage is not applicable |

### Detail

**`@Route` handlers.** Covered forms are `@RouteBase(path = "/fruits")` plus
`@Route(methods = GET|POST|PUT|DELETE, path = "/"|"/:id"|"/*")`, with verbs as
static enum imports or as `Route.HttpMethod.GET`. The graph has endpoints
`GET /vertx/hello`, `GET /`, `GET /hello`, and the five `/fruits` endpoints;
`GET /fruits`, `GET /fruits/:id`, `POST /fruits`, `PUT /fruits/:id` and
`DELETE /fruits/:id` match source address, verb, method and line. The
`GET /vertx/hello` address overlaps a JAX-RS endpoint in another file; both
definitions are kept. `@Route(path = "/*", type = FAILURE)` is not an HTTP
endpoint and is correctly left without a guessed verb.

**Reactive SQL clients.** The two modules are
`getting-started-reactive-crud` and `vertx-quickstart`; both use
`io.vertx.mutiny.sqlclient.Pool`. Each has `Fruit.findAll`/`Fruit.findById`
(2 reads) and `Fruit.save`/`update`/`delete` plus `initdb` (4 write
functions), so the true function/table/direction count is 4 `READS` + 8
`WRITES` = 12. The existing generic Java literal-SQL rule already finds all 8
`WRITES`, but it does not recognise `Pool.query`/`Pool.preparedQuery` as read
sources, so the 4 `READS` links are missing. Dynamic SQL variables give no table.
A declared non-Vert.x `Pool` is still linked by the generic rule, so the sketch must use an undeclared lookalike.

**Event bus and web router.** `vertx-quickstart` has the only event bus use:
`greetings` is consumed by `GreetingService.hello` and requested through
`EventBus`; `ticks` is published through `vertx.eventBus()` and exposed through
a SockJS bridge. The router use is programmatic: `router.get("/my-route").handler(...)`
and `router.route("/eventbus/*").subRouter(...)`. No support folder or graph
message/endpoint currently covers either form; the only endpoint-looking address
is the already-covered `@Route` `/vertx/hello`.

**Service proxies.** The corpus has no service-proxy use. The identifier
`flightServiceProxy` in `software-transactional-memory-quickstart` is a plain
local field name, not a Vert.x proxy (no proxy annotation, builder or service
import), so it is not counted.

## Ranked gaps

Covered, not ranked: **Vert.x `@Route` handlers** have no gap in this corpus.
`support/jvm/quarkus/reactive-routes/` covers all 8 verb endpoints and the
`FAILURE` edge case; no task is proposed.

### 1. Reactive SQL clients: add explicit `Pool` read/write rules

**Gap.** 21 call sites in 2 modules, 4 missing `READS` links; writes exist only
through the generic literal-SQL fallback. Highest real-use frequency.

**First bounded task candidate.** Add `support/jvm/vertx/sql-client/`
(`about.yaml`, `library.yaml`, `rules.yaml`, `example/`) for
`io.vertx.mutiny.sqlclient.Pool` and `io.vertx.sqlclient.Pool`: link
`query`/`preparedQuery` argument 0 tables with `READS` and `WRITES` using the
existing SQL table reader; no guessed table for a non-literal SQL argument.

**Proof sketch.** Example input has `client.query("SELECT ...")`,
`client.preparedQuery("INSERT ...").execute(Tuple.of(x))`,
`client.query(sqlVariable)`, and an undeclared lookalike `FakePool.query("SELECT ...")`.
Expected: `findAll -READS-> fruits`, `save -WRITES-> fruits`; the variable and
lookalike emit nothing. Re-index `quarkus-quickstarts`: reads go from 0 to 4,
writes stay 8, wrong links stay 0.

### 2. Event bus: add `@ConsumeEvent` and `EventBus` core forms

**Gap.** 4 observed sites in 1 module; 0 message nodes/links. Three core forms
are missing (`@ConsumeEvent`, `EventBus.request`, `EventBus.publish`); the
SockJS bridge address is a fourth observed form whose link direction should be
checked separately, not guessed.

**First bounded task candidate.** Add `support/jvm/vertx/event-bus/`
(`about.yaml`, `library.yaml`, `rules.yaml`, `example/`) for
`io.quarkus.vertx.ConsumeEvent` on methods and
`io.vertx.mutiny.core.eventbus.EventBus` /
`io.vertx.core.eventbus.EventBus` calls `request`/`send` and `publish` with a
literal or known address. Leave `SockJSBridgeOptions` out of this first task.

**Proof sketch.** Example input has `@ConsumeEvent("greetings") hello`,
`bus.<String>request("greetings", name)`, `vertx.eventBus().publish("ticks", n)`,
a dynamic address, and a lookalike non-Vert.x `EventBus`/`@ConsumeEvent`.
Expected: `GreetingService.hello -SUBSCRIBES_TO-> greetings`,
`VertxResource.hello -SENDS_TO-> greetings`,
`SockJsExample.init -PUBLISHES_TO-> ticks`; dynamic and lookalike emit nothing.
Re-index `quarkus-quickstarts`: 2 message nodes and 3 links, 0 wrong; the one
SockJS bridge site remains explicitly open.

### 3. Programmatic web router: cover `Router.get(path).handler(...)`

**Gap.** 2 observed registrations in 2 files in 1 module; 0 endpoints found. The direct
`GET /my-route` endpoint is missing; `router.route("/eventbus/*").subRouter(...)`
is a mount and is kept outside the first task.

**First bounded task candidate.** Add `support/jvm/vertx/web/`
(`about.yaml`, `example/`) and a Vert.x entry in `rules/needs/offers.json` for
`io.vertx.ext.web.Router` route methods whose path is argument 0 and whose
handler is chained with `.handler(...)`. Only `get`/`post`/`put`/`delete`/
`patch(path).handler(...)` are in scope; a chained mount or `subRouter` remains
uncovered. If the offers format cannot express the chained handler, add that
one word to the offers format and describe it in `docs/formats.md` rather than
special-casing Java.

**Proof sketch.** Example input has
`router.get("/my-route").handler(rc -> ...)`, a route with a dynamic path, and
a lookalike `Cache.get("/not-a-route", ...)`. Expected:
`http:GET:/my-route` with an `IMPLEMENTS` link from its handler; dynamic path and
lookalike emit no endpoint. Re-index `quarkus-quickstarts`: the 1 missing direct
endpoint becomes found, wrong links stay 0, and the SockJS subrouter mount stays
open.

### 4. Service proxies: defer until a real use is found

**Gap.** 0 real forms in this corpus; current coverage is unmeasured because
there is nothing to measure. Adding proxy rules now would be an unused rule.

**First bounded task candidate.** Not an implementation task yet. First find
one public repository with real Vert.x service-proxy code, count its exact
forms (proxy annotation/builder, generated-proxy references and registrations),
then add one `support/jvm/vertx/service-proxy/` example with only those forms.
Do not name forms from memory.

**Proof sketch (for that follow-up check).** The example must contain one real
proxy interface and one caller/lookup, plus a similarly named plain interface
that must not be treated as a proxy. Proof: the expected graph contains the one
observed link for the real proxy and no link for the plain lookalike; source
counts in the chosen repository are recorded with the same commands used here.
