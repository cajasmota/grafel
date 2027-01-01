# Check on real projects: Jakarta Persistence and Hibernate ORM depth

Checked 2026-12-31 against two public Java projects, read only:

- **A:** Spring Boot + Spring Data JPA sample, 58 files, 195 functions, 823 calls.
- **B:** Quarkus/Hibernate quickstart collection, 703 files, 1453 functions, 3578 calls.

No private repository name or path is used. Frequency counts main Java sources only (`src/main`, tests excluded): one annotation or API occurrence is one site. Table links follow grafel's normal form, one link per function, table and direction; SQL scripts, `data.sql`/`import.sql`, generated REST methods and tests are not counted as JPA operations.

## Commands

```sh
. tools/env.sh
# A and B are the two public corpora above; T is a temporary output directory.
GRAFEL_METRICS=0 ./grafel index "$A" "$T/a"   # 58 files, 195 functions, 823 calls
GRAFEL_METRICS=0 ./grafel index "$B" "$T/b"   # 703 files, 1453 functions, 3578 calls
rg -o --no-filename --glob '*.java' --glob '!**/src/test/**' '@Entity\b' "$A" "$B" | wc -l       # 36 (34 plain + 2 named)
rg -o --no-filename --glob '*.java' --glob '!**/src/test/**' '@Entity\s*\(' "$A" "$B" | wc -l    # 2 named
rg -o --no-filename --glob '*.java' --glob '!**/src/test/**' '@Table\s*\(' "$A" "$B" | wc -l     # 11
rg -o --no-filename --glob '*.java' --glob '!**/src/test/**' '@JoinTable\b' "$A" "$B" | wc -l    # 1
rg -o --no-filename --glob '*.java' --glob '!**/src/test/**' '\bentityManager\.(find|getReference|persist|remove|merge|refresh|createNamedQuery|createQuery|createNativeQuery)\s*\(' "$A" "$B" | sed -E 's/entityManager\.([A-Za-z]+).*/\1/' | sort | uniq -c
sqlite3 "$T/a/graph.db" "select count(*), count(distinct d.name) from link l join node s on s.id=l.src join node d on d.id=l.dst where l.kind=9 and s.kind=3 and d.kind=9;"  # 7|7
sqlite3 "$T/b/graph.db" "select count(*), count(distinct d.name) from link l join node s on s.id=l.src join node d on d.id=l.dst where l.kind=9 and s.kind=3 and d.kind=9;"  # 30|15
sqlite3 "$T/b/graph.db" "select l.kind, s.name, d.name from link l join node s on s.id=l.src join node d on d.id=l.dst join file f on f.node=s.file where d.kind=9 and s.kind=4 and f.path like '%/src/main/%' and l.kind in (14,15) order by f.path, s.name;"
```

Annotation counts/occurrences: `@MappedSuperclass` 3, `@Id` 17, `@GeneratedValue` 15, `@Column` 20, `@OneToMany` 3, `@ManyToOne` 4, `@OneToOne` 4, `@ManyToMany` 1, `@JoinColumn` 5 (two nested in `@JoinTable`), `@OrderBy` 2, `@NamedQuery` 8, `@NamedNativeQuery` 0, JPA/Jakarta Data `@Query` 2. Three GraphQL `@Query` annotations in B are not JPA and are excluded.

## Counts

### Entity mappings

| Form | Frequency (A + B) | Current coverage | Support folder |
|---|---:|---|---|
| `@Entity` without arguments | 34 (6 + 28) | Covered: default table is the class simple name; case is kept (e.g. `FruitEntity -> FruitEntity`) | `support/jvm/jakarta/persistence` (`jpa-entity-table`) |
| `@Entity(name = "...")` | 2 (0 + 2) | Covered: the entity name becomes the default table name when `@Table` is absent | `support/jvm/jakarta/persistence` (`jpa-entity-table`) |
| `@Table(name = "...")` | 11 (6 + 5) | Covered: explicit table name wins over `@Entity(name)`; existing example covers empty/qualified names and quoting | `support/jvm/jakarta/persistence` (`jpa-table`) |
| `@JoinTable(name = "...")` | 1 (1 + 0) | Covered: the owning entity gets both its own table mapping and a `MAPS_TO` link to the join table | `support/jvm/jakarta/persistence` (`jpa-join-table`) |
| `@MappedSuperclass` | 3 (3 + 0) | Covered by omission: no table node or false `MAPS_TO` is made for a mapped superclass | `support/jvm/jakarta/persistence` (class rules require `@Entity`) |
| Spring module `@Entity` without `@Table` | 0 distinct names in A+B; covered by example | Covered: Spring Boot default snake case applies only to a Spring module; plain JPA keeps the entity name | `support/jvm/spring/data` (`spring-entity-table`) |
| `@Id`, `@GeneratedValue`, `@Column` | 17, 15, 20 | Counted column metadata; graph has no column node/link kind, so no table mapping is expected | `support/jvm/jakarta/persistence` (entity→table rules) |
| Relationship annotations: `@OneToMany` 3, `@ManyToOne` 4, `@OneToOne` 4, `@ManyToMany` 1, `@JoinColumn` 5, `@OrderBy` 2 | 19 annotation occurrences (5 of them `@JoinColumn`) | Tables are mapped through the owning `@Entity`/`@JoinTable`; join columns and relationship metadata are not separate table links | `support/jvm/jakarta/persistence` |
| `@SecondaryTable`, `@CollectionTable`, `@ElementCollection` | 0, 0, 0 | **Missing:** no class/field rule maps extra or collection tables | `support/jvm/jakarta/persistence` (gap 4) |

Observed entity→table coverage: A has 7 `MAPS_TO` links to 7 distinct tables; B has 30 entity classes mapped to 15 distinct tables (30 `MAPS_TO` links). Together: 37 links, 22 distinct table nodes, 0 wrong. Hibernate ORM entity classes use the same Jakarta annotations; Hibernate Reactive's own entity operations are covered separately below.

### EntityManager CRUD

| Form | Frequency (A + B) | Current coverage | Support folder |
|---|---:|---|---|
| `entityManager.find(Entity.class, id)` | 6 (0 + 6) | Covered: `READS` the entity table | `support/jvm/jakarta/persistence` (`jpa-entity-reads`) |
| `entityManager.getReference(Entity.class, id)` | 3 (0 + 3) | Covered: `READS`; in `remove(getReference(...))` both read and write are emitted | `support/jvm/jakarta/persistence` (`jpa-entity-reads`) |
| `entityManager.persist(entity)` | 3 (0 + 3) | Covered: `WRITES` the argument entity's table when its type is known | `support/jvm/jakarta/persistence` (`jpa-entity-writes`) |
| `entityManager.remove(entity)` | 3 (0 + 3) | Covered: `WRITES`; unknown/untyped arguments give no link | `support/jvm/jakarta/persistence` (`jpa-entity-writes`) |
| `entityManager.createNamedQuery(name, Entity.class)` | 5 (0 + 5) | Covered: all 5 resolve to `fruit` as `READS`; query name wins, class argument is the fallback | `support/jvm/jakarta/persistence` (`jpa-named-query-reads`, `jpa-named-query-class-reads`) |
| `entityManager.merge(entity)` | 0 (0 + 0) | **Missing:** `merge` is absent from the entity write rule | `support/jvm/jakarta/persistence` (gap 2) |
| `entityManager.refresh(entity)` | 0 (0 + 0) | **Missing:** `refresh` is absent from the entity read rule | `support/jvm/jakarta/persistence` (gap 2) |
| `flush`, `detach`, `contains` | 0 (0 + 0) | No table read/write rule; not table mapping forms (`flush` has no entity argument) | `support/jvm/jakarta/persistence` |

All 20 observed `EntityManager` operations in B are found, with 0 missing and 0 wrong in main code. A has no direct `EntityManager` calls.

Hibernate Reactive and Panache wrappers are also current coverage in these corpora, not counted in the 20 EntityManager calls: B has 19 Hibernate Reactive `Session`/`StatelessSession` read/write links (`find`, `get`, `persist`, `remove`, `insert`, `update`, `delete`, `createNamedQuery`, `createQuery`) all found via `support/jvm/data/hibernate`; Panache entity/repository calls are handled by `support/jvm/quarkus/panache`.

### JPQL

| Form | Frequency (A + B) | Current coverage | Support folder |
|---|---:|---|---|
| `@NamedQuery(name, query)` declaration | 8 (0 + 8) | Covered: JPQL text is collected; entity names resolve through imports/package and longest shared folder, with ties giving nothing | `support/jvm/jakarta/persistence` (`jpa-named-query`) |
| `createNamedQuery(name, Entity.class)` call | 5 (0 + 5) | Covered: all 5 named calls resolve (`Fruits.findAll` 3, `Fruits.findByName` 2) as `READS` of `fruit`; an unresolved name falls back to the class argument | `support/jvm/jakarta/persistence` (`jpa-named-query-reads`, `jpa-named-query-class-reads`) |
| Spring Data `@Query("SELECT ...")` | 1 (1 + 0) | Covered: JPQL parser maps `PetType` to `types` as `READS` | `support/jvm/spring/data` (`spring-data-query-reads`) |
| Jakarta Data `@Query("UPDATE ...")` | 1 (0 + 1) | Covered as a write to `fruit` by the same simple-name annotation rule; no dedicated Jakarta Data folder exists | `support/jvm/spring/data` (`spring-data-query-writes`; see Open) |
| Direct `EntityManager.createQuery("...")` JPQL | 0 (0 + 0); support example and probe cover SELECT/UPDATE/DELETE | Covered: entity-name resolution; probes also link subquery, comma roots, constructor expression and bulk update/delete; wrong entity name gives no link | `support/jvm/jakarta/persistence` (`jpa-query-reads`, `jpa-query-writes`) |
| `@NamedNativeQuery` / `createNativeQuery` | 0 (0 + 0); support example covers both | Covered: SQL tables read/written by the query text | `support/jvm/jakarta/persistence` (`jpa-named-native-query`, `jpa-native-query-reads`, `jpa-native-query-writes`) |
| JPQL joins (`JOIN`, `JOIN FETCH`) | 0 observed in A+B; support examples cover joined reads | Covered through the JPQL table parser | `support/jvm/spring/data`, `support/jvm/jakarta/persistence` |
| Hibernate Reactive `Session.createQuery("...")` without a result class | 0 (0 + 0); example always passes `Fruit.class` | **Missing:** `createQuery` rules use `named_reads` on argument 0 and do not parse a JPQL string argument; the example is covered only by argument 1 | `support/jvm/data/hibernate` (gap 3) |

Observed JPQL sites: 8 declarations, 5 named-query calls and 2 `@Query` methods = 15 sites; 7 table links (5 named-query reads + 1 Spring Data read + 1 Jakarta Data write), all found, 0 missing, 0 wrong.

### Criteria

| Form | Frequency (A + B) | Current coverage | Support folder |
|---|---:|---|---|
| `CriteriaBuilder.createQuery(Entity.class)` → `CriteriaQuery<Entity>` → `session.createQuery(cq)` | 1 (0 + 1) | Covered only because the query value is typed `CriteriaQuery<Fruit>` and Hibernate Reactive's `createQuery` uses `named_reads` on argument 0; not by Criteria grammar | `support/jvm/data/hibernate` (`hibernate-reactive-reads`, generic type fallback) |
| `CriteriaQuery.from/select/where`, `CriteriaBuilder` predicates | 1 Criteria site in B (same site) | Not parsed. It works only while the query value carries a generic entity type (`CriteriaQuery<Fruit>`); a wildcard or untyped query (`CriteriaQuery<?>`) loses the table | no explicit Criteria rule; `support/jvm/jakarta/persistence` has no Criteria types or rules |
| `EntityManager.getCriteriaBuilder()` → `EntityManager.createQuery(CriteriaQuery)` | 0 observed in A+B; probe currently produces 0 links | **Missing:** `jpa-query-reads/writes` take `jpql_reads/jpql_writes` from argument 0, so a `CriteriaQuery` object is not a JPQL string | `support/jvm/jakarta/persistence` (gap 1) |
| `CriteriaUpdate` / `CriteriaDelete` via `EntityManager.createQuery` | 0 observed in A+B; probe currently produces 0 links | **Missing:** no write direction for Criteria update/delete arguments | `support/jvm/jakarta/persistence` (gap 1) |

A temporary probe with `EntityManager`, `CriteriaQuery<Fruit>`, `CriteriaUpdate<Fruit>`, `merge` and `refresh` produced only the `Fruit -MAPS_TO-> Fruit` table mapping and zero table read/write links for the Criteria and CRUD calls.

## Ranked gaps

| Rank | Area | Missing form (frequency A+B) | Current support folder | First bounded task candidate |
|---:|---|---|---|---|
| 1 | Criteria | `EntityManager.createQuery(CriteriaQuery/CriteriaUpdate/CriteriaDelete)` and genericless Criteria roots: 0 real corpus sites, 1 Criteria site in B covered only by generic-type fallback | `support/jvm/jakarta/persistence` (no Criteria rule); `support/jvm/data/hibernate` only generic fallback | Add Criteria read/write resolution for JPA `createQuery` arguments |
| 2 | EntityManager CRUD | `merge` (write) and `refresh` (read): 0 corpus sites; all 20 observed EntityManager CRUD calls are already covered | `support/jvm/jakarta/persistence` | Add `merge`/`refresh` to the entity write/read rules and example |
| 3 | JPQL | Hibernate Reactive `Session.createQuery("jpql")` without result class: 0 corpus sites; all observed JPQL sites are covered | `support/jvm/data/hibernate` | Parse a string argument to `createQuery` as JPQL while keeping class/name fallbacks |
| 4 | Entity mappings | `@SecondaryTable`, `@CollectionTable`/`@ElementCollection`: 0 corpus sites; all 37 observed entity→table links are covered | `support/jvm/jakarta/persistence` | Add extra-table and collection-table `MAPS_TO` rules |

1. **Criteria API direct rules (first candidate).**  
   Goal: `EntityManager.getCriteriaBuilder().createQuery(Fruit.class)` plus `em.createQuery(cq)` gives `READS` for `fruit`, and `CriteriaUpdate`/`CriteriaDelete` give `WRITES`, without requiring a pre-declared `CriteriaQuery<Fruit>` variable type.  
   Folders: `support/jvm/jakarta/persistence/{rules.yaml,library.yaml,example/}`; if the rules engine cannot guard argument type against a JPQL string, add the type guard in `src/languages/java/sql/sql_pieces.blood` or `src/link/rules/rules.blood` (no framework name in `src/`).  
   Input:
   ```java
   CriteriaQuery<Fruit> cq = em.getCriteriaBuilder().createQuery(Fruit.class);
   cq.from(Fruit.class);
   em.createQuery(cq).getResultList();
   CriteriaUpdate<Fruit> cu = em.getCriteriaBuilder().createCriteriaUpdate(Fruit.class);
   em.createQuery(cu).executeUpdate();
   ```
   Output: `criteria -READS-> fruit`, `criteriaUpdate -WRITES-> fruit`.  
   Edge cases: `CriteriaQuery<?>` or unknown entity gives nothing; `em.createQuery("UPDATE Fruit ...")` stays JPQL and unchanged; `EntityManager.createNamedQuery` unchanged; Hibernate Reactive `createQuery(cq)` keeps its generic fallback.  
   Proof sketch: add both methods and the negative untyped query to the Jakarta Persistence support example; the current probe has only the `MAPS_TO` link, after the rule both expected links appear and the negative produces no link. Run the support example and its expected graph comparison.

2. **EntityManager `merge` and `refresh`.**  
   Goal: `em.merge(fruit)` gives `WRITES` to the entity table; `em.refresh(fruit)` gives `READS`; unknown/untyped arguments and plain (non-entity) arguments give no link.  
   Folders: `support/jvm/jakarta/persistence/{rules.yaml,example/}`.  
   Input: `void save(Fruit f) { em.merge(f); }` and `void reload(Fruit f) { em.refresh(f); }`.  
   Output: `save -WRITES-> fruit`, `reload -READS-> fruit`.  
   Edge cases: `javax.persistence.EntityManager` mirrors the rule; `remove(getReference(...))` keeps both read and write; `Plain` argument stays unresolved, not a guessed table.  
   Proof sketch: extend the support example's `EntityDao` with `merge`/`refresh` and negative plain/untyped calls; the current temporary probe produces zero links for both calls, and the expected graph after the rule must show exactly one write and one read plus no extra links for negatives.

3. **Hibernate Reactive JPQL string without a result class.**  
   Goal: `session.createQuery("from Fruit").getResultList()` gives `READS` for `fruit` (and the stateless-session equivalent), while existing `createQuery("from Fruit", Fruit.class)` and `createQuery(CriteriaQuery<Fruit>)` stay correct.  
   Folders: `support/jvm/data/hibernate/{rules.yaml,example/}`.  
   Input: `sf.withSession(s -> s.createQuery("from Fruit").getResultList())`.  
   Output: `queryString -READS-> Fruit`.  
   Edge cases: entity name in string resolves through the declaring file; unknown entity gives nothing; query result class argument still works; Criteria generic argument still works; `createNamedQuery` name resolution unchanged.  
   Proof sketch: add a no-result-class query and an unknown-entity negative to the Hibernate Reactive example; the current rule uses `named_reads` on argument 0, so the positive currently has no table link while the existing result-class example is green. After parsing a string argument with JPQL, expect one read for the positive, zero for the negative, and the existing expected lines unchanged.

4. **JPA secondary and collection tables.**  
   Goal: `@SecondaryTable(name = "extra")` on an entity adds `MAPS_TO` from the entity to `extra`; `@ElementCollection @CollectionTable(name = "tags")` on a field adds `MAPS_TO` to `tags`; the entity's own table mapping remains.  
   Folders: `support/jvm/jakarta/persistence/{rules.yaml,example/}`.  
   Input:
   ```java
   @Entity
   @SecondaryTable(name = "extra")
   class Fruit {
       @ElementCollection
       @CollectionTable(name = "tags")
       List<String> tags;
   }
   ```
   Output: `Fruit -MAPS_TO-> fruit`, `Fruit -MAPS_TO-> extra`, `Fruit -MAPS_TO-> tags` (exact own-table name follows existing `@Entity`/`@Table` rules).  
   Edge cases: `@Table(name = "...")` still wins for the primary table; an unnamed `@CollectionTable` gives no guessed name; `@JoinTable` behavior and Spring snake-case default are unchanged; a non-entity class gives nothing.  
   Proof sketch: add both annotations and an unnamed negative to the Jakarta Persistence support example; the temporary probe currently gives no link for `extra` or `tags`. After the rules, compare the support example expected graph and confirm exactly the two additional `MAPS_TO` links.

## Open

- Only these two public Java projects were available; zero-frequency gaps (Criteria writes, `merge`/`refresh`, secondary/collection tables, Hibernate Reactive JPQL strings) were confirmed with a temporary probe, not with another real repository. Measure again on larger Java data projects before prioritizing beyond these ranks.
- `orm.xml` XML mappings, Hibernate-specific `org.hibernate.annotations.*` forms, Spring Data derived query methods, generated REST Data endpoints, Hibernate Search annotations and SQL scripts are outside this bounded count.
- B's Jakarta Data `@Query` update and repository operations are currently covered by simple-name rules in `support/jvm/spring/data/rules.yaml` (6 linked repository/query operations); no dedicated `support/jvm/jakarta/data/` folder exists. This is an ownership gap, not a missing link in these corpora.
- Column and relationship annotations are counted in Entity mappings but intentionally have no column or foreign-key node/link, so they are not ranked as missing table mappings.
- Panache entity/repository operations are covered by `support/jvm/quarkus/panache` and were not mixed into the EntityManager count.
