# Check on real projects: Spring and Quarkus

Checked 2026-12-28. Projects read (both present): `~/Developer/grafel-work/corpora/spring-petclinic`
and `~/Developer/grafel-work/corpora/quarkus-quickstarts`. "True" is read from source (`git grep` plus reading), never from grafel. Counting rule for table reads/writes: one link per main-code function, table and direction, for a JPA/Hibernate/Panache/Jakarta Data/Spring Data operation written in that function (helpers and method references count; a `@Query` declaration counts; its callers not; not generated REST Data methods, SQL scripts, or tests). Wrong = wrong address, table, function, or direction; what is in the graph but not in the source (three open request nodes, the table `quarkus`) is named in the text and not counted there.

## Commands (every number)

```sh
. tools/env.sh
T=/private/var/folders/6f/1pcqcm250bg1zc4w6yx1x5fm0000gn/T/opencode/t975
GRAFEL_METRICS=0 ./grafel index ~/Developer/grafel-work/corpora/spring-petclinic $T/petclinic
GRAFEL_METRICS=0 ./grafel index ~/Developer/grafel-work/corpora/quarkus-quickstarts $T/quarkus
P=~/Developer/grafel-work/corpora/spring-petclinic; Q=~/Developer/grafel-work/corpora/quarkus-quickstarts
git -C $P grep -nE '@(RequestMapping|GetMapping|PostMapping|PutMapping|DeleteMapping|PatchMapping)\b' -- '*.java' | wc -l  # 17 endpoints
git -C $P grep -nE '^@Entity|@JoinTable' -- '*.java' | wc -l  # 7 tables
git -C $P grep -nE '\.(findById|findByLastNameStartingWith|findPetTypes|findAll|save|saveAndFlush)\(|@Query' -- 'src/main/java/*.java' | wc -l  # 16 R/W sites
sqlite3 $T/petclinic/graph.db "select kind,count(*) from node where kind in (7,9) group by kind;"  # 7:17, 9:7
sqlite3 $T/petclinic/graph.db "select l.kind,count(*) from link l join node s on s.id=l.src join node d on d.id=l.dst join file f on f.node=s.file where d.kind=9 and l.kind in (14,15) and s.kind=4 and f.path like 'src/main/java/%' group by l.kind;"  # 14:9, 15:5
git -C $Q grep -nE '@(GET|POST|PUT|DELETE|PATCH|HEAD|OPTIONS)\s*(\(|$)' -- '*.java' | wc -l  # 352 minus 16 client-interface methods = 336 JAX-RS
git -C $Q grep -nE '@(RequestMapping|GetMapping|PostMapping|PutMapping|DeleteMapping|PatchMapping)' -- '*.java' | wc -l  # 2 Spring methods (+1 class prefix)
git -C $Q grep -nE '@Route\(' -- '*.java' | wc -l  # 9 Vert.x routes
git -C $Q grep -nE '^@Entity' -- '*.java' | wc -l  # 30 classes, 15 distinct table names
git -C $Q grep -nE '@Scheduled' -- '*.java' | wc -l  # 8 schedules
git -C $Q grep -nE '@(Incoming|Outgoing|Channel)' -- '*.java' | wc -l  # 34 message links
sqlite3 $T/quarkus/graph.db "select kind,count(*) from node where kind in (7,9) group by kind;"  # 7:341, 9:30
sqlite3 $T/quarkus/graph.db "select count(*) from node where kind=9 and extra in ('jpa-table','jpa-entity-table');"  # 14 JPA nodes
sqlite3 $T/quarkus/graph.db "select l.kind,count(*) from link l join node s on s.id=l.src join node d on d.id=l.dst where l.kind in (14,15) and s.kind=4 and d.kind=9 and d.extra in ('jpa-table','jpa-entity-table') group by l.kind;"  # 14:5, 15:6
sqlite3 $T/quarkus/graph.db "select kind,count(*) from link where kind in (7,8) group by kind;"  # 7:8, 8:26
for d in $Q/*/; do printf '%s %s %s\n' "$(git -C $Q ls-files -- "${d#$Q}*.java" | wc -l | tr -d ' ')" "$(git -C $Q ls-files -- "${d#$Q}*.java" | tr '\n' '\0' | xargs -0 wc -l 2>/dev/null | tail -1 | awk '{print $1}')" "${d#$Q}"; done | sort -k1,1nr -k2,2nr | head -10
```

Counted by reading, without a command: the 338 endpoints and 6 schedules that were found, the 110 true and 99 missing table links, the 8 wrong message links. Measure them again before they are used as a target.

## spring-petclinic

| Item | True | Found | Missing | Wrong |
|---|---:|---:|---:|---:|
| Endpoints with function | 17 | 17 | 0 | 0 |
| JPA table names (7) / MAPS_TO | 7 | 7 nodes; 6 JPA maps | 1 MAPS_TO | 0 |
| JPA read/write function links | 16 (R 11, W 5) | 14 (R 9, W 5) | 2 | 0 |
| Scheduled jobs / Messages | 0 / 0 | 0 / 0 | 0 | 0 |

All 17 endpoints match address, verb, function and line (`OwnerController.java:72..179`, `PetController.java:100..144`, `VisitController.java:90..97`, `CrashController.java:31`, `WelcomeController.java:25`, `VetController.java:45,72`). Table nodes: `owners`, `pets`, `types`, `visits`, `specialties`, `vets` from `@Entity`; `vet_specialties` exists from `schema.sql`, not from `Vet.java:48` `@JoinTable(name = "vet_specialties")`.

Missing (file:line):

- `VetController.java:69` (`findPaginated` -> `vetRepository.findAll(pageable)`) and `VetController.java:77` (`showResourcesVetList` -> `vetRepository.findAll()`): reads of `vets`. Cause: `VetRepository.java:38` extends `org.springframework.data.repository.Repository`, absent from the `repositories` map of `support/jvm/spring/data/rules.yaml`.
- `Vet.java:48` `@JoinTable(name = "vet_specialties")`: no `MAPS_TO` from `Vet` (`support/jvm/jakarta/persistence/rules.yaml` has no `@JoinTable` rule).

Tables with no explicit direct operation (`pets`, `visits`, `specialties`, `vet_specialties`) have 0 true and 0 found links; cascades (`Owner.java:67`, `Pet.java:56`, `Vet.java:47`) are not followed and not counted. Wrong links: 0.

## quarkus-quickstarts

| Item | True | Found | Missing | Wrong |
|---|---:|---:|---:|---:|
| Endpoints with function | 347 | 338 offered + 3 open request nodes | 9 | 0 |
| JPA/Panache table names | 15 distinct (30 `@Entity` classes) | 11 correct + 3 wrong JPA nodes | 4 correct JPA names | 3 table nodes |
| JPA/Panache read/write links | 110 (R 61, W 49) | 11 (R 5, W 6) | 99 (R 56, W 43) | 0 |
| Scheduled jobs | 8 | 6 | 2 | 0 |
| Messages, ten largest modules | 2 | 2 | 0 | 0 |
| Messages, all modules (supplement) | 34 | 34 links (26 correct) | 8 | 8 |

**Endpoints.** 336 JAX-RS (all found, correct address/function), 2 Spring MVC (`spring-web-quickstart/.../GreetingController.java:34` `GET /greeting/{name}` and `spring-security-quickstart/.../GreetingController.java:13` `GET /greeting`, both found), 9 Vert.x `@Route` endpoints missing:

- `google-cloud-functions-http-quickstart/src/main/java/org/acme/quickstart/GreetingRoutes.java:9` `GET /vertx/hello` `hello`.
- `hibernate-reactive-routes-quickstart/src/main/java/org/acme/hibernate/reactive/FruitsRoutes.java:37` `GET /fruits` `getAll`; `:44` `GET /fruits/:id` `getSingle`; `:49` `POST /fruits` `create`; `:59` `PUT /fruits/:id` `update`; `:71` `DELETE /fruits/:id` `delete`; `:82` `ANY /fruits/*` `error`.
- `reactive-routes-quickstart/src/main/java/org/acme/reactive/routes/MyDeclarativeRoutes.java:12` `GET /` `handle`; `:17` `GET /hello` `greetings`.
- Three open nodes (`http:GET:/extensions`, `/adminName`, `/userName`, no file) are HTTP requests without an offer, not source endpoints.

**Tables.** True names (15): `TASKS`, `author`, `book`, `fruit`, `fruitEntity`, `greeting`, `lesson`, `price`, `room`, `timeslot`, `test_user`, `user_table`, `WebAuthnCredential`, `personForEntity`, `personForRepository`. Graph has 30 table nodes: 11 correct JPA names (+3 wrong) and 16 SQL-only/duplicate nodes (11 `QRTZ_*` and a stray `quarkus` from `liquibase-quickstart/src/main/resources/db/changeLog.xml:10`; `Greeting`, `fruitEntity` from `getting-started-dev-services/.../data.sql:1` and `hibernate-orm-panache-quickstart/.../data.sql:1`; `personForEntity`/`personForRepository` from `hibernate-orm-rest-data-panache-quickstart/.../import.sql:2,6`). Wrong JPA table nodes:

- `hibernate-orm-panache-quickstart/.../panache/entity/FruitEntity.java:9` -> `fruit_entity`; source uses `fruitEntity` (`data.sql:1`). `jpa-entity-table` always snake-cases, but Quarkus/Hibernate keeps the entity name.
- `hibernate-orm-rest-data-panache-quickstart/.../rest/entity/Person.java:10` and `.../rest/repository/Person.java:10`: both `@Entity(name = ...)` map to `person`; true tables are `personForEntity` and `personForRepository` (`import.sql:2,6`).
- `security-webauthn-quickstart/.../WebAuthnCredential.java:13` and `security-webauthn-reactive-quickstart/.../WebAuthnCredential.java:14` -> `web_authn_credential`; default is `WebAuthnCredential`.
- `getting-started-dev-services/.../Greeting.java:6` maps `greeting`, `data.sql:1` creates `Greeting`: one real table split into two nodes by case.

**Missing read/write links (99).** Panache (60 links, 13 modules; `persist/listAll/findById/find/delete/deleteById/insert/update`, `Panache.withTransaction`, method refs): `context-propagation-quickstart/.../EmitterResource.java:45,54`; `getting-started-dev-services/.../GreetingResource.java:22,30`; `hibernate-orm-panache-quickstart/.../FruitEntityResource.java:38,44,58,70,85,89` and `.../FruitRepositoryResource.java:40,46,60,72,87,91`; `hibernate-reactive-panache-quickstart/.../FruitResource.java:43,49,58,70,80`; `hibernate-search-orm-elasticsearch-quickstart/.../LibraryResource.java:50,58,61,68,71,83,91,97,104,106`; `kafka-panache-quickstart/.../PriceResource.java:20`, `PriceStorage.java:22`; `kafka-panache-reactive-quickstart/.../PriceResource.java:15`, `PriceStorage.java:18`; `optaplanner-quickstart/.../DemoDataGenerator.java:71,82,197`, `.../TimeTableResource.java:76,77,78,85`; `quartz-quickstart/.../TaskBean.java:15`, `TaskResource.java:13`; `security-jpa-quickstart/.../User.java:35`; `security-jpa-reactive-quickstart/.../User.java:39`; `security-webauthn-quickstart/.../LoginResource.java:74,75`, `MyWebAuthnSetup.java:39,40`, `User.java:21`, `WebAuthnCredential.java:49,53`; `security-webauthn-reactive-quickstart/.../LoginResource.java:85,86`, `MyWebAuthnSetup.java:38,39`, `User.java:23`, `WebAuthnCredential.java:50,54`.
Hibernate ORM `EntityManager` CRUD (20): `hibernate-orm-quickstart/.../FruitResource.java:39,46,60,72,87,91`; `hibernate-orm-multi-tenancy-database-quickstart/.../FruitResource.java:51,68,94,117,143,148,168`; `hibernate-orm-multi-tenancy-schema-quickstart/.../FruitResource.java:51,68,94,117,143,148,168`.
Hibernate Reactive `Mutiny.Session`/`StatelessSession` (19): `hibernate-reactive-quickstart/.../FruitMutinyResource.java:36,44,53,64,74,77`; `hibernate-reactive-routes-quickstart/.../FruitsRoutes.java:40,46,54,64,73,76`; `hibernate-reactive-stateless-quickstart/.../FruitMutinyResource.java:44,50,59,70,74,81,84`.
Found links are the 5 Jakarta Data calls in `hibernate-orm-jakarta-data-quickstart` and 6 Spring Data calls in `spring-data-jpa-quickstart`, all on `fruit` and correct.

**Scheduled jobs.** Found 6 correct (`scheduler-quickstart/.../CounterBean.java:24,30`; `spring-scheduled-quickstart/.../CounterBean.java:17,23,29,35`); missing 2: `quartz-quickstart/.../TaskBean.java:12` (`@Scheduled(every = "10s", identity = "task-job")`) and `scheduler-quickstart/.../CounterBean.java:19` (`@Scheduled(every = "10s")`). Rules know `cron`, `fixedRate`/`fixedRateString`, `fixedDelay`/`fixedDelayString`, not `every`/`identity`.

**Messages.** Ten largest modules by Java lines: `optaplanner-quickstart` 1097, `funqy-quickstarts` 778, `kafka-streams-quickstart` 674, `amazon-sns-quickstart` 652, `security-webauthn-reactive-quickstart` 640, `security-webauthn-quickstart` 612, `vertx-quickstart` 538, `hibernate-orm-multi-tenancy-database-quickstart` 464, `hibernate-orm-multi-tenancy-schema-quickstart` 464, `microprofile-graphql-quickstart` 461. Only `kafka-streams-quickstart` has messages: 2 `@Outgoing` (`producer/.../ValuesGenerator.java:43` `temperature-values` -> `generate`, `:58` `weather-stations` -> `weatherStations`), both found and correct. Across all modules (source 34 = 8 `@Incoming` + 11 `@Outgoing` + 7 `Emitter`/`Channel` producers + 8 `Multi`/`Channel` consumers): all 19 method annotations are correct; all 15 `@Channel` links target the class/type, and 8 `Multi` consumers are wrongly `PUBLISHES_TO` instead of `SUBSCRIBES_TO`: `amazon-sqs-connector/.../QuotesResource.java:23` (`quotes-in`), `amqp-quickstart/.../QuotesResource.java:22` (`quotes`), `context-propagation-quickstart/.../EmitterResource.java:24` (`prices`), `kafka-avro-schema-quickstart/.../ConsumedMovieResource.java:19` (`movies-from-kafka`), `kafka-quickstart/.../QuotesResource.java:35` (`quotes`), `mqtt-quickstart/.../PriceResource.java:19` (`my-data-stream`), `pulsar-quickstart/.../QuotesResource.java:21` (`quotes`), `rabbitmq-quickstart/.../QuotesResource.java:22` (`quotes`): 8 wrong + 8 missing links.

## Causes, frequency, and where they belong

| Cause (form of writing) | Count | Belongs in |
|---|---:|---|
| Panache: `Entity.listAll/findById/find/deleteById/delete`, `entity.persist/delete`, repository `listAll/findById/persist/delete`, `Panache.withTransaction`, `fruit::persist` | 60 missing links, 13 modules | `support/jvm/quarkus/panache/` (`rules.yaml`, `library.yaml`) |
| Hibernate ORM `EntityManager.find/getReference/persist/remove/createNamedQuery` | 20 missing links, 3 modules | `support/jvm/jakarta/persistence/rules.yaml` |
| Hibernate Reactive `Session`/`StatelessSession` `find/persist/remove/insert/update/delete/createNamedQuery/createQuery`, `s::remove/update/delete` | 19 missing links, 3 modules | `support/jvm/data/hibernate/` |
| Vert.x `@Route(methods=GET, path=...)` + `@RouteBase(path=...)` | 9 missing endpoints, 3 modules | `support/jvm/quarkus/reactive-routes/rules.yaml` |
| `@Channel("x") Multi<T>` treated as publisher; field link targets class | 8 wrong + 8 missing, 8 modules | `support/jvm/microprofile/reactive-messaging/rules.yaml` (+ library types) |
| JPA default name always snake-cased; `@Entity(name=...)` and `@JoinTable` ignored | 3 wrong JPA nodes, 5 wrong mappings, 1 missing join map | `support/jvm/jakarta/persistence/rules.yaml` |
| Quarkus `@Scheduled(every="10s", identity=...)` | 2 missing schedules, 2 modules | `support/jvm/quarkus/scheduler/rules.yaml` |
| Spring Data `Repository` base not in repository map | 2 missing links, 1 module | `support/jvm/spring/data/rules.yaml` |

## Proposal (10-20 minutes each, most frequent first)

1. **Panache read/write links.** Goal: explicit Panache entity/repository operations give
   `READS`/`WRITES` to the entity's table. Folders: `support/jvm/quarkus/panache/`
   (`rules.yaml`, `library.yaml`, `example/`). Input: `FruitEntity.listAll()`,
   `findById(id)`, `fruit.persist()`, `entity.delete()`, `repo.persist(x)`, `repo.delete(x)`,
   `Panache.withTransaction(price::persist)`, `Fruit.deleteById(id)`. Output: `get
   -READS-> fruitEntity`, `create -WRITES-> fruitEntity`. Edge cases: reactive `Uni`
   chains/lambdas/method refs count; `new Entity()` alone gives nothing; non-Panache class
   gives nothing; table name follows the JPA entity name.
2. **Hibernate ORM EntityManager CRUD.** Goal: `EntityManager` calls give reads/writes of
   the table of their entity argument. Folders: `support/jvm/jakarta/persistence/rules.yaml`
   + example. Input: `entityManager.find(Fruit.class, id)`, `getReference(Fruit.class, id)`,
   `persist(fruit)`, `remove(fruit)`, `createNamedQuery("Fruits.findAll", Fruit.class)`.
   Output: `getSingle -READS-> fruit`, `create -WRITES-> fruit`. Edge cases: entity from
   argument vs query alias; `remove(getReference(...))` gives read and write; unknown type
   gives nothing.
3. **Hibernate Reactive session CRUD.** Goal: `Mutiny.Session`/`StatelessSession` calls on
   a callback parameter give reads/writes. Folders: `support/jvm/data/hibernate/`.
   Input: `sf.withTransaction((s,t) -> s.persist(fruit))`, `session.find(Fruit.class,id)`,
   `.call(s::remove)`, `s.insert(fruit)`, `s.update(entity)`, `s.delete(entity)`. Output:
   `create -WRITES-> fruit`, `getSingle -READS-> fruit`. Edge cases: parameter type comes
   from `withTransaction`/`withSession`/`withStatelessSession`; refs count; unknown stays open.
4. **Vert.x reactive routes.** Goal: `@RouteBase`/`@Route` methods make endpoints with
   class prefix and verb. Folders: `support/jvm/quarkus/reactive-routes/`. Input:
   `@RouteBase(path="/fruits")` + `@Route(methods=GET, path="/:id") getSingle`. Output:
   `endpoint http:GET:/fruits/:id` and `getSingle -IMPLEMENTS->` it. Edge cases: missing
   `methods`/FAILURE route gives no guessed verb; `/*` and `/:id` stay as written.
5. **Reactive Messaging `@Channel` direction.** Goal: `@Channel` field is publisher only
   for `Emitter`/`MutinyEmitter`, subscriber for `Multi`/stream. Folders:
   `support/jvm/microprofile/reactive-messaging/`. Input: `@Channel("prices") Multi<Double>
   prices` -> `SUBSCRIBES_TO`; `@Channel("prices") Emitter<Double> out` -> `PUBLISHES_TO`.
   Output: `EmitterResource -SUBSCRIBES_TO-> prices`. Edge cases: `@Inject` before
   `@Channel`; whitespace in generic type; unknown field type gives no direction;
   `@Incoming`/`@Outgoing` unchanged.
6. **JPA table names and join tables.** Goal: default table follows entity name (no
   invented snake case), `@Entity(name=...)` is honoured, `@JoinTable(name=...)` maps the
   owning entity. Folders: `support/jvm/jakarta/persistence/rules.yaml`. Input:
   `@Entity class FruitEntity` -> `fruitEntity`; `@Entity(name="PersonForEntity") class
   Person` -> `personForEntity`; `@JoinTable(name="vet_specialties")` on `Vet` ->
   `Vet -MAPS_TO-> vet_specialties`. Edge cases: Spring Boot keeps its snake case (`table_name: snake`); case as the entity is written; `@Table` wins; missing `@JoinTable` name
   gives no guess; SQL `INSERT INTO Greeting` must not split from `greeting`.
7. **Quarkus scheduler `every`.** Goal: `@Scheduled(every="10s")` and `identity` create a
   schedule and `TRIGGERS` link. Folders: `support/jvm/quarkus/scheduler/`. Input:
   `@Scheduled(every="10s", identity="task-job") schedule()` -> schedule `every 10s`,
   `schedule -TRIGGERS->`. Output: one schedule node with interval text. Edge cases:
   Spring `fixedRate`/`cron` unchanged; `every` with config expression stays as written.
8. **Spring Data `Repository` base.** Goal: interfaces extending
   `org.springframework.data.repository.Repository<T,ID>` are repositories, so declared
   query calls read the table. Folders: `support/jvm/spring/data/rules.yaml` + example.
   Input: `interface VetRepository extends Repository<Vet,Integer> { findAll(); }`,
   `vetRepository.findAll()` -> `showVetList -READS-> vets`. Output: `vets` link. Edge
   cases: `save/delete` writes; unknown entity type gives no link.

## Open (checked in `docs/plan/checks/java/open.md`)

MongoDB Panache, generated REST Data and Spring Data REST endpoints, and SQL-only QRTZ tables were checked in `docs/plan/checks/java/open.md`: 23 missing MongoDB Panache collection links (2 collection nodes, 3 MAPS_TO, 0 found, 0 wrong), 34 generated endpoint nodes missing (29 Quarkus REST Data Panache, 5 Spring Data REST; 0 function links expected, 0 wrong), and 11 QRTZ tables named and linked by their SQL script with 0 missing and 0 Java/JPA links (correct).
