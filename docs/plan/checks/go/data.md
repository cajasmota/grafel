# Check: Go data clients depth

Checked 2026-12-31. This is a bounded check of real forms and current coverage for
Go data clients: database/sql, pgx, sqlx, GORM and ent.

## Scope and counting

The sample is:
- the support examples for database/sql (`support/go/std/sql/example` and
  `examples/go-sql-package`), pgx (`support/go/data/pgx/example`) and GORM
  (`support/go/data/gorm/example`);
- the two Go applications in the supplied corpus that use GORM (all indexed files,
  including tests).

No project in the sample imports sqlx or ent. No corpus project calls database/sql
or pgx directly; those two are counted from their support examples only. A frequency
of 0 below means "not observed in this bounded sample", not "not used in real
repositories". For sqlx and ent the listed forms are therefore API-family forms to
confirm in the first implementation task, not measured frequencies.

"Frequency" is the number of direct call sites or declarations in the sample.
"Coverage" is what the current support files and expected graphs produce. Current
support folders are named relative to `support/`; "none" means no folder exists.

## Counts

### database/sql

Support folder: `go/std/sql` (about.yaml, library.yaml, rules.yaml, example);
cross-package SQL constants are also shown by `examples/go-sql-package`.

| Form | Frequency | Current coverage | Support folder |
|---|---:|---|---|
| `DB.Query` / `DB.QueryContext` | 8 | Covered; SQL text gives READS/WRITES tables | `go/std/sql` |
| `DB.QueryRow` / `DB.QueryRowContext` | 2 | Covered; same SQL table rules | `go/std/sql` |
| `DB.Exec` / `DB.ExecContext` / `Conn.ExecContext` | 3 | Covered; SQL text gives READS/WRITES | `go/std/sql` |
| `DB.Prepare` / `DB.PrepareContext` | 2 | Covered; SQL text gives READS/WRITES and returns `database/sql.Stmt` | `go/std/sql` |
| `Tx.Query` | 1 | Covered; `Tx` is a known receiver and library type | `go/std/sql` |
| SQL text in another package: constant, alias, `init`-assigned var, or unknown field | 9 calls | Package constants/aliases resolve; an `init`-assigned var and an unknown field give no link | `go/std/sql` + `examples/go-sql-package` |
| Methods on values returned by `Begin`/`BeginTx` (`Tx`), `Conn` (`Conn`), `Prepare`/`PrepareContext` (`Stmt`) | 0 calls | Constructor return types are in the library; receiver methods and rules exist | `go/std/sql` |
| `Tx.Stmt` / `Tx.StmtContext` returning `*sql.Stmt` | 0 calls | Missing from `library.yaml`; a later query on the returned statement has no receiver type | `go/std/sql` |
| `Stmt.Query` / `Exec` after `Prepare` | 0 calls | Library and rules cover `database/sql.Stmt`; the example does not exercise a prepared statement reuse | `go/std/sql` |
| Non-database/sql receivers (`*LocalStore`, HTTP URL, DynamoDB) | 3 | Correctly ignored; no table links | `go/std/sql` |

The support example has 16 direct SQL call sites, 5 shared table nodes and 16
READS/WRITES links (12 reads, 4 writes). One call uses a mutable variable and
correctly gives no table; one `Exec` produces both a READ and a WRITE. The
cross-package example adds 9 calls and proves constants, package aliases, and
that an `init` assignment and an unknown field give no link.

### pgx

Support folder: `go/data/pgx` (about.yaml, library.yaml, rules.yaml, example).

| Form | Frequency | Current coverage | Support folder |
|---|---:|---|---|
| `pgx.Conn.Query` (v5) | 6 | Covered; SQL text gives READS/WRITES | `go/data/pgx` |
| `pgx.Conn.QueryRow` (v5) | 1 | Covered | `go/data/pgx` |
| `pgx.Conn.Exec` (v5) | 1 | Covered; one call produces READ and WRITE | `go/data/pgx` |
| `pgxpool.Pool` `QueryRow` / `Exec` / `Query` | 3 | Covered for v5 and v4 pool types | `go/data/pgx` |
| `pgx.Pool.Exec` typed receiver | 1 | Covered | `go/data/pgx` |
| `pgx.Tx.Exec` | 1 | Covered | `go/data/pgx` |
| `pgx/v4.Conn.Query` | 1 | Covered | `go/data/pgx` |
| `Conn.Begin` / `Conn.BeginTx` / `Pool.Begin` returning `Tx` | 0 calls | Missing from `library.yaml`; transactions created by `Begin` have no inferred `Tx` type | `go/data/pgx` |
| `Pool.Acquire` returning `*pgxpool.Conn`, and `pgxpool.Conn` query/exec methods | 0 calls | Missing; `pgxpool.Conn` is not a library type | `go/data/pgx` |
| `SendBatch` / `Batch.Queue` / `CopyFrom` | 0 calls | Missing; batch and copy calls do not reach SQL table extraction | `go/data/pgx` |
| Non-pgx receivers (`*LocalStore`, HTTP URL, DynamoDB) | 3 | Correctly ignored | `go/data/pgx` |

The support example has 14 direct pgx SQL call sites, 4 shared table nodes and
14 READS/WRITES links (10 reads, 4 writes). One mutable-variable query gives no
table, and one `Exec` produces both directions. The v4/v5 Conn, Tx and pool variants
in the example are found; `Begin`, `Acquire`, batch and copy forms are not present.

### sqlx

Support folder: none. `github.com/jmoiron/sqlx` is not in the library tables, and
no SQLx types or methods have rules. Current graph for the sample: 0 nodes and
0 links attributable to sqlx.

| Form | Frequency | Current coverage | Support folder |
|---|---:|---|---|
| `*sqlx.DB` / `*sqlx.Tx` `Get`, `Select`, `Queryx`, `QueryRowx`, `Exec` and `*Context` variants | 0 observed | Missing; query argument is after the destination for `Get`/`Select` only and first for `Queryx`/`QueryRowx`/`Exec` | none |
| `NamedExec`, `NamedQuery`, `BindNamed`, `Rebind` | 0 observed | Missing; named SQL and bind placeholders are not read | none |
| `Beginx`, `Preparex`, `Stmtx`, `sqlx.Conn` | 0 observed | Missing; transaction/statement wrapper types have no library entries | none |
| Plain `database/sql.DB` / `Tx` calls | 0 observed | Covered by `go/std/sql`; SQLx must not change these links | `go/std/sql` |

SQLx uses the same SQL text extraction as database/sql, but its wrapper types are
distinct from `database/sql.DB`/`Tx`, so the existing rules match none of its calls.

### GORM

Support folder: `go/data/gorm` (about.yaml, rules.yaml, example). The support
example and the two corpus applications together contain 20 mapped model types.

| Form | Frequency | Current coverage | Support folder |
|---|---:|---|---|
| Model with embedded `gorm.Model` or a `gorm:"..."` field tag | 20 types | Covered; each model gets `MAPS_TO` a shared table | `go/data/gorm` |
| Table naming: plural/snake, irregulars (`person` -> `people`), and `TableName()` override | 20 model/table names | Covered; expected table names match the samples | `go/data/gorm` |
| CRUD `Create`, `Save`, `Delete`, `Update`, `Updates` and `First`, `Find`, `Take`, `Last`, `Count`, `Scan` | 88 current links (53 reads, 35 writes) | Covered for model arguments and model chains through `Model`, `Where`, `Preload`, `Joins`, `Begin`, etc. | `go/data/gorm` |
| `Association("Field").Append` / `Replace` / `Delete` / `Find` / `Count` | 12 calls | Missing; no target table link, and many-to-many join tables are not decided | `go/data/gorm` |
| `FirstOrCreate` | 3 calls | Missing; not in the configured read/write method lists, and one call needs both READS and WRITES | `go/data/gorm` |
| Plain struct passed to GORM CRUD (no `gorm.Model`, no `gorm` tag) | 1 call (support example `SaveNote`) | Missing; plain structs are not registered as models, although GORM accepts them as models | `go/data/gorm` |
| `AutoMigrate` | 9 direct calls | Table mappings already exist; no missing table node in the sample | `go/data/gorm` |
| Raw SQL through `db.Raw` / `db.Exec` | 0 observed | Missing; GORM rules do not send raw SQL to the SQL table extractor | `go/data/gorm` |

The two corpus graphs currently have 5 and 7 tables, all mapped, with 33 and 44
READS/WRITES links respectively. Their model names include a tag-only model and
a model with no embedded `gorm.Model`, both found. The missing association calls
are the largest observed gap; `FirstOrCreate` is the next observed call form.

### ent

Support folder: none. No ent schema, `ent.Client`, `ent.Tx` or `ent.Query` type is
in the library tables, and no ent rules exist. Current graph for the sample: 0
nodes and 0 links attributable to ent.

| Form | Frequency | Current coverage | Support folder |
|---|---:|---|---|
| `ent.Schema` type, `Fields()`, `Edges()`, and explicit `entsql.Annotation{Table: ...}` | 0 observed | Missing; schema declarations do not create table nodes or `MAPS_TO` links | none |
| Generated client reads: `client.User.Query()...All/First/Count/Exist` | 0 observed | Missing; no query terminal maps to the schema table | none |
| Generated client writes: `Create().Save`, `UpdateOneID(...).Save`, `DeleteOneID(...).Exec` | 0 observed | Missing; no write terminal maps to the schema table | none |
| `client.Tx(ctx)` transaction client | 0 observed | Missing; transaction wrapper is not typed or linked | none |

ent models tables from schema types, not from struct fields embedded in a GORM
base. Table naming needs the schema type, plural default and explicit `entsql`
override; generated client calls then need the schema-to-table mapping to choose
the table.

## Ranked gaps

Ranked first by observed frequency, then by whether the candidate is one bounded
support/example change. The two library-absent gaps (sqlx, ent) are unobserved in
this sample and are ranked next; each first task must confirm its forms on a real
project.

| Rank | Technology | Missing form | Observed frequency | First bounded task candidate |
|---:|---|---|---:|---|
| 1 | GORM | `Association("...")` terminal calls | 12 | Map association field types to target tables and link `Append`/`Replace`/`Delete` to WRITES and `Find`/`Count` to READS |
| 2 | GORM | `FirstOrCreate` | 3 | Give one `FirstOrCreate` call both a READ and a WRITE to its model table |
| 3 | GORM | Plain struct used as a GORM model | 1 | Register a plain struct as a model only when it is passed to a GORM read/write call |
| 4 | sqlx | Positional `Get`/`Select`/`Queryx`/`QueryRowx`/`Exec` | 0 observed | Add `support/go/data/sqlx/` library and rules for DB/Tx positional methods, reusing SQL table extraction |
| 5 | ent | `ent.Schema` table mapping | 0 observed | Map schema types to tables, including plural default and explicit `entsql` table annotation |
| 6 | pgx | `Begin`/`BeginTx` and `Acquire` receiver types | 0 observed | Add transaction and acquired-connection methods/types to the existing pgx library and example |
| 7 | ent | Generated client read/write terminals | 0 observed | Link generated client query/create/update/delete terminals to the schema table |
| 8 | GORM | Raw `db.Raw` / `db.Exec` SQL | 0 observed | Send GORM raw SQL arguments through the existing SQL read/write extractor |
| 9 | database/sql | `Tx.Stmt` / `Tx.StmtContext` | 0 observed | Return `database/sql.Stmt` from these methods and prove statement reuse |
| 10 | pgx | `SendBatch` / `Batch.Queue` / `CopyFrom` | 0 observed | Link queued SQL and copied table arguments to READS/WRITES |

### 1. GORM association end links

Support folder: `go/data/gorm`. Code: `src/languages/go/tables.blood` (and
`support/go/data/gorm/rules.yaml` if a setting is needed). Input:

```go
type Article struct { gorm.Model; Tags []Tag }
type Tag struct { gorm.Model }
db.Model(&a).Association("Tags").Append(t)       // WRITES tags
db.Model(&a).Association("Tags").Find(&tags)     // READS tags
```

Output: the association terminal call links the function to `tags` in the right
direction. Edge cases: an unknown association name gives nothing; a scalar or
unrelated field gives nothing; many-to-many join table names are not guessed unless
an explicit join table is declared; a plain DTO is not treated as a model. Proof
sketch: extend the GORM support example with `Append`, `Replace`, `Delete`, `Find`
and `Count`, add an unknown-name and non-model negative case, then compare fresh
and edit graphs on the two corpus applications; only association links may appear.

### 2. GORM create-or-load (`FirstOrCreate`)

Support folder: `go/data/gorm`. Code: `src/languages/go/tables.blood` plus
`support/go/data/gorm/rules.yaml` and example. Input:
`db.Where("email = ?", e).FirstOrCreate(&user)`. Output: one `WRITES users` and
one `READS users` link from the calling function. Edge cases: `FirstOrInit` is a
read/initialization form and must not write; a call with an unknown model variable
gives nothing; a second call deduplicates per function/table/direction as other
GORM links do. Proof sketch: add both found and missing/negative cases to the GORM
example, assert both directions and one link per direction in `expected/graph.txt`,
and check that no other model call changes.

### 3. GORM plain-struct models

Support folder: `go/data/gorm`. Code: `src/languages/go/tables.blood` and the GORM
example. Input: `type Note struct{ Text string }`; `db.Save(&note)` gives
`SaveNote -WRITES-> notes`, while `type DTO struct{ Name string }` never passed
to GORM gives no table. Output: a plain struct becomes a model only when it is the
model argument of a GORM read/write method; ordinary structs stay unmapped. Edge
cases: `db.Scan(&dto)` still treats the argument as a scan target, not a model;
struct tags still work as before; a plain struct used only in a non-GORM call gives
nothing. Proof sketch: update the existing `SaveNote` case in the GORM example to
expect `notes`, keep `Plain` and the interface argument unresolved, and verify no
new table nodes appear for DTO structs in either corpus application.

### 4. sqlx positional query methods

New support folder: `support/go/data/sqlx/` (about.yaml, library.yaml, rules.yaml,
example). Input: `var db *sqlx.DB`; `db.Get(&u, "select * from users where id=$1", 1)`;
`db.Select(&us, "select * from users")`; `tx.Exec("delete from sessions where id=$1", id)`.
Output: `Get`/`Select`/`Queryx`/`QueryRowx` link READS and `Exec` links WRITES using
the SQL at the correct positional argument. Edge cases: `Get`/`Select` skip the
destination argument; named methods use argument 0; a plain struct receiver or
non-sqlx type gives nothing; existing database/sql links are unchanged. Proof
sketch: add one positive call per method to the new example, include a local
non-sqlx lookalike and a mutable query negative, run the support example, build
the tables with `tools/build.sh`, and confirm the new folder appears in `rules/go`
and limits stay clean.

### 5. ent schema table mapping

New support folder: `support/go/data/ent/`. Code: existing Go class/table rule if
it can express `model_base: ent.Schema`; otherwise a small schema declaration hook
in `src/languages/go/tables.blood`. Input: `type User struct { ent.Schema }` gives
`User -MAPS_TO-> users`; a schema with `entsql.Annotation{Table: "accounts"}` gives
`accounts` (explicit table wins); `type Group struct { ent.Schema }` gives `groups`.
Output: table nodes and `MAPS_TO` links for schema types only. Edge cases: a plain
struct not embedding `ent.Schema` gives nothing; an unrecognized annotation gives
no guessed table name; a schema with no fields still maps its plural table; table
names deduplicate as shared nodes. Proof sketch: add a new example with default,
plural irregular and explicit annotation schemas plus a plain lookalike; build
rules, run the example, and inspect the table nodes before adding client calls.

### 6. pgx transaction and acquired-connection methods

Support folder: `go/data/pgx`. Files: `library.yaml`, `rules.yaml`, `example`.
Input: `tx, _ := conn.Begin(ctx)` followed by `tx.Exec(ctx, "update users ...")`;
`ct, _ := pool.Acquire(ctx)` followed by `ct.Query(ctx, "select * from sessions")`.
Output: `Begin`/`BeginTx` return `Tx` and `Acquire` returns `pgxpool.Conn`; query
methods on those returned receivers link the SQL tables. Edge cases: an unknown
receiver still gives nothing; both v4 and v5 pool/conn types keep their names;
`Commit`/`Rollback` do not emit table links; no table link is guessed from a
failed type inference. Proof sketch: extend the pgx example with transaction and
acquired-connection cases for v5 and v4, keep the existing local/HTTP/Dynamo
negatives, and compare expected graphs.

### 7. ent generated client terminals

Support folder: `go/data/ent`. Code follows task 5's schema table mapping. Input:
`client.User.Query().Where(...).All(ctx)` gives READS `users`;
`client.User.Create().SetName(...).Save(ctx)` gives WRITES `users`;
`UpdateOneID(...).Save` and `DeleteOneID(...).Exec` give WRITES `users`. Output:
the calling function links the schema table for each terminal, preserving the
query-chain model type. Edge cases: `Count`/`Exist` are READS; `First`/`Only` are
READS; an unknown client schema or table gives nothing; a transaction client keeps
the same schema target; no link for intermediate `Query`/`Create` calls. Proof
sketch: add generated-client-shaped calls to the ent example, assert read and write
directions separately, include an unknown schema negative, and verify an edit
produces the same graph as a fresh index.

### 8. GORM raw SQL methods

Support folder: `go/data/gorm`. Files: `rules.yaml`, `example` (and a small hook in
Go linking if the generic rule cannot name the SQL argument). Input:
`db.Raw("select * from users where id = ?", id).Scan(&users)` and
`db.Exec("delete from sessions where id = ?", id)`. Output: the function READS
`users` and WRITES `sessions` respectively. Edge cases: a formatted or mutable SQL
string keeps the existing unknown/no-guess behavior; a non-GORM receiver with a
`Raw` method gives nothing; a raw query with a schema prefix shares the table
without its schema; duplicate tables per function are one link. Proof sketch: add
raw read/write and lookalike negative calls to the GORM example, check both table
directions and that existing model CRUD links are unchanged.

### 9. database/sql statement reuse

Support folder: `go/std/sql`. File: `library.yaml` and example. Input:
`stmt, _ := db.Prepare("select * from users where id = $1")`;
`txStmt := tx.Stmt(stmt)`; `txStmt.Query(id)`. Output: `Tx.Stmt` and
`Tx.StmtContext` return `database/sql.Stmt`, so the terminal `Query` links the
function READS `users`. Edge cases: `tx.Stmt` itself emits no table link; an unknown
statement gives nothing; `Prepare` already links its own SQL; `Tx` and `Stmt` rules
do not duplicate a link. Proof sketch: add the prepare/rebind/reuse chain to the
database/sql example, keep a non-sql lookalike negative, and verify the expected
graph adds only the terminal statement link.

### 10. pgx batch and copy table forms

Support folder: `go/data/pgx`. Code: library/rules plus SQL argument handling in
`src/languages/go/tables.blood` or the pgx rules. Input:
`b := &pgx.Batch{}; b.Queue("select * from users"); conn.SendBatch(ctx, b)` gives
READS `users`; `conn.CopyFrom(ctx, pgx.Identifier{"users"}, []string{"name"}, src)`
gives WRITES `users`. Output: each queued SQL statement and the copy table identifier
link the calling function to its table in the right direction. Edge cases: an
identifier with schema `public.users` reduces to `users`; an unknown identifier
expression gives nothing; an empty batch gives nothing; a batch query with a
mutable string gives no guessed table. Proof sketch: add a batch read, copy write
and lookalike local receiver negative to the pgx example; verify the batch queues
produce links, schemas are stripped, and existing Conn/Tx/pool links are unchanged.

## Open

- sqlx and ent have no code in the supplied sample; their tasks start with an
  example and must confirm frequency and real forms on a project before merge.
- Counts include test files in the corpus graphs; test fixture writes are current
  GORM links, not application-only counts.
- No private repository names or paths are used in this check.
