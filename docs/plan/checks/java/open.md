# Check on real projects: open Java areas

Checked 2026-12-29. Same projects and counting rule as `docs/plan/checks/java/java.md`: `~/Developer/grafel-work/corpora/spring-petclinic` (P) and `~/Developer/grafel-work/corpora/quarkus-quickstarts` (Q). "True" is read from source (`git grep` plus reading), never from grafel. A generated endpoint has no user function body, so no function link is expected for it; only its endpoint node is counted.

## Commands (every number)

```sh
. tools/env.sh
T=/private/var/folders/6f/1pcqcm250bg1zc4w6yx1x5fm0000gn/T/opencode/t1023
GRAFEL_METRICS=0 ./grafel index ~/Developer/grafel-work/corpora/spring-petclinic $T/petclinic
GRAFEL_METRICS=0 ./grafel index ~/Developer/grafel-work/corpora/quarkus-quickstarts $T/quarkus
P=~/Developer/grafel-work/corpora/spring-petclinic; Q=~/Developer/grafel-work/corpora/quarkus-quickstarts
git -C $Q grep -nE 'extends PanacheMongoEntity|implements PanacheMongoRepository|@MongoEntity' -- '*.java' | grep -v '/test/' | wc -l  # 5 lines, 4 files
sqlite3 $T/quarkus/graph.db "select count(*) from node where kind=9 and name like 'collection:%';"  # 0
sqlite3 $T/quarkus/graph.db "select count(*) from link l join node s on s.id=l.src join node d on d.id=l.dst join file f on f.node=s.file where l.kind in (14,15) and s.kind=4 and d.kind=9 and (f.path like 'mongodb-panache-quickstart/src/main/%' or f.path like 'liquibase-mongodb-quickstart/src/main/%');"  # 0
git -C $Q grep -nE 'extends (PanacheEntityResource|PanacheRepositoryResource)' -- '*.java' | wc -l  # 5 resources
git -C $Q grep -n 'extends JpaRepository' -- 'spring-data-rest-quickstart/' | wc -l  # 1 repository
git -C $Q grep -n 'quarkus-spring-data-rest' -- 'spring-data-rest-quickstart/pom.xml' | wc -l  # 1
sqlite3 $T/quarkus/graph.db "select count(*) from node n join file f on f.node=n.file where n.kind=7 and (f.path like 'hibernate-orm-rest-data-panache-quickstart/%' or f.path like 'spring-data-rest-quickstart/%' or f.path like '%/LessonResource.java' or f.path like '%/RoomResource.java' or f.path like '%/TimeslotResource.java');"  # 0 generated endpoints
sqlite3 $T/quarkus/graph.db "select count(*) from node n join file f on f.node=n.file where n.kind=7 and f.path like 'optaplanner-quickstart/src/main/java/org/acme/optaplanner/rest/TimeTableResource.java';"  # 3 ordinary JAX-RS endpoints found
git -C $Q grep -nE '^CREATE TABLE QRTZ_' -- 'quartz-quickstart/src/main/resources/db/migration/V2.0.0__QuarkusQuartzTasks.sql' | wc -l  # 11
git -C $Q grep -nE '^\s*REFERENCES QRTZ_' -- 'quartz-quickstart/src/main/resources/db/migration/V2.0.0__QuarkusQuartzTasks.sql' | wc -l  # 5 FK clauses to 2 tables
sqlite3 $T/quarkus/graph.db "select count(*) from node where kind=9 and name like 'QRTZ%';"  # 11
sqlite3 $T/quarkus/graph.db "select count(*) from link l join node s on s.id=l.src join node d on d.id=l.dst where l.kind=5 and s.name='V2.0.0__QuarkusQuartzTasks.sql' and d.name like 'QRTZ%';"  # 11
sqlite3 $T/quarkus/graph.db "select count(*)-11 from link l join node s on s.id=l.src where l.kind=5 and s.name='V2.0.0__QuarkusQuartzTasks.sql';"  # 1 (TASKS)
sqlite3 $T/quarkus/graph.db "select count(*) from link l join node s on s.id=l.src join node d on d.id=l.dst where l.kind=14 and s.name='V2.0.0__QuarkusQuartzTasks.sql' and d.name like 'QRTZ%';"  # 2 READS
sqlite3 $T/quarkus/graph.db "select count(*) from link l join node s on s.id=l.src join node d on d.id=l.dst where l.kind in (14,15) and s.kind=4 and d.kind=9 and d.name like 'QRTZ%';"  # 0 Java links
git -C $P grep -nE 'MongoEntity|PanacheMongo|mongodb\.panache' -- '*.java' | wc -l  # 0
git -C $P grep -nE 'PanacheEntityResource|PanacheRepositoryResource|ResourceProperties|MethodProperties' -- '*.java' | wc -l  # 0
git -C $P grep -nE 'RepositoryRestResource|RestResource|spring-data-rest' -- '*.java' 'pom.xml' '*.xml' | wc -l  # 0
git -C $P grep -niE 'QRTZ|quartz' | wc -l  # 0
```

Counted by reading, without a command: the MongoDB collections, mappings, functions and read/write links below; the generated endpoints below from the five interface files and the repository interface plus the tests that exercise them; the QRTZ source tables and the two referenced tables.

## MongoDB Panache (quarkus-quickstarts)

| Item | True | Found | Missing | Wrong |
|---|---:|---:|---:|---:|
| Collection names / MAPS_TO | 2 collections (`ThePerson`, `Fruit`); 3 MAPS_TO | 0 nodes; 0 MAPS_TO | 2 nodes; 3 MAPS_TO | 0 |
| Collection read/write links | 23 (R 12, W 11) in 19 functions | 0 | 23 | 0 |

Source truth: `@MongoEntity(collection = "ThePerson")` at `mongodb-panache-quickstart/.../panache/entity/Person.java:11` and `.../panache/repository/Person.java:9`; default collection `Fruit` at `liquibase-mongodb-quickstart/.../Fruit.java:5` (also `.../liquibase/changelog.xml:10` `<ext:createCollection collectionName="Fruit"/>`). Existing Mongo normal form names shared collection nodes `collection:ThePerson` and `collection:Fruit`. `spring-petclinic` has none of this code (`git grep` above: 0).

Graph has no collection nodes and no `READS`/`WRITES` link from either module; its only Mongo links are `CALLS` to `outside ext:io.quarkus.mongodb.panache.PanacheMongoEntity.*` and `PanacheMongoRepository.*`. Missing, by function and line (both directions count separately, as in `docs/plan/checks/java/java.md`):

- `mongodb-panache-quickstart/.../entity/Person.java:33,37` READS `ThePerson`; `:41` WRITES `ThePerson`.
- `mongodb-panache-quickstart/.../entity/PersonResource.java:22,28,46` READS; `:33,40,47,58` WRITES `ThePerson`.
- `mongodb-panache-quickstart/.../repository/PersonRepository.java:11,15` READS; `:19` WRITES `ThePerson`.
- `mongodb-panache-quickstart/.../repository/PersonResource.java:26,33,51` READS; `:38,45,52,63` WRITES `ThePerson`.
- `liquibase-mongodb-quickstart/.../FruitResource.java:16,22` READS `Fruit`; `:27` WRITES `Fruit`.

The helper callers (`entity/PersonResource.java:53` and `repository/PersonResource.java:58`) are not counted; the operations are written in `Person.findByName` (`Person.java:33`) and `PersonRepository.findByName` (`PersonRepository.java:11`). Missing mappings: `entity/Person.java:11`, `repository/Person.java:9`, `Fruit.java:5`. Cause: no library type or rule for `io.quarkus.mongodb.panache.PanacheMongoEntity`, `PanacheMongoRepository`, or `@MongoEntity`; T999 done covers only `io.quarkus.hibernate.*.panache` entities/repositories, not `io.quarkus.mongodb.panache` collections, so no duplicate ticket exists. Wrong links: 0 (none found).

## Generated REST resources (quarkus-quickstarts)

| Item | True | Found | Missing | Wrong |
|---|---:|---:|---:|---:|
| Quarkus REST Data Panache resources / endpoint nodes | 5 resources; 29 endpoints | 0 | 5 resources; 29 endpoint nodes | 0 |
| Quarkus REST Data Panache function links | 0 (no user method bodies) | 0 | 0 | 0 |
| Spring Data REST repositories / endpoint nodes | 1 repository; 5 endpoints | 0 | 1 repository; 5 endpoint nodes | 0 |
| Spring Data REST function links | 0 (generated) | 0 | 0 | 0 |

`spring-petclinic` is N/A for both technologies (`git grep` above: 0; its `JpaRepository` interfaces have no Spring Data REST module). The 3 ordinary JAX-RS endpoints of `optaplanner-quickstart/.../rest/TimeTableResource.java:39,50,62` are found and correct; the generated resources add none.

Quarkus REST Data Panache (6 inherited CRUD operations: list, count, get item, add, update, delete; `@ResourceProperties(path=...)`, `@MethodProperties(path=..., exposed=false)`):

- `hibernate-orm-rest-data-panache-quickstart/.../rest/entity/PeopleResource.java:11,14,17,18` (path `my-people`, list path `all`, delete not exposed): missing 5 nodes, GET `/my-people/all`, GET `/my-people/count`, GET `/my-people/{id}`, POST `/my-people`, PUT `/my-people/{id}`; DELETE `/my-people/{id}` is correctly absent (test `PeopleResourceTest.java:113` expects 405). Tests show list `:20`, count `:97`, item get `:105`.
- `hibernate-orm-rest-data-panache-quickstart/.../rest/repository/PeopleResource.java:5` (default path `people`): missing 6 nodes, GET `/people`, GET `/people/count`, GET `/people/{id}`, POST `/people`, PUT `/people/{id}`, DELETE `/people/{id}`; tests `PeopleResourceTest.java:28,37,46,62,79,87`.
- `optaplanner-quickstart/.../rest/LessonResource.java:9,10` (path `lessons`): missing 6 nodes, GET/POST `/lessons`, GET `/lessons/count`, GET/PUT/DELETE `/lessons/{id}`; tests `LessonResourceTest.java:21,38,45`.
- `optaplanner-quickstart/.../rest/RoomResource.java:9,10` (path `rooms`): missing 6 nodes, same six actions on `/rooms`; tests `RoomResourceTest.java:21,36,43`.
- `optaplanner-quickstart/.../rest/TimeslotResource.java:9,10` (path `timeslots`): missing 6 nodes, same six actions on `/timeslots`; tests `TimeslotResourceTest.java:23,40,47`.

Spring Data REST (`spring-data-rest-quickstart/pom.xml:35` `quarkus-spring-data-rest`; path `fruits` from repository name):

- `spring-data-rest-quickstart/.../FruitsRepository.java:5` (`extends JpaRepository<Fruit, Long>`): missing 5 nodes, GET `/fruits`, GET `/fruits/{id}`, POST `/fruits`, PUT `/fruits/{id}`, DELETE `/fruits/{id}`; tests `FruitsRepositoryTest.java:19,30,51` confirm list, item delete, create; item get and update come from `findById`/`save` of `JpaRepository` (`support/jvm/spring/data/library.yaml`). No count or PATCH endpoint is declared by `JpaRepository` or asserted in the project tests and neither is counted. All 34 generated endpoints have no user function body, so no `IMPLEMENTS` function link is invented or counted missing.

Causes: Quarkus REST Data Panache has no rule for `PanacheEntityResource`/`PanacheRepositoryResource` interfaces or their `@ResourceProperties`/`@MethodProperties` annotations (new `support/jvm/quarkus/rest-data-panache/`); Spring Data REST has no endpoint rule for `JpaRepository`/`CrudRepository` in a module naming `quarkus-spring-data-rest` (`support/jvm/spring/data/rules.yaml`). T433/T1000 (Spring Data table reads/writes) and T999 (Hibernate Panache) are done and do not cover generated endpoints; no ticket duplicates these endpoint gaps. Wrong links: 0.

## SQL-only QRTZ tables (quarkus-quickstarts; spring-petclinic N/A)

| Item | True | Found | Missing | Wrong |
|---|---:|---:|---:|---:|
| `QRTZ_*` table names | 11 | 11 nodes | 0 | 0 |
| SQL script CREATES (`QRTZ_*` + `TASKS`) | 12 | 12 | 0 | 0 |
| SQL script READS of FK-referenced tables | 2 distinct tables (5 FK clauses) | 2 (lines 59, 72) | 0 | 0 |
| Java/JPA function links to `QRTZ_*` | 0 | 0 | 0 | 0 |

`spring-petclinic` has no QRTZ/quartz code (`git grep` above: 0). In `quartz-quickstart/src/main/resources/db/migration/V2.0.0__QuarkusQuartzTasks.sql`, the 11 QRTZ tables are created at lines 24, 39, 62, 75, 87, 108, 119, 128, 135, 153, 162; all 11 are named as shared table nodes and linked `CREATES` from the script. The script also creates `TASKS` at line 17, the same node as `Task.java:10-11` `@Entity @Table(name = "TASKS")`; its JPA mapping and reads/writes are present. Five FK `REFERENCES` clauses (lines 59, 72, 84, 105, 116) name two distinct tables `QRTZ_JOB_DETAILS` and `QRTZ_TRIGGERS`; the script has one file-level `READS` link per table (lines 59, 72), matching the SQL script normal form (`support/data/sql/example/expected/graph.txt`). No Java source names a QRTZ table (only `application.properties:1` `quarkus.quartz.store-type=jdbc-cmt` and the migration file); no JPA entity maps one; therefore 0 Java/JPA links is correct and nothing is missing, no task is warranted. The stray table node `quarkus` is not from this script: its graph fact says `liquibase-quickstart/src/main/resources/db/changeLog.xml:10` `<createTable tableName="quarkus">` (line 11), and `docs/plan/checks/java/java.md`'s earlier attribution to the Quartz script is corrected here.

## Proposal (10-20 minute tasks, most frequent first)

1. **MongoDB Panache collections and read/write links.** Goal: `@MongoEntity(collection=...)` maps its class `MAPS_TO` shared `collection:<name>`; default collection is the class name; `PanacheMongoEntity` static/instance calls and `PanacheMongoRepository` calls give `READS`/`WRITES`. Folders: `support/jvm/quarkus/panache/` (`about.yaml` add `io.quarkus.mongodb.panache`/`io.quarkus.mongodb.panache.common`, `rules.yaml`, `library.yaml`, `example/`). Input: `@MongoEntity(collection="ThePerson") class Person extends PanacheMongoEntity { static Person byName(...) }`, `Person.listAll()`, `person.persist()`, `interface/class PersonRepository implements PanacheMongoRepository<Person>` with `findById(id)`; output `Person -MAPS_TO-> collection:ThePerson`, `listAll -READS-> collection:ThePerson`, `persist -WRITES->`; `class Fruit extends PanacheMongoEntity` gives `collection:Fruit`. Edge cases: `@MongoEntity` without collection uses class name; explicit collection wins; plain class not Panache Mongo gives nothing; unknown entity type gives nothing; static helper methods count in their own function, callers not. T999 done covers Hibernate Panache, not this package.
2. **Quarkus REST Data Panache generated endpoints.** Goal: an interface extending `PanacheEntityResource` or `PanacheRepositoryResource` gets its six CRUD endpoint nodes (GET path, GET path/count, GET path/{id}, POST path, PUT path/{id}, DELETE path/{id}), with no function link; `@ResourceProperties(path=...)` sets path else the interface name without `Resource` lowered; `@MethodProperties(path=...)` overrides the list path; `exposed=false` removes only that operation. Folders: new `support/jvm/quarkus/rest-data-panache/` (`rules.yaml`, `library.yaml`, `example/`; rule form needs to emit an endpoint node with no function link). Input: `@ResourceProperties(path="my-people") interface PeopleResource extends PanacheEntityResource<Person, Long> { @MethodProperties(path="all") List<Person> list(Page, Sort); @MethodProperties(exposed=false) boolean delete(Long id); }` -> 5 endpoints GET `/my-people/all`, `/my-people/count`, `/my-people/{id}`, POST `/my-people`, PUT `/my-people/{id}`; `@ResourceProperties(path="lessons") interface LessonResource extends PanacheRepositoryResource<LessonRepository, Lesson, Long> {}` -> 6 endpoints on `/lessons`. Edge cases: `exposed=false` skips only that verb/path; no `@ResourceProperties` derives `/people` from `PeopleResource`; abstract declarations give no function link; unknown interface gives nothing.
3. **Spring Data REST repository endpoints.** Goal: in a module whose `pom.xml` names `quarkus-spring-data-rest`, an interface extending `JpaRepository`/`CrudRepository` gets five generated endpoint nodes with no function link: GET `/<path>`, GET `/<path>/{id}`, POST `/<path>`, PUT `/<path>/{id}`, DELETE `/<path>/{id}`, where path is repository name without `Repository`, lower first letter. Folders: `support/jvm/spring/data/rules.yaml`, `support/jvm/spring/data/example/` (module `quarkus-spring-data-rest`). Input: `spring-data-rest-quickstart/.../FruitsRepository.java:5 interface FruitsRepository extends JpaRepository<Fruit, Long> {}` -> endpoints on `/fruits`. Edge cases: modules without `quarkus-spring-data-rest` give no generated endpoints (petclinic unchanged); no function links; unknown repository name or non-Spring type gives nothing; no count/PATCH guessed.
