# Depth check: Spring Data JPA, JDBC, Mongo and Redis

Checked 2026-12-31. Public projects available for this check (read only):
`spring-petclinic` (Spring Boot, Spring Data JPA, H2) and `quarkus-quickstarts`
(`spring-data-jpa-quickstart` and `spring-data-rest-quickstart`). "True" comes from
`git grep` and reading the sources, never from grafel. The checked projects contain no
Spring JDBC, Spring Data Mongo, Spring Data Redis or Spring Data JDBC code, so their
frequencies below are 0: this is not evidence that those forms are rare in the wild, only
that this check could not measure them. Their candidates are marked unmeasured and need a
real repository before implementation.

## Commands (every number)

```sh
. tools/env.sh
C=/path/to/corpora
T=/tmp/t1169
P="$C/spring-petclinic"
Q="$C/quarkus-quickstarts"
GRAFEL_METRICS=0 ./grafel index "$P" "$T/petclinic"
GRAFEL_METRICS=0 ./grafel index "$Q" "$T/quarkus"

# Spring Data repository declarations in main code
git -C "$P" grep -nE 'interface [A-Za-z]+Repository extends' -- '*.java' | grep -v '/test/' | wc -l   # 3
git -C "$Q" grep -nE 'interface [A-Za-z]+Repository extends' -- 'spring-data-*/src/main/java/**/*.java' | wc -l   # 2

# Main-code repository calls (Spring Data JPA)
git -C "$P" grep -nE '\.(findById|findAll|findByLastNameStartingWith|findPetTypes|save|saveAndFlush|delete|deleteById|deleteAll)\(' -- 'src/main/java/*.java' 'src/main/java/**/*.java' | wc -l   # 15
git -C "$Q" grep -nE 'fruitRepository\.(findAll|deleteById|save|findById|findByColor)\(' -- 'spring-data-jpa-quickstart/src/main/java/*.java' | wc -l   # 6
git -C "$P" grep -c '@Query' -- 'src/main/java/**/*.java'   # 1
git -C "$Q" grep -c '@Query' -- 'spring-data-*/src/main/java/**/*.java'   # 0 (grep exits 1)

# Observed annotations and mappings
git -C "$P" grep -n '@Entity\|@MappedSuperclass\|@JoinTable\|@Query\|@Transactional' -- 'src/main/java/*.java' 'src/main/java/**/*.java'   # 6 @Entity, 3 @MappedSuperclass, 1 @JoinTable, 1 @Query, 2 @Transactional on VetRepository methods
git -C "$Q" grep -nE '@(Entity|Query|Modifying|Param|NamedQuery|Document|RedisHash)' -- 'spring-data-*/src/main/java/**/*.java'   # 2 @Entity

# No Spring JDBC / Mongo / Redis / Spring Data JDBC in the checked public projects
git -C "$P" grep -lE 'JdbcTemplate|NamedParameterJdbcTemplate|MongoTemplate|MongoRepository|RedisTemplate|StringRedisTemplate|RedisRepository|@Document\b|@RedisHash' -- '*.java' | wc -l   # 0
git -C "$Q" grep -lE 'JdbcTemplate|NamedParameterJdbcTemplate|MongoTemplate|MongoRepository|RedisTemplate|StringRedisTemplate|RedisRepository|@Document\b|@RedisHash' -- 'spring-data-*/src/main/java/**/*.java' | wc -l   # 0

# Graph coverage
sqlite3 "$T/petclinic/graph.db" "select kind,count(*) from node where kind in (7,9) group by kind;"   # 7:17, 9:7
sqlite3 "$T/petclinic/graph.db" "select l.kind,count(*) from link l join node s on s.id=l.src join node d on d.id=l.dst join file f on f.node=s.file where d.kind=9 and l.kind in (14,15) and s.kind=4 and f.path like 'src/main/java/%' group by l.kind;"   # 14:11, 15:5
sqlite3 "$T/quarkus/graph.db" "select l.kind,count(*) from link l join node s on s.id=l.src join node d on d.id=l.dst join file f on f.node=s.file where d.kind=9 and l.kind in (14,15) and s.kind=4 and f.path like 'spring-data-%/src/main/java/%' group by l.kind;"   # 14:3, 15:3
sqlite3 "$T/petclinic/graph.db" "select name,extra from node where kind=9;"   # owners, pets, types, visits, specialties, vets, vet_specialties (jpa-join-table)
```

## Counts

### Spring Data repositories and query methods (JPA), observed forms

| Form | Frequency in checked public projects | Found | Missing / wrong | Current support folder |
|---|---:|---:|---:|---|
| Repository extends `JpaRepository<E, ID>` | 3 declarations (2 petclinic, 1 quarkus) | all resolved | 0 | `support/jvm/spring/data/` (`rules.yaml` repositories, `library.yaml`) + `support/jvm/jakarta/persistence/` |
| Repository extends `CrudRepository<E, ID>` | 1 declaration (quarkus `FruitRepository`) | resolved | 0 | `support/jvm/spring/data/` |
| Repository extends `Repository<E, ID>` | 1 declaration (petclinic `VetRepository`) | resolved | 0 | `support/jvm/spring/data/` (`org.springframework.data.repository.Repository` in repositories; T1000) |
| Repository method calls (all families) | 21 call sites: 13 read, 8 write | 21 / 21 | 0 | `support/jvm/spring/data/` + Java repository type fallback (`src/languages/java/nodes/link_nodes_meta.blood`) |
| Derived query method declarations (`findBy...`, no `@Query`) | 2 (`findByLastNameStartingWith`, `findByColor`), 2 call sites | 2 / 2 read links at call sites | 0 | Generic repository-call fallback (non-write method name = READS); no declaration-level link |
| `@Query` JPQL method declaration | 1 (`PetTypeRepository.findPetTypes`) | 1 read link to `types` | 0 | `support/jvm/spring/data/rules.yaml` (`spring-data-query-reads`) |
| `@Query(nativeQuery = true)` / SQL string | 0 | - | - | `support/jvm/spring/data/rules.yaml` (`spring-data-native-query-reads/writes`) + `support/jvm/spring/jdbc/` example coverage |
| `@Modifying` update/delete method | 0 | - | - | `support/jvm/spring/data/rules.yaml` |
| `@Query(name = "...")` / named-query reference | 0 | - | unknown | Not covered: rules read only `value`, not `name` |
| `@Param` | 0 | - | - | Not needed for table links (ignored) |
| `@Entity` / `@Table` / `@MappedSuperclass` | 8 `@Entity`, 6 `@Table`, 3 `@MappedSuperclass` | 6 entity table nodes + 1 join table in petclinic; quarkus `fruit` shared node | 0 for observed mappings | `support/jvm/jakarta/persistence/rules.yaml` (`jpa-table`, `jpa-entity-table`, `jpa-join-table`) + `support/jvm/spring/data/rules.yaml` (`spring-entity-table`, snake default) |
| `@JoinTable(name = "...")` | 1 (`Vet.java` -> `vet_specialties`) | 1 table node | 0 | `support/jvm/jakarta/persistence/rules.yaml` (`jpa-join-table`) |
| `@Transactional(readOnly = true)` on repository method | 2 (`VetRepository` overloads) | ignored as expected | 0 | Not a datastore operation; no rule needed |
| `@Cacheable` on repository method | 2 (`VetRepository` overloads) | ignored | not counted here | No Spring Cache/Redis rule; outside table links |

Total observed Spring Data JPA repository read/write pairs: **22 true, 22 found (R 14, W 8),
0 missing, 0 wrong**. The 7 petclinic table nodes (6 entity tables + `vet_specialties` join
table) and 17 petclinic endpoints are present. Quarkus `spring-data-jpa-quickstart` has all
6 repository read/write links (`findAll`, `findById`, `findByColor`, `deleteById`, `save`,
`save`).

### Spring Data REST (JPA repository endpoints), observed forms

| Form | Frequency | Found | Missing | Current support folder |
|---|---:|---:|---:|---|
| `JpaRepository` / `CrudRepository` in a module naming `quarkus-spring-data-rest` -> generated REST endpoints | 1 repository (`FruitsRepository`), 5 endpoints | 0 generated endpoint nodes | 1 repository, 5 endpoints | `support/jvm/spring/data/rules.yaml` (no generated-endpoint rule; same gap as `docs/plan/checks/java/open.md`) |

### Spring JDBC query methods and templates, observed forms

| Form | Frequency in checked public projects | Current coverage | Current support folder |
|---|---:|---|---|
| `JdbcTemplate` (`query`, `queryForList`, `queryForMap`, `queryForObject`, `queryForRowSet`, `queryForStream`, `execute`, `update`, `batchUpdate`) with literal SQL | 0 real uses | Covered by rule table and `ClaimDao` example | `support/jvm/spring/jdbc/rules.yaml`, `example/` |
| `NamedParameterJdbcTemplate` same methods with literal SQL | 0 real uses | Covered by rule table and `ClaimDao` example | `support/jvm/spring/jdbc/rules.yaml`, `example/` |
| `JdbcClient` fluent SQL (`.sql(...).query/update(...)`, Spring 6.1) | 0 real uses | Missing: no type or rule | `support/jvm/spring/jdbc/` (add here) |
| Spring Data JDBC repository with `org.springframework.data.relational.core.mapping.Table` | 0 real uses | Missing table mapping: `jpa-table` requires `@Entity`; no Spring Data JDBC packages in `about.yaml` | `support/jvm/spring/data/` (or new `support/jvm/spring/data-jdbc/`) |
| Raw JDBC / `EntityManager` SQL outside Spring templates | 0 real uses | Covered in part by `support/jvm/jakarta/persistence/rules.yaml` and Java SQL rule | `support/jvm/jakarta/persistence/` |

### Spring Data Mongo query methods and templates, observed forms

| Form | Frequency in checked public projects | Current coverage | Current support folder |
|---|---:|---|---|
| `@Document` / `@Document(collection = "...")` collection mapping | 0 real uses | Missing: `spring-entity-table` only maps `@Entity`; no `collection:<name>` node | `support/jvm/spring/data/rules.yaml` |
| `MongoRepository` / `ReactiveMongoRepository` / `ReactiveCrudRepository` repository calls | 0 real uses | Partly named: `MongoRepository` and `ReactiveCrudRepository` are in `repositories` map, but no Mongo collection mapping and no library methods; `ReactiveMongoRepository` absent | `support/jvm/spring/data/` (`rules.yaml`, `library.yaml`, `about.yaml`) |
| `MongoTemplate` / `ReactiveMongoTemplate` (`find`, `findOne`, `insert`, `save`, `remove`, `updateFirst`, `updateMulti`, `delete` with entity class or query) | 0 real uses | Missing: no rules or library | `support/jvm/spring/data/rules.yaml` (+ `library.yaml` if needed) |
| Shared Mongo collection normal form | existing in other languages | `collection:<name>` nodes exist for Python pymongo and TypeScript mongodb | `support/python/data/pymongo/`, `support/typescript/data/mongodb/`; reuse in `support/jvm/spring/data/` |

### Spring Data Redis / Redis templates, observed forms

| Form | Frequency in checked public projects | Current coverage | Current support folder |
|---|---:|---|---|
| `@RedisHash("...")` class / Redis repository (`CrudRepository`) | 0 real uses | Missing: no annotation rule, no Redis normal form or folder | No `support/data/redis/` yet (only intended in `docs/plan/support-folders.md`); `support/jvm/spring/data/` has no Redis rule |
| `RedisTemplate` / `StringRedisTemplate` (`opsForValue`, `opsForHash`, `opsForSet`, `opsForList`, `execute` with literal keys) | 0 real uses | Missing: no type or rule | `support/jvm/spring/data/rules.yaml` (or new Redis folder) |
| `@Cacheable` on repository methods | 2 (petclinic `VetRepository`) | Not a datastore link; no Spring Cache/Redis rule | `support/jvm/spring/cache/` absent; no candidate below until real Redis cache use is shown |

## Ranked gaps

Ranking rule: observed missing forms first, by frequency; then unmeasured forms (frequency 0
in the two checked public projects), closest to existing support first. Unmeasured items
must not be implemented before a real repository shows the form; their proof sketches are
the acceptance tests to run on that repository.

| Rank | Gap / form | Frequency observed | Current support folder | First bounded task candidate | Proof sketch |
|---:|---|---:|---|---|---|
| 1 | Spring Data REST generated endpoints for a `JpaRepository`/`CrudRepository` in a `quarkus-spring-data-rest` module | 1 repo / 5 endpoints missing | `support/jvm/spring/data/` | Reuse `docs/plan/checks/java/open.md` proposal #3 (do not duplicate): emit 5 endpoint nodes (`GET /<path>`, `GET /<path>/{id}`, `POST /<path>`, `PUT /<path>/{id}`, `DELETE /<path>/{id}`), no function link; path = repository name without `Repository`, first letter lower. | New example with a module naming `quarkus-spring-data-rest` and `FruitsRepository extends JpaRepository<Fruit, Long>`; expected graph has the 5 endpoint nodes and no `IMPLEMENTS` function links. Same interface without the module setting gives no endpoints; petclinic unchanged; `python3 tools/examples.py` + index both public projects. |
| 2 | JPA `@Query(name = "...")` named-query reference (no `value`) | 0 checked (unmeasured) | `support/jvm/spring/data/rules.yaml` | Extend annotation-rule vars in `src/link/rules/rules_notes.blood` to resolve `take: named_reads` / `named_writes` (today only call rules do, `docs/formats.md`); then read `name` with them (respecting `@Modifying`) against the existing JPA `@NamedQuery` / `@NamedNativeQuery` collection; `value` precedence needs a rule condition for an absent arg. | Example: `@Table(name = "orders")` entity with `@NamedQuery(name = "Order.byStatus", query = "select o from Order o where o.status = :s")`, repository method `@Query(name = "Order.byStatus") List<Order> byStatus(String s)`, service calling it -> `byStatus` and caller READ `orders`; `@Query(name = "Missing")` gives no table; `@Modifying @Query(name = "...")` gives WRITES; run example and real-repo check before merge. |
| 3 | Spring JDBC `JdbcClient` fluent SQL | 0 checked (unmeasured) | `support/jvm/spring/jdbc/` | Add `org.springframework.jdbc.core.simple.JdbcClient` rule for literal `.sql(...)` followed by `.query`/`.queryOne`/`.update`/`.batchUpdate`, reading/writing tables with existing SQL parser, table names without schema. | Extend `ClaimDao` example with `jdbcClient.sql("select * from orders where id = :id").query(...)` -> READ `orders`, `jdbcClient.sql("update orders set status = 'x'").update()` -> WRITE `orders`; dynamic SQL (`"select * from " + table`) gives no link; a project class also named `JdbcClient` gives no link; run example and real repo. |
| 4 | Spring Data JDBC entity/table mapping (`org.springframework.data.relational.core.mapping.Table`) | 0 checked (unmeasured) | `support/jvm/spring/data/` (add `about.yaml` package, rule; or new folder if split) | Add a class rule matching Spring Data JDBC `@Table(name=...)` (and default class name/snake when absent) to a shared `SCOPE.Datastore` table; repository calls use `CrudRepository`, but Java registers only `@Entity` classes in `meta.tables` (`src/languages/java/nodes/link_nodes_meta.blood:149`), so extend `build_meta` for `@Table` classes too. | Example: `@Table(name = "orders") class Order {}` + `interface OrderRepository extends CrudRepository<Order, Long> { List<Order> findByStatus(String s); }`; service `save`/`findByStatus` -> WRITES/READS `orders`; class with only `@Entity`/jakarta `@Table` unchanged; class with no Spring Data annotation gives no table; run example and real repo. |
| 5 | Spring Data Mongo `@Document` collection mapping + `MongoRepository`/`ReactiveMongoRepository` calls | 0 checked (unmeasured) | `support/jvm/spring/data/` (`rules.yaml`, `library.yaml`, `about.yaml`) | Map `@Document` (or `@Document(collection="...")`) class to shared `collection:<name>` node (default class name), and add `MongoRepository`/`ReactiveMongoRepository` library types/methods so repository calls read/write the collection (registering `@Document` classes in `meta.tables`, `link_nodes_meta.blood:149`); reuse the existing Python/TypeScript Mongo normal form. | Example: `@Document(collection = "orders") class Order {}` + `interface OrderRepository extends MongoRepository<Order, String> { List<Order> findByStatus(String s); }`; service `save`/`findAll`/`deleteById`/`findByStatus` -> `Order -MAPS_TO-> collection:orders` and correct READ/WRITE links; `@Document` without collection uses class name; plain class or non-Mongo repository gives nothing; run example and real repo. |
| 6 | Spring Data Mongo `MongoTemplate` / `ReactiveMongoTemplate` calls | 0 checked (unmeasured) | `support/jvm/spring/data/rules.yaml` | Add template rules for literal entity class arguments on `find`, `findOne`, `insert`, `save`, `remove`, `updateFirst`, `updateMulti`, `delete`: link to the collection mapped by the entity's `@Document`; query arguments without a resolvable entity give no link. | Example: `@Document("orders") class Order {}` with `mongoTemplate.find(query, Order.class)` -> READ `collection:orders`, `mongoTemplate.insert(order)` / `save(order)` -> WRITE; `mongoTemplate.find(query, Object.class)` or unknown class gives no link; dynamic collection name gives no link; run example and real repo. |
| 7 | Spring Data Redis `@RedisHash` / Redis repository calls | 0 checked (unmeasured) | New `support/jvm/spring/data/` rule (and decide shared Redis normal form in `docs/formats.md` / `support/data/redis/` first) | Bounded first step: map `@RedisHash("name")` classes to the shared Redis datastore node agreed for `support/data/redis/`, and make repository service calls READ/WRITE that node (registering them in `meta.tables`, `link_nodes_meta.blood:149`); keep literal-only mapping, no dynamic keyspace values. | Example: `@RedisHash("people") class Person { @Id String id; }` + `interface PersonRepository extends CrudRepository<Person, String> {}`; service `save`/`findById`/`delete` -> WRITES/READS the Redis node; missing value gives no node; plain class gives nothing; run example and real repo. |
| 8 | Spring Data Redis `RedisTemplate` / `StringRedisTemplate` operations | 0 checked (unmeasured) | New `support/jvm/spring/data/rules.yaml` rules (and Redis normal form) | Bounded first step: literal-key `opsForValue().get/set`, `opsForHash().get/put`, `opsForSet().add/remove`, `opsForList().leftPush/range`, `delete` -> READ/WRITE Redis datastore key node; dynamic or concatenated keys give no link. | Example with `redisTemplate.opsForValue().set("person:1", p)` -> WRITE, `.get("person:1")` -> READ, `.delete("person:1")` -> WRITE; key built from a parameter/variable gives no link; `StringRedisTemplate` same; non-Redis class with same method names gives no link; run example and real repo. |
| 9 | Spring Cache `@Cacheable` on repository methods | 2 occurrences (petclinic, no Redis backing shown) | No support folder | Wait for a real repository using Redis/Cache with observable keys before adding a rule; do not emit a guessed datastore link from `@Cacheable` alone. | No implementation now. When a repo uses `@Cacheable` with a configured Redis cache, add an example with literal cache name and verify whether the agreed normal form gives a cache node or only a fact; verify petclinic stays unchanged (its `@Cacheable` uses the default concurrent-map cache, not Redis). |

### What is missing from this check

- No local public repository uses Spring JDBC, Spring Data Mongo, Spring Data Redis or
  Spring Data JDBC, so ranks 3-8 have frequency 0 in the measured sample, not measured
  real-world frequency. A real-repository count is needed before starting those tasks.
- JPA repository and query-method coverage is complete on the observed forms (22/22
  read/write pairs, 7/7 petclinic table nodes including the join table); no JPA gap could
  be proven missing from these two projects except the named-query `@Query(name=...)`
  form (unobserved).
- Spring Data REST generated endpoints remain the only observed Spring Data gap; it is
  already proposed in `docs/plan/checks/java/open.md` and is listed here for ranking, not
  duplicated as a new task.
