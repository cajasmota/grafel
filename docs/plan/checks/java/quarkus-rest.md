# Check on real projects: Quarkus Panache and REST depth

Checked 2026-12-31 against the public `quarkus-quickstarts` repository at commit `89a14d4`.
Source truth is counted with `git grep` and reading the sources; graph counts come from
`./grafel index` on the same checkout. A link is counted once per function, table and
direction (or per client method and request address). Generated REST Data Panache
endpoints have no user function body, so no function link is expected.

## Commands (every number)

```sh
. tools/env.sh
Q=<quarkus-quickstarts checkout>
OUT=<temporary output folder>
GRAFEL_METRICS=0 ./grafel index "$Q" "$OUT"
DB="$OUT/graph.db"

# Quarkus Panache declarations and Java Hibernate Panache links
git -C "$Q" grep -nE 'class [A-Za-z0-9_]+ extends Panache(Entity|EntityBase)|implements (Reactive)?PanacheRepository(Base)?' -- '*.java' | grep -v '/src/test/' | wc -l  # 21 declarations in 14 modules
sqlite3 "$DB" "select sum(l.kind=14), sum(l.kind=15), count(*) from link l join node s on s.id=l.src join node d on d.id=l.dst join file f on f.node=s.file where l.kind in (14,15) and s.kind=4 and d.kind=9 and (f.path like 'context-propagation-quickstart/%' or f.path like 'getting-started-dev-services/%' or f.path like 'hibernate-orm-panache-quickstart/%' or f.path like 'hibernate-reactive-panache-quickstart/%' or f.path like 'hibernate-search-orm-elasticsearch-quickstart/%' or f.path like 'kafka-panache-quickstart/%' or f.path like 'kafka-panache-reactive-quickstart/%' or f.path like 'optaplanner-quickstart/%' or f.path like 'quartz-quickstart/%' or f.path like 'security-jpa-quickstart/%' or f.path like 'security-jpa-reactive-quickstart/%' or f.path like 'security-webauthn-quickstart/%' or f.path like 'security-webauthn-reactive-quickstart/%');"  # 31 reads, 31 writes, 62 links

# MongoDB Panache collections and links
sqlite3 "$DB" "select count(*) from node where kind=9 and name like 'collection:%';"  # 0
sqlite3 "$DB" "select count(*) from link l join node s on s.id=l.src join node d on d.id=l.dst join file f on f.node=s.file where l.kind in (14,15) and s.kind=4 and d.kind=9 and (f.path like 'mongodb-panache-quickstart/src/main/%' or f.path like 'liquibase-mongodb-quickstart/src/main/%');"  # 0

# RESTEasy Reactive / Quarkus REST Java endpoints
sqlite3 "$DB" "select extra, count(*) from node where kind=7 group by extra order by extra;"  # jaxrs-endpoint 336
sqlite3 "$DB" "select substr(name,6,instr(substr(name,6),':')-1) verb, count(*) from node where kind=7 and extra='jaxrs-endpoint' group by verb order by verb;"  # DELETE 26, GET 209, POST 78, PUT 23
sqlite3 "$DB" "select count(distinct substr(f.path,1,instr(f.path,'/')-1)) from node n join file f on f.node=n.file where n.kind=7 and n.extra='jaxrs-endpoint';"  # 91 modules

# RESTEasy Reactive annotation forms (main Java only)
for a in RestQuery RestForm RestPath PartType RestSseElementType RestStreamElementType NoCache; do
  printf '%s ' "$a"; git -C "$Q" grep -nE "@$a([^A-Za-z]|$)" -- '*.java' | grep -v '/src/test/' | wc -l
done  # 23, 11, 8, 2, 2, 1, 1
git -C "$Q" grep -nE 'RestMulti' -- '*.java'  # 1 declaration, 1 use in amazon-s3-quickstart

# RESTEasy Reactive client methods and REQUESTS links
git -C "$Q" grep -lE '^[[:space:]]*@(GET|POST|PUT|DELETE|PATCH|HEAD|OPTIONS)([[:space:]]|$|\()' -- '*.java' | grep -v '/src/test/' | while read f; do grep -q '@RegisterRestClient' "$Q/$f" && echo "$f"; done | wc -l  # 9 client interfaces
sqlite3 "$DB" "select count(*) from link where kind=22;"  # 13 REQUESTS links

# REST Data Panache resources and generated endpoints
git -C "$Q" grep -nE 'PanacheEntityResource|PanacheRepositoryResource|@ResourceProperties|@MethodProperties' -- '*.java' | grep -v '/src/test/' | wc -l  # 19 lines
sqlite3 "$DB" "select count(*) from node n join file f on f.node=n.file where n.kind=7 and (f.path like 'hibernate-orm-rest-data-panache-quickstart/%' or f.path like 'optaplanner-quickstart/%');"  # 3 ordinary JAX-RS endpoints; 0 generated

# Kotlin is not read at all
sqlite3 "$DB" "select count(*) from file where path like '%.kt';"  # 0 (4 .kt files reported unsupported)
```

Counted by reading: the panache declarations and operations, the per-module and client
method counts, the 4 classic client methods, 5 generated REST Data resources and their
29 endpoints, the 5 Kotlin REST endpoints and 6 Kotlin Panache links, and the 3 REST
client interfaces without any `@Path`.

## Counts

| Area / form | Frequency (source truth) | Found | Missing | Wrong | Current support folder |
|---|---:|---:|---:|---:|---|
| Hibernate ORM/Reactive Panache entities and repositories: `extends PanacheEntity`/`PanacheEntityBase`; static `listAll`/`findById`/`find`/`count`/`deleteAll`/`deleteById`; unqualified `list`/`find`; `implements PanacheRepository*` with `listAll`/`findById`/`persist`/`delete`; instance `persist()`/`delete()` | 16 entities + 5 repositories in 14 modules; 13 repository call sites | 62 links (31 R/31 W) across 13 modules | 0 | 0 | `support/jvm/quarkus/panache/` (`rules.yaml`, `library.yaml`) |
| Panache method references and reactive lambdas: `fruit::persist`, `price::persist`, `() -> Entity.deleteById(id)`, `Panache.withTransaction` | included in the 62 Hibernate links | included in the 62 links | 0 | 0 | `support/jvm/quarkus/panache/` |
| MongoDB Panache entities/repositories: `PanacheMongoEntity`, `PanacheMongoRepository`, `@MongoEntity(collection=...)` | 2 modules; 2 collections; 3 `MAPS_TO`; 23 links (12 R/11 W) in 19 functions | 0 collections; 0 mappings; 0 links | 2 collections; 3 mappings; 23 links | 0 | `support/jvm/quarkus/panache/` has Hibernate packages only |
| RESTEasy Reactive / Quarkus REST server endpoints: class `@Path` + `@GET`/`@POST`/`@PUT`/`@DELETE` | 336 endpoints in 139 Java files, 91 modules (GET 209, POST 78, DELETE 26, PUT 23) | 336 | 0 | 0 | `support/jvm/jakarta/rest/` (`rules.yaml`) |
| RESTEasy Reactive parameter binding: `@RestQuery` 23 (13 modules), `@RestForm` 11 (5), `@RestPath` 8 (2), `@PartType` 2 (1) | 44 annotations | 0 expected graph items; parent endpoints are found | 0 | 0 | `support/jvm/jakarta/rest/` is annotation-agnostic; parameters are not a graph normal form |
| RESTEasy Reactive reactive/SSE response forms: `@RestSseElementType` 2, `@RestStreamElementType` 1, `RestMulti` 1, `Uni`/`Multi` returns | 4 explicit annotations/types | parent endpoints are found; no response node exists | 0 | 0 | `support/jvm/jakarta/rest/`; response type is not a graph normal form |
| RESTEasy Reactive client methods: `@RegisterRestClient` + `@RestClient`, `@RestQuery`, `Uni` returns | 12 methods in 7 interfaces, 5 modules; classic RESTEasy client adds 4 methods (all found) | 9 reactive + 4 classic = 13 `REQUESTS` links | 3 reactive (`stork`, `stork-dns`, `stork-kubernetes`, all methods without any `@Path`) | 0 | `support/jvm/microprofile/rest-client/` (`rules.yaml`) |
| REST Data Panache generated resources: `PanacheEntityResource`, `PanacheRepositoryResource`, `@ResourceProperties`, `@MethodProperties` | 5 resources in 2 modules; 29 generated endpoints (5 + 6 + 6 + 6 + 6) | 0 endpoints; 0 function links expected | 5 resources; 29 endpoint nodes | 0 | none; `support/jvm/quarkus/panache/` covers entity/repository calls, not generated resources |
| Kotlin Panache/RESTEasy resource: `PanacheEntity` + `RestPath` in `.kt` | 2 `.kt` files; 5 endpoints; 6 Panache links (4 R/2 W) | 0 | 5 endpoints; 6 links | 0 | no Kotlin extractor; `.kt` files are reported unsupported |

### Notes by area

- **Hibernate Panache explicit calls are covered.** All 62 read/write links (31 R/31 W) in
  13 modules match their source functions, tables and directions. This includes the
  ORM and reactive entities, plain JPA entities used through Panache repositories
  (`optaplanner`), `Panache.withTransaction` callbacks and method references
  (`hibernate-reactive-panache`, `kafka-panache-reactive`), static `find`/`list` inside
  entities (`security-webauthn*`), and `deleteAll` (`security-jpa`). The 21 declarations
  live in 14 modules; `hibernate-orm-rest-data-panache` has declarations only and its
  generated REST endpoints are the missing REST Data Panache row.
- **RESTEasy Reactive server endpoints are covered by JAX-RS.** All 336 Java endpoints
  are found with their functions; parameter annotations (`@RestQuery`, `@RestForm`,
  `@RestPath`, `@PartType`) and reactive/SSE annotations do not change endpoint identity
  and need no separate graph form. The remaining client gap is only the missing default
  root path when a `@RegisterRestClient` interface has neither class nor method `@Path`.
- **REST Data Panache forms and frequencies.**
  - `@ResourceProperties(path="my-people")` + `@MethodProperties(path="all")` on
    `list` + `@MethodProperties(exposed=false)` on `delete`, extending
    `PanacheEntityResource<Person, Long>`: 1 resource, 5 endpoints (`DELETE` omitted).
  - `@ResourceProperties(path="lessons"|"rooms"|"timeslots")` extending
    `PanacheRepositoryResource<...>`: 3 resources, 6 endpoints each (18).
  - No `@ResourceProperties`, interface `PeopleResource` extending
    `PanacheRepositoryResource<...>`: 1 resource, default path `people`, 6 endpoints.
  - Total: 5 resources, 29 endpoints, 2 modules, 0 found, 29 missing, 0 wrong.
- **MongoDB Panache forms.** Two modules (`mongodb-panache-quickstart`,
  `liquibase-mongodb-quickstart`), two explicit `@MongoEntity(collection="ThePerson")`
  mappings plus default collection `Fruit` (3 `MAPS_TO`), 23 links (12 R/11 W) in 19
  functions across entity and repository static/instance calls.
- **Kotlin is open but not a small support-table task.** `.kt` files are not read:
  `hibernate-orm-panache-kotlin-quickstart` loses 5 endpoints and 6 Panache links
  (4 reads, 2 writes). This needs a Kotlin extractor, so it is not in the ranked small
  candidates below.

## Ranked gaps

Gaps 1 and 2 restate candidates already proposed in `docs/plan/checks/java/open.md`
(T1023); this check adds RESTEasy Reactive client gap 3.

### 1. Quarkus REST Data Panache generated endpoints (highest)

- **Missing form:** interfaces extending `PanacheEntityResource` or
  `PanacheRepositoryResource`, with `@ResourceProperties` path and
  `@MethodProperties` path/exposed overrides.
- **Frequency:** 5 resources in 2 modules; 29 endpoint nodes missing (0 found,
  0 wrong); no user function links expected.
- **Current support:** none. `support/jvm/quarkus/panache/` covers entity/repository
  table links but not generated REST resources.
- **First bounded task candidate:** add `support/jvm/quarkus/rest-data-panache/` with
  `about.yaml`, `rules.yaml`, `library.yaml` and `example/`. Emit six CRUD endpoints
  (GET resource, GET resource/count, GET resource/{id}, POST resource, PUT
  resource/{id}, DELETE resource/{id}) with no function link. Path comes from
  `@ResourceProperties(path=...)`, else interface name without `Resource` with first
  letter lowered; `@MethodProperties(path=...)` overrides list path;
  `@MethodProperties(exposed=false)` removes only that operation. Unknown interfaces
  emit nothing.
- **Proof sketch:** add one `PanacheEntityResource` example with `path="my-people"`,
  list `path="all"`, delete `exposed=false` (5 endpoints), and one
  `PanacheRepositoryResource` example with `path="lessons"` (6 endpoints); add a plain
  interface negative case. Example fails before the rule and passes after. On
  `quarkus-quickstarts`, the graph gains 5 resources / 29 endpoints and keeps the 336
  ordinary JAX-RS endpoints and existing Panache links unchanged.

### 2. MongoDB Panache collections and read/write links

- **Missing form:** `@MongoEntity(collection=...)` on `PanacheMongoEntity` entities,
  default collection from the class name, and `PanacheMongoRepository` entity/repository
  calls (`listAll`, `findById`, `persist`, `update`, `delete`, `deleteAll`).
- **Frequency:** 2 modules, 2 collections, 3 `MAPS_TO`, 23 links (12 R/11 W) in 19
  functions; 0 found, 23 missing, 3 mappings missing, 0 wrong.
- **Current support:** `support/jvm/quarkus/panache/` has only Hibernate ORM/Reactive
  packages and rules.
- **First bounded task candidate:** extend `support/jvm/quarkus/panache/` (add
  `io.quarkus.mongodb.panache` and `io.quarkus.mongodb.panache.common` to `about.yaml`,
  add rules/library/example). Map explicit collection with `MAPS_TO` to shared
  `collection:<name>`; default collection is the entity class name; emit `READS`/`WRITES`
  on collection for static entity and repository calls. Plain classes and unknown entity
  types emit nothing.
- **Proof sketch:** add `@MongoEntity(collection="ThePerson") class Person extends
  PanacheMongoEntity` with static/instance calls and a matching repository, plus a
  `Fruit extends PanacheMongoEntity` default collection and a plain class negative case.
  Example fails before the rule and passes after. On `quarkus-quickstarts`, the graph
  gains 2 `collection:*` nodes, 3 `MAPS_TO` links and 23 read/write links; Hibernate
  Panache links stay unchanged.

### 3. RESTEasy Reactive client methods without `@Path` default to root

- **Missing form:** a `@RegisterRestClient` interface method with `@GET` (or another
  HTTP verb) but no class-level or method-level `@Path`; the request address defaults
  to `/`.
- **Frequency:** 3 client interfaces/methods in 3 modules (`stork`, `stork-dns`,
  `stork-kubernetes`); 0 found, 3 missing `REQUESTS` links, 0 wrong. The other 9
  reactive client methods and 4 classic RESTEasy client methods are found.
- **Current support:** `support/jvm/microprofile/rest-client/rules.yaml` requires path
  parts; with no `@Path` it emits no request fact/link.
- **First bounded task candidate:** update the `jaxrs-client` rule (and `example/`) so
  a missing path part contributes nothing and an empty joined path becomes `/`; emit
  `MyService.get -REQUESTS-> http:GET:/`. Keep class-only, method-only and both-paths
  joins unchanged; non-client interfaces still emit nothing.
- **Proof sketch:** add examples for no class/method `@Path`, class `@Path` only,
  method `@Path` only, and a non-client `@GET` negative. Example fails before the rule
  and passes after. On `quarkus-quickstarts`, the graph gains the 3 stork `REQUESTS`
  links, keeps the 13 existing client `REQUESTS` links, and leaves the 336 server
  endpoints unchanged.
