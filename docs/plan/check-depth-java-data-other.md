# Check on real forms: MyBatis and jOOQ (Java data, other)

Checked 2026-12-31 for the Java/JVM depth wave (epic T02). This is a bounded
inventory of MyBatis mappers/XML and jOOQ generated tables/DSL. No program,
support table or example was changed.

## Sample and counting rule

- Checked-in MyBatis sample: `examples/mybatis/` (one Java mapper interface, one
  XML mapper, three interface methods, two SQL statements). This is the sample
  used by `support/jvm/mybatis/files.yaml`.
- Current MyBatis support: `support/jvm/mybatis/about.yaml` and
  `support/jvm/mybatis/files.yaml`; generated table `rules/files/mybatis.json`.
  There is no `rules.yaml`, `library.yaml` or support `example/` there.
- Current jOOQ support: none. There is no `support/jvm/data/jooq/` folder and no
  `org.jooq` entry in the Java library or rule tables. The intended folder from
  `docs/plan/support-folders.md` is `support/jvm/data/jooq/`.
- Public corpora checked: `spring-petclinic` and `quarkus-quickstarts`. Both have
  0 files matching `org.mybatis`, `org.jooq`, `DSLContext`, `@Mapper` or
  `<mapper `. The offline workspace has no public jOOQ project, so the jOOQ
  frequency column below is **0 observed** in available samples, not a measured
  real-project frequency. The jOOQ forms are catalogued from the generated
  table/DSL API shape so the first candidates can be bounded; measure a mixed
  Java repository before treating jOOQ priority as a real-use count.
- Counting rule for MyBatis: one row per written form; frequency is occurrences
  in the checked-in sample plus occurrences in the two public corpora. For
  table links, one link per interface method, table and direction (helpers and
  callers are not counted separately). "Wrong" means a wrong table, method or
  direction.

## Commands

```sh
. tools/env.sh
T=/private/var/folders/6f/1pcqcm250bg1zc4w6yx1x5fm0000gn/T/opencode/T1179
GRAFEL_METRICS=0 ./grafel index examples/mybatis "$T/mybatis"
sqlite3 "$T/mybatis/graph.db" "select kind,count(*) from node group by kind order by kind;"
sqlite3 "$T/mybatis/graph.db" "select kind,count(*) from link group by kind order by kind;"
cat examples/mybatis/expected/graph.txt
for d in spring-petclinic quarkus-quickstarts; do
  git -C <public corpus> grep -lE 'org\.mybatis|org\.jooq|DSLContext|@Mapper|<mapper ' -- \
    '*.java' '*.xml' '*.gradle*' 'pom.xml' | wc -l
done
```

Observed from the commands: the MyBatis example has node kinds `0:1, 1:8, 2:2,
3:1, 4:3, 9:2` and link kinds `2:1, 14:2, 15:1`. Its XML has `<select>` 1,
`<update>` 1, `<insert>` 0, `<delete>` 0, `<sql>` 1, `<include>` 1, `<if>` 1,
`<where>` 1, `#{}` 2, `${}` 0. Both public corpora report 0 matching files.

## Counts

### MyBatis mappers/XML

| Form | Frequency (sample / public corpora) | Current coverage | Support folder |
|---|---:|---|---|
| XML `<select>` statement with `namespace` + `id` mapped to interface method | 1 / 0 | Covered: `OrderMapper.selectOpen -READS-> orders, customers` at the statement line; joins and schema prefix `sch.orders` lose the schema | `support/jvm/mybatis/files.yaml` (reader in `src/systems/files/`) |
| XML `<update>` statement | 1 / 0 | Covered: `OrderMapper.close -WRITES-> orders` | `support/jvm/mybatis/files.yaml` |
| XML `<insert>` and `<delete>` statements | 0 / 0 | Covered by the same rule (`at: [select, insert, update, delete]`) | `support/jvm/mybatis/files.yaml` |
| `<sql>` fragment expanded through `<include refid>` | 1 each / 0 | Covered: include text is substituted before SQL table extraction | `support/jvm/mybatis/files.yaml` |
| Dynamic `<where>` / `<if test>` nesting | 1 each / 0 | Covered: child text is included and parsed; condition attributes ignored | `support/jvm/mybatis/files.yaml` |
| `#{}` bind placeholder (and `${}` not a table) | 2 / 0 | Covered: value/placeholder gives no table name; `#{...}` is not a query parameter name | `support/jvm/mybatis/files.yaml` |
| Unmapped interface method (no statement `id`) | 1 / 0 | Covered as a negative: `OrderMapper.findAll` gets no table link | `support/jvm/mybatis/files.yaml` |
| Annotation SQL on mapper methods: `@Select`, `@Insert`, `@Update`, `@Delete` with a literal SQL text | 0 / 0 | Missing: no MyBatis rule; annotation vars already accept `take: sql_reads`/`sql_writes`, so a rule-only addition | `support/jvm/mybatis/rules.yaml` + `example/expected/` (loader requires it) |
| Provider annotations: `@SelectProvider`, `@InsertProvider`, `@UpdateProvider`, `@DeleteProvider` or dynamic SQL built in project methods | 0 / 0 | Missing; provider indirection must stay unresolved rather than guess | `support/jvm/mybatis/rules.yaml` (only after the literal-annotation task) |
| Nested selects in `<resultMap>`: `<association select="...">` / `<collection select="...">` | 0 / 0 | Missing: mapper reader only reads element text, not `select` attributes | `support/jvm/mybatis/files.yaml` / mapper reader change |
| MyBatis-Plus `BaseMapper<T>` CRUD (`selectById`, `insert`, `updateById`, `deleteById`) | 0 / 0 | Not covered; separate technology, not part of the XML mapper rule | new support folder if real use is confirmed |

True result for the checked-in sample: 3 table links (`selectOpen` reads `orders`
and `customers`; `close` writes `orders`), all 3 found, 0 missing (XML forms),
0 wrong. The missing MyBatis rows above have no occurrence in the sample or the
two public corpora, so their frequency is still to be measured before ranking
by use; they are listed because they are distinct real-writing forms of the
same framework.

### jOOQ generated tables/DSL

No jOOQ file exists in the available samples, so every frequency row is 0
observed; forms and expected links are counted from the generated-shape API
surface, not from a real project.

| Form | Frequency observed | Current coverage | Support folder |
|---|---:|---|---|
| Generated table class extending `TableImpl<...>` with `DSL.name("TABLE")` and `TableField` columns | 0 | Missing: the class is only an ordinary Java type; no `MAPS_TO` table node is made | `support/jvm/data/jooq/` (new) |
| Generated `Tables` / `Keys` constants and foreign keys (`Internal.createForeignKey(...)`) | 0 | Missing: no table constants or relations are modelled | `support/jvm/data/jooq/` (new) |
| DSL read: `DSLContext.selectFrom(TABLE)`, `select(...).from(TABLE)`, joins and `fetch*()` | 0 | Missing: no `org.jooq.DSLContext` / `org.jooq.Table` library types or call rules | `support/jvm/data/jooq/` (new) |
| DSL write: `insertInto(TABLE)`, `update(TABLE)`, `deleteFrom(TABLE)` with `execute()` | 0 | Missing: same; no `WRITES` link to a generated table | `support/jvm/data/jooq/` (new) |
| Literal table objects: `DSL.table("orders")`, `DSL.name("orders")` | 0 | Missing: no rule maps the literal argument to a shared table node | `support/jvm/data/jooq/` (new) |
| Raw SQL through DSL: `dsl.fetch("select ...")`, `dsl.execute("insert ...")` | 0 | Partial only: a complete literal DML argument can get the generic Java literal-SQL write link; reads are missing because `fetch`/`execute` are not in the raw JDBC/JPA callee list | `support/jvm/data/jooq/rules.yaml` + shared Java call rule if needed |
| Maven codegen configuration `jooq-codegen-maven` in `pom.xml` | 0 | Not modelled; no graph link expected until generated-table mapping exists | no folder needed for first task |

## Ranked gaps

Ranking is by boundedness and dependency: MyBatis XML is already covered; the
first new form should be the smallest rule-only addition, then the jOOQ
foundation before DSL links. Because the offline workspace has no jOOQ sample,
confirm real-project frequency for the jOOQ rows before opening more than the
first two tasks.

1. **MyBatis annotation SQL on mapper methods (smallest, rule-only candidate).**
   Goal: a mapper method with `@Select`, `@Insert`, `@Update` or `@Delete` and a
   literal SQL argument gets `READS`/`WRITES` to the tables of that SQL.
   Support: `support/jvm/mybatis/rules.yaml` with `support/jvm/mybatis/example/
   expected/graph.txt` (the loader refuses `rules.yaml` without `example/expected`);
   extend `examples/mybatis/` with one annotated mapper method beside the XML
   mapper. Input: `@Select("select id from orders where
   id = #{id}") Order find(Long id);` and `@Insert("insert into orders(id)
   values(#{id})") int add(Order o);`. Output: `OrderMapper.find -READS->
   orders` and `OrderMapper.add -WRITES-> orders`. Edge cases: `@Select("not
   sql")`, `@SelectProvider`, non-literal concatenation and an annotation on a
   non-mapper class give no table; `@Select` with `#{...}` still reads `orders`;
   the existing XML `OrderMapper.xml` links stay byte-identical. Proof sketch:
   add the annotated method to `examples/mybatis` (or a support example), run
   `tools/examples.py --write NAME` once, verify the new expected lines by
   reading the source, then add one negative method whose SQL names a table and
   assert it produces no link; `$BLOOD check` + the example proof. No new rule
   word expected: annotation vars already support `take: sql_reads` and
   `take: sql_writes`.
2. **jOOQ generated table names.** Goal: a generated Java class extending
   `org.jooq.impl.TableImpl` with `DSL.name("CUSTOMER")` maps `MAPS_TO` a shared
   table `CUSTOMER`; `TableField` columns do not become tables. Support: new
   `support/jvm/data/jooq/` (`about.yaml`, `library.yaml`, `rules.yaml`,
   `example/`). Input: `class Customer extends TableImpl<CustomerRecord> {
   public static final Customer CUSTOMER = new Customer(); ... }` with the
   constructor's `DSL.name("CUSTOMER")`. Output: `Customer -MAPS_TO-> CUSTOMER`
   (and `Order -MAPS_TO-> ORDERS`). Edge cases: a plain class named `Customer`
   gives no table; `DSL.name("ID")` on a `TableField` gives no table; alias
   constructors (`DSL.name("CUSTOMER")` plus alias) keep the table name; no
   guessed name from a class when the constructor has no literal. Proof sketch:
   create the folder example with one generated table, one plain lookalike, and
   one field literal; run only that example before/after; expected graph has
   the `MAPS_TO` lines and no ID/plain-class table lines. If the existing rule
   form cannot read the constructor literal from a superclass, split a small
   shared rule word task (documented in `docs/formats.md`, works for all
   languages) before this one.
3. **jOOQ DSL reads on generated tables.** Goal: `dsl.selectFrom(CUSTOMER)`,
   `dsl.select(...).from(ORDERS)`, `.join(CUSTOMER)` and terminal `.fetch()`
   produce `READS` from the enclosing method to each named generated table.
   Support: `support/jvm/data/jooq/library.yaml` + `rules.yaml` + `example/`
   (depends on task 2's `MAPS_TO` table names). Input: `dsl.selectFrom(CUSTOMER)
   .where(CUSTOMER.ID.eq(id)).fetch();` and `dsl.select(ORDERS.ID).from(ORDERS)
   .join(CUSTOMER).on(...).fetch();`. Output: `OrderRepository.find -READS->
   CUSTOMER`, `-READS-> ORDERS`. Edge cases: unknown table constant or
   non-jOOQ `selectFrom` gives no link; `DSL.table("orders")` literal is a
   separate form (only if its argument resolves); a lookup method name such as
   `findById` is not generated into a link; no table link for `fetch` alone.
   Proof sketch: support example with generated tables and two DSL methods;
   check expected graph lines and one negative method with a project
   `selectFrom(String)` call that produces no link.
4. **jOOQ DSL writes on generated tables.** Goal: `insertInto(ORDERS)`,
   `update(ORDERS)` and `deleteFrom(ORDERS)` give `WRITES` to the table
   resolved by task 2. Support: same `support/jvm/data/jooq/` folder. Input:
   `dsl.insertInto(ORDERS).set(...).execute();`, `dsl.update(ORDERS).set(...)
   .where(...).execute();`, `dsl.deleteFrom(ORDERS).where(...).execute();`.
   Output: `OrderRepository.save -WRITES-> ORDERS`, `delete -WRITES-> ORDERS`.
   Edge cases: chained `execute()` does not create a second link; unknown
   `ORDERS` receiver or `DSL.name("ID")` gives no table; `selectFrom` remains a
   read, not a write. Proof sketch: extend the task-2/3 example, write graph
   once, check direction/table/method lines, add a negative update on an
   unknown table constant.
5. **MyBatis nested selects and providers (lower; needs more than YAML).**
   Goal: only after tasks 1 and a real-repository count, `<association
   select="...">`/`<collection select="...">` resolve the named statement to
   the caller method's table links; provider annotations with non-literal SQL
   stay unresolved. Support: `support/jvm/mybatis/` mapper reader (`src/systems/
   files/scan.blood`/`rules.blood`) + example; do not guess provider method
   bodies. Input: a result map containing `<association property="x"
   select="selectCustomer" column="customer_id"/>`. Output: the statement the
   result map names is attributed, or a counted unresolved line when the `id`
   is absent. Edge cases: missing `select` id gives no link; cyclic result maps
   terminate; static text of `<association>` is not SQL. Proof sketch: extend
   `examples/mybatis` only after the reader change, compare expected graph and
   an edit-reindex check.

## Open

- Real-project frequency for jOOQ is not known from the offline workspace (0
  jOOQ files in the available corpora and examples); run this check on one
  public Java repository using MyBatis and one using jOOQ before ranking
  implementation beyond candidates 1 and 2.
- MyBatis annotation/provider and nested-select frequencies are also 0 in the
  available sample; candidate 1 is bounded by rule-only work and its proof can
  be added without changing the existing XML example's links.
