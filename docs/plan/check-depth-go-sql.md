# Depth check: Go database/sql, pgx and sqlx

Checked 2026-12-31. Scope: query calls, transactions and row handles of `database/sql`,
`github.com/jackc/pgx` (v4 and v5 with `pgxpool`) and `github.com/jmoiron/sqlx`.

Evidence is read-only:
- local public Go projects: `chi`, `golang-echo-realworld-example-app` and
  `golang-gin-realworld-example-app`;
- existing Go fixtures: `support/go/std/sql/example/`, `support/go/data/pgx/example/` and
  `examples/go-sql-package/`;
- three temporary Go probe modules (not committed) for forms absent from the fixtures.

None of the three local Go projects imports `database/sql`, `pgx` or `sqlx`, so repository
frequency for all three packages is zero. The frequency below is therefore fixture/probe
call-site frequency, not real-repository frequency; ranking uses coverage breadth and the
number of missing forms. No private repository or path is used.

## Commands used

```sh
# direct package imports and calls in the three public Go projects
for d in chi golang-echo-realworld-example-app golang-gin-realworld-example-app; do
  git -C "$CORPORA/$d" grep -nE 'database/sql|jackc/pgx|jmoiron/sqlx' -- '*.go' | wc -l
done                                                                  # 0, 0, 0

# fixture query-call sites
grep -rhoE '\.(Query|QueryRow|Exec|Prepare)(Context)?\(' \
  support/go/std/sql/example/store.go | sort | uniq -c               # 19 hits, 3 decoys
grep -rhoE '\.(Query|QueryRow|Exec|Prepare)(Context)?\(' \
  examples/go-sql-package/lib/data/*.go | sort | uniq -c             # 9
grep -rhoE '\.(Query|QueryRow|Exec)(Context)?\(' \
  support/go/data/pgx/example/store.go | sort | uniq -c              # 17 hits, 3 decoys

# table links from indexed fixtures
./grafel index support/go/std/sql/example "$T/sql"
./grafel index support/go/data/pgx/example "$T/pgx"
./grafel index examples/go-sql-package "$T/gosqlpkg"
sqlite3 "$T/sql/graph.db" "select kind,count(*) from link where kind in (14,15) group by kind;"
sqlite3 "$T/pgx/graph.db" "select kind,count(*) from link where kind in (14,15) group by kind;"
sqlite3 "$T/gosqlpkg/graph.db" "select kind,count(*) from link where kind in (14,15) group by kind;"
```

A "site" is one method-call occurrence. A call can give zero, one or two links (`INSERT ...
SELECT` gives READ and WRITE). Decoy calls are calls on a local type, `net/url` or AWS that
must not produce a Go SQL table link.

## Counts

### Local real Go projects

| Package | Projects importing it (of 3) | Query call sites | Transaction call sites | Row call sites | Table links |
|---|---:|---:|---:|---:|---:|
| `database/sql` | 0 | 0 | 0 | 0 | 0 |
| `pgx` | 0 | 0 | 0 | 0 | 0 |
| `sqlx` | 0 | 0 | 0 | 0 | 0 |

`golang-gin-realworld-example-app` uses GORM and calls `db.DB()` only to set pool limits; it
has no direct SQL query, transaction or row call.

### database/sql

Current support folder: `support/go/std/sql/` (`about.yaml`, `library.yaml`, `rules.yaml`,
`example/`). Rules: `go-sql-reads` and `go-sql-writes`.

Fixture evidence: 28 grep hits = 25 real receiver sites + 3 decoys; 20 receiver sites produce
22 table links (two `INSERT ... SELECT` calls give both directions); 5 receiver sites
correctly stay unresolved (dynamic/variable SQL, init-assigned constant, field value,
ambiguous `template` import). Typed receivers covered: `*sql.DB`, `*sql.Tx`, `*sql.Conn`,
`*sql.Stmt`.

| Form | Area | Frequency (fixture / probe) | Current coverage | Support folder |
|---|---|---:|---|---|
| `Query`, `QueryContext`, `QueryRow`, `QueryRowContext`, `Exec`, `ExecContext`, `Prepare`, `PrepareContext` on typed `DB`/`Tx`/`Conn`/`Stmt` | query | 20 fixture receiver sites (5 unresolved); 22 links | Covered. SQL literals, same-package constants, module constants and `fmt.Sprintf`/concatenated SQL find tables; schema is removed. | `support/go/std/sql/` |
| Decoy calls (`LocalStore.Query`, `URL.Query`, `dynamodb.Query`) | query | 3 fixture sites; 0 links | Covered negative. | `support/go/std/sql/` |
| Typed `*sql.Tx` methods (`Tx.Query`, `Tx.Exec`, ...) | transaction | 1 fixture site + 2 probe calls; 3 links | Covered as receiver type; an explicitly typed parameter/field works. | `support/go/std/sql/` |
| `sql.Open` / `sql.OpenDB` assigned to a local | query | 1 probe site; 0 links | Missing. Package function returns no local type. | `support/go/std/sql/` |
| `db.Begin` / `db.BeginTx` assigned to a local `tx` | transaction | 2 probe sites; 0 links | Missing. `library.yaml` names the result type, but the Go linker does not propagate library call results into locals. | `support/go/std/sql/` |
| `db.Conn(ctx)` assigned to a local `conn` | transaction/query | 1 probe site; 0 links | Missing; typed `*sql.Conn` parameters work (`ConnWrite`). | `support/go/std/sql/` |
| `Rows` handle: `Next`, `Scan`, `Close`, `Err`, `Columns` after local `Query` | rows | 1 probe query site; 5 row-method calls; query table link found, row methods unresolved | Partial. The `Query` table link is found; row handle type is missing. | `support/go/std/sql/` |
| `Row.Scan` after `QueryRow` | rows | 1 fixture site (`outside ext:?.Scan`) + 1 probe site; row table link found | Partial. The `QueryRow` table link is found; `Scan` has no receiver type. | `support/go/std/sql/` |
| `Prepare` result `Stmt` used later | query | 1 probe site; `Prepare` table link found | Partial. SQL is linked at the `Prepare` call; the returned `Stmt` local has no type, so later `stmt.Query()` calls cannot be linked as method calls. | `support/go/std/sql/` |

First bounded task candidate for this framework: the shared local-result typing task in ranked
gap 2 (first for `sql.Open`/`OpenDB`, `Begin`/`BeginTx`, `Conn` and `Prepare` results), then
the row-handle task in ranked gap 3.

### pgx

Current support folder: `support/go/data/pgx/` (`about.yaml`, `library.yaml`, `rules.yaml`,
`example/`). Rules: `pgx-sql-reads` and `pgx-sql-writes` for v4 and v5 `Conn`, `Tx`, `Pool`
and `pgxpool.Pool`.

Fixture evidence: 17 grep hits = 14 real receiver sites + 3 decoys; 12 receiver sites produce
14 table links (two `INSERT ... SELECT` calls give both directions); 2 receiver sites correctly
stay unresolved (variable SQL); 3 decoys produce no link. Typed receivers covered: `*pgx.Conn`,
`*pgx.Tx`, `*pgxpool.Pool` and the v4 equivalents.

| Form | Area | Frequency (fixture / probe) | Current coverage | Support folder |
|---|---|---:|---|---|
| `Query`, `QueryRow`, `Exec` on typed `Conn`/`Tx`/`Pool`/`pgxpool.Pool` (v4 and v5) | query | 12 fixture receiver sites (2 unresolved); 14 links | Covered. Literal SQL, constants and formatted SQL find tables. | `support/go/data/pgx/` |
| Decoy calls (`LocalStore.Query`, `URL.Query`, `dynamodb.Query`) | query | 3 fixture sites; 0 links | Covered negative. | `support/go/data/pgx/` |
| Typed `*pgx.Tx` methods (`Tx.Exec`) | transaction | 1 fixture site; 1 write link | Covered as receiver type; an explicitly typed parameter works. | `support/go/data/pgx/` |
| `pgx.Connect` / `pgxpool.New` assigned to a local | query | 2 probe sites; 0 links | Missing. Package functions have no result entries and Go does not type locals from library calls. | `support/go/data/pgx/` |
| `pool.Acquire(ctx)` assigned to a local, then `c.Query` | query/transaction | 1 probe site; 0 links | Missing. `*pgxpool.Conn` is not in `library.yaml`; `Acquire` result is unknown. | `support/go/data/pgx/` |
| `conn.Begin` / `pool.Begin` assigned to a local `tx`, then `tx.Exec` | transaction | 2 probe sites; 0 links | Missing. `Begin`/`BeginTx` are absent from `library.yaml` and library results do not reach locals. | `support/go/data/pgx/` |
| `Rows` handle: `Next`, `Scan`, `Close`, `Values` after local `Query` | rows | 1 probe query site; 4 row-method calls; query table link found, row methods unresolved | Partial. `Query` table link is found; row handle has no type. | `support/go/data/pgx/` |
| `Row.Scan` after `QueryRow` | rows | 1 probe site; row table link found, `Scan` unresolved | Partial. | `support/go/data/pgx/` |
| `Batch.Queue` SQL and `SendBatch` | query | 1 probe site; 0 table links | Missing. SQL passed to `Queue` is not read. | `support/go/data/pgx/` |
| `CopyFrom` table identifier | query/write | 0 fixture/probe sites (API form, not in local fixtures) | Missing. Table argument is not linked. | `support/go/data/pgx/` |

First bounded task candidate for this framework: ranked gap 2 (shared local-result typing with
the pgx constructor, `Begin`/`BeginTx` and `Acquire` entries), then ranked gap 4 for batch and
`CopyFrom`.

### sqlx

Current support folder: none. There is no `support/go/data/sqlx/` and no generated
`rules/go/data-sqlx.json`. All sqlx calls are library calls with no `receiver_types` rule, so
all query, transaction and row forms produce 0 table links.

Fixture evidence: 0 sqlx fixtures and 0 calls in the local projects. Probe evidence: 15 calls
(11 query calls, 1 constructor, 1 `Beginx`, 2 row-handle calls); 0 links.

| Form | Area | Frequency (probe) | Current coverage | Support folder |
|---|---|---:|---|---|
| `Get`, `Select`, `Query`, `Queryx`, `QueryRow`, `QueryRowx`, `Exec`, `NamedExec`, `NamedQuery`, `Prepare`, `Preparex` on typed `*sqlx.DB`/`Tx`/`Conn`/`Stmt` | query | 11 query calls; 0 links | Missing (no support folder, no rules, no library types). | none; expected `support/go/data/sqlx/` |
| `sqlx.Connect` / `ConnectContext` / `Open` / `MustConnect` assigned to local | query | 1 constructor call; 0 links | Missing; also needs shared local-result typing. | none; expected `support/go/data/sqlx/` |
| `Begin` / `Beginx` / `MustBegin` assigned to local `tx`, then `tx.Get`/`tx.Select`/`tx.NamedExec` | transaction | 4 transaction sites (1 `Beginx` + 3 `Tx` query calls); 0 links | Missing; typed `*sqlx.Tx` receiver rules also absent and local `Beginx` needs result typing. | none; expected `support/go/data/sqlx/` |
| `Rows.StructScan` / `SliceScan` / `MapScan` / `Next`, `Row.Scan` / `StructScan` / `SliceScan` / `MapScan` | rows | 2 row-handle calls; 0 links | Missing; no sqlx row types and needs local-result typing. | none; expected `support/go/data/sqlx/` |
| Named placeholders (`:name`) and `sqlx.In` expansion | query | 2 probe calls (`NamedExec`, `NamedQuery`); 0 links | Missing; verify `:name` placeholder handling in the SQL parser when rules are added. | none; expected `support/go/data/sqlx/` |

First bounded task candidate for this framework: ranked gap 1 (new `support/go/data/sqlx/`
with typed query rules and an example). Local constructors/transactions/rows then use ranked
gaps 2 and 3; ranked gap 5 covers the remaining sqlx transaction/row proof.

## Ranked gaps

1. **sqlx: add the missing support folder for typed SQL queries.**
   - Frequency: 15 probe calls, 0 table links; 11 are query calls on typed `*sqlx.DB`,
     `*sqlx.Tx` and `*sqlx.Stmt`. Local real-project frequency is 0 because no project imports
     sqlx.
   - Bounded task candidate: add `support/go/data/sqlx/{about,library,rules}.yaml` and
     `support/go/data/sqlx/example/`; rules for `Get`, `Select`, `Query`, `Queryx`,
     `QueryRow`, `QueryRowx`, `Exec`, `NamedExec`, `NamedQuery`, `Prepare`, `Preparex` on
     `github.com/jmoiron/sqlx.DB`, `Tx`, `Conn`, `Stmt`; emit shared `READS`/`WRITES` tables
     through existing `sql_reads`/`sql_writes`.
   - Proof sketch: `Get`/`Select` on a typed DB field and a typed `*sqlx.Tx` parameter link
     their tables; `NamedExec`/`NamedQuery` link their tables; a local non-sqlx `Store.Get`
     and a dynamic SQL argument give no link; `support/go/data/sqlx/example/` passes, build
     tables stay clean, and the probe's typed query sites link with no wrong links.

2. **Go: library call results do not reach local variables (constructors and transactions).**
   - Frequency: 11 probe handoff sites with 0 links: `database/sql` `Open`, `Begin`,
     `BeginTx`, `Conn` (4); `pgx` `Connect`, `pgxpool.New`, `Acquire`, `conn.Begin`,
     `pool.Begin` (5); `sqlx` `ConnectContext` and `Beginx` (2 more probe sites). Existing
     `support/go/std/sql/library.yaml` already names `Begin -> Tx`, `BeginTx -> Tx`,
     `Conn -> Conn`, `Prepare -> Stmt`, but the Go linker ignores library method results.
     `support/go/data/pgx/library.yaml` also lacks `Begin`/`BeginTx`/`Acquire` and the
     `pgxpool.Conn` type.
   - Bounded task candidate: in `src/languages/go/` make a local initialised by a library
     function/method call take the result type from `rules/go/library.json` (including
     `(T, error)` assignments); add the missing constructor and transaction entries to
     `support/go/std/sql/library.yaml` and `support/go/data/pgx/library.yaml`; add
     `database/sql` and `pgx` fixture functions.
   - Proof sketch: typed `tx, _ := db.Begin()` then `tx.Query("select * from t")` gives
     `READS t`; `BeginTx`, `Conn`, `pgx.Connect` + `conn.Query`, `pgxpool.New` + `pool.Query`,
     `pool.Acquire` + `c.Query` all link; a dynamic result or unknown return stays unresolved;
     existing typed-parameter fixtures are unchanged; `--edit` matches a fresh index.
   - Edge cases: explicit `var tx *sql.Tx` and project helper returns keep working; only
     known library result text is used, never a guessed type; a library call with no result
     entry gives no link.

3. **Go: row handles returned by `Query`/`QueryRow` have no type.**
   - Frequency: 14 row-handle calls in fixtures/probes (database/sql 7, pgx 5, sqlx 2) with
     0 resolved row-method targets; query/query-row table links already exist (database/sql
     1 fixture + 2 probe row links, pgx 2 probe row links).
   - Bounded task candidate: after gap 2, add `Rows`/`Row` result entries to
     `support/go/std/sql/library.yaml` and `support/go/data/pgx/library.yaml` (`Query ->
     Rows`, `QueryRow -> Row`, `Queryx -> sqlx.Rows`, `QueryRowx -> sqlx.Row` for sqlx), so
     `rows.Next`, `rows.Scan`, `rows.Close`, `rows.Values` and `row.Scan` receive their
     library receiver type; keep table links on the query call and avoid duplicate links.
   - Proof sketch: `rows, _ := db.Query("select * from t"); rows.Scan(&x)` keeps `READS t`
     and resolves `outside ext:database/sql.Rows.Scan`; `db.QueryRow(...).Scan` resolves
     `database/sql.Row.Scan`; pgx rows and `StructScan` follow; a project type's own `Scan`
     still links to the project method; an unknown receiver stays `outside ?`.

4. **pgx: `Batch.Queue` SQL and `CopyFrom` table writes are not linked.**
   - Frequency: 1 probe `Batch.Queue` site, 0 table links; `CopyFrom` is an API form not
     present in local fixtures or probe, so observed frequency 0 (lower confidence).
   - Bounded task candidate: extend `support/go/data/pgx/rules.yaml` and the Go call data for
     `Batch.Queue` string SQL and `CopyFrom` table identifiers; link `Queue` SQL through the
     existing `pgx-sql-reads`/`pgx-sql-writes` parser and `CopyFrom` as `WRITES` on the table.
   - Proof sketch: `b.Queue("insert into t values (1)")` gives `WRITES t` at the Queue line
     for the enclosing function; multiple queued statements each link their tables; a
     dynamic queue argument gives no link; `conn.CopyFrom(ctx, pgx.Identifier{"public","t"},
     ...)` gives `WRITES t`; a non-pgx `Queue` method stays ordinary; dedupe with query links.

5. **sqlx: follow-up transaction, row and named-query forms after gaps 1–3.**
   - Frequency: probe has 4 transaction sites (1 `Beginx` + 3 `Tx` query methods), 2
     row-handle calls and 2 named-placeholder calls, all 0 links; no local project uses them.
   - Bounded task candidate: extend `support/go/data/sqlx/example/` and rules for
     `Begin`/`Beginx`/`MustBegin`, typed `*sqlx.Tx` queries, `Rows.StructScan`/`SliceScan`/
     `MapScan`/`Next`, `Row.Scan`/`StructScan`/`SliceScan`/`MapScan`, and verify or add
     `:name` placeholder support in the shared SQL text reader.
   - Proof sketch: `tx, _ := db.Beginx(); tx.Get(&v, "select * from t")` gives `READS t`;
     `rows, _ := db.Queryx(...); rows.StructScan(&v)` keeps `READS` and resolves
     `sqlx.Rows.StructScan`; `NamedExec` with `:name` links its table; a `:name` value inside
     a string literal or a non-sqlx named method gives no table; `--edit` matches a fresh
     index.
