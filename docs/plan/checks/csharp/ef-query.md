# Depth check: EF Core LINQ/raw SQL, Dapper and other C# data clients

Checked 2026-12-31 on the public eShop repository at `f75cb1d` (547 tracked
`.cs` files). It is the only C# repository present. Frequencies are source
counts in eShop; `0` means not used in this repository, not that the form does
not exist.

Counting rules:
- Count one occurrence per written call or query operator on an EF query chain,
  plus explicit EF reads and writes. In-memory LINQ over lists, projections over
  already-materialized results, migrations, designer files and comments are not
  counted. `ExecuteUpdateAsync`/`ExecuteDeleteAsync` are counted as writes when
  present.
- EF raw SQL means `FromSql`, `FromSqlRaw`, `FromSqlInterpolated`,
  `ExecuteSqlRaw`, `ExecuteSqlRawAsync`, `ExecuteSqlInterpolated`,
  `ExecuteSqlInterpolatedAsync`, `SqlQuery` and `SqlQueryRaw`.
- A form is covered when the fresh index has the expected function-to-datastore
  link for a real site; support coverage names the folder that gives the rule
  or library type. Links collapse repeated calls with the same function, table
  and direction (seed writes are the only collapse here).

Fresh index: 557 files, 2074 functions, 2417 calls; 17 datastore nodes (10
application tables and 7 ASP.NET Identity tables), 18 `MAPS_TO` links, 38
`READS`/`WRITES` links to tables (26 reads, 12 writes). The four links missing
in `docs/plan/checks/csharp/csharp.md` (`FindAsync<T>`, `context.Add`,
`Entry.Collection.LoadAsync`, `Entry.State`) and the seven Identity tables are
present now.

## Counts

### EF Core LINQ queries and explicit writes

All covered EF forms use `support/csharp/data/entity-framework/` (`model.yaml`,
`library.yaml`, `example/Shop.cs`), applied by `src/languages/csharp/ef.blood`;
the query operator signatures (`Where`, `ToListAsync`, ...) come from
`support/csharp/language/library-io-net.yaml` (`IQueryable<T>`).

| ID | Form | Count | Current coverage |
|---|---|---:|---|
| E1 | `Where` on `DbSet`/`IQueryable` | 14 | covered; entity-framework |
| E2 | `ToListAsync` | 12 | covered; entity-framework |
| E3 | `SingleOrDefaultAsync` | 7 | covered; entity-framework |
| E4 | `Include` | 5 | covered; entity-framework |
| E5 | `OrderBy` | 5 | covered; entity-framework |
| E6 | `Count()` / `LongCountAsync()` | 5 (3 + 2) | covered; entity-framework |
| E7 | `DbSet<T>.FindAsync` | 4 | covered; entity-framework |
| E8 | `Select` projection inside EF query | 4 | covered; entity-framework |
| E9 | `Skip` | 3 | covered; entity-framework |
| E10 | `Take` | 3 | covered; entity-framework |
| E11 | `Set<T>()` as query/write root | 3 (2 read, 1 write) | covered; entity-framework |
| E12 | `ToDictionaryAsync` | 2 | covered; entity-framework |
| E13 | `GroupBy` (two `g.Count()` projections) | 2 | covered; entity-framework |
| E14 | `Any()` | 1 | covered; entity-framework |
| E15 | `FirstOrDefaultAsync` | 1 | covered; entity-framework |
| E16 | `Single()` | 1 | covered; entity-framework |
| E17 | `Sum` inside EF projection | 1 | covered; entity-framework |
| E18 | `IQueryable<T>` cast / locally rebound query root (2 casts, 4 variables) | 2 | covered; entity-framework |
| E19 | `DbContext.FindAsync<T>()` | 1 | covered; entity-framework |
| E20 | `Entry(x).Collection(...).LoadAsync()` | 1 | covered; entity-framework |
| E21 | Explicit writes: `Add` family (`Add`, `AddAsync`, `AddRangeAsync`, `context.Add`, `Set<T>.Add`) | 9 | covered; entity-framework |
| E22 | Explicit writes: `Remove` family (`Remove`, `RemoveRange`, `context.Remove`) | 4 | covered; entity-framework |
| E23 | Explicit writes: `Update` | 1 | covered; entity-framework |
| E24 | `Entry(x).State = EntityState.Modified` | 1 | covered; entity-framework |
| E25 | `SaveChanges` / `SaveChangesAsync` | 14 | not a table link by design; no table is named by a save |
| E26 | `FromSql*`, `SqlQuery*`, `ExecuteSql*` raw SQL | 0 | `FromSql*` on a query root already links to the mapped entity table via `ef_expr_query_entity`; `Database.ExecuteSql*`/`SqlQuery*` have no rule; real form not used here |
| E27 | `ExecuteUpdateAsync` / `ExecuteDeleteAsync` | 0 | named in `model.yaml` writes, no library/example or real use |
| E28 | `AsNoTracking` / `AsNoTrackingWithIdentityResolution` | 0 | query-chain calls keep the query root and already link to the mapped table; no separate rule; real form not used here |

EF Core connection/transaction/migration forms are not table reads or writes:
`Database.OpenConnection`, `GetDbConnection`, `CurrentTransaction`,
`UseTransaction`, `CreateExecutionStrategy` (3), `BeginTransactionAsync` (2),
`MigrateAsync` and `NpgsqlConnection.ReloadTypes` occur on 9 lines (10
`Database.*` calls plus 1 cast/`ReloadTypes` call). `support/csharp/data/entity-framework/library.yaml`
does not describe `Database` or transaction types; the index makes no table
link for them.

### Dapper

Dapper is not used in eShop: 0 `PackageReference`, 0 `using Dapper`, 0 Dapper
calls. `Directory.Packages.props` has one central `PackageVersion Include="Dapper"`
lookalike, which is not a use.

| Form | Count | Current coverage |
|---|---:|---|
| `IDbConnection` query family (`Query`, `QueryAsync`, `QueryFirst`, `QueryFirstOrDefault`, `QueryFirstAsync`, `QueryFirstOrDefaultAsync`, `QuerySingle`, `QuerySingleOrDefault`, `QuerySingleAsync`, `QuerySingleOrDefaultAsync`, `QueryMultiple`, `QueryMultipleAsync`) | 0 | covered by `support/csharp/data/dapper/` (`rules.yaml`, `library.yaml`, `example/Store.cs`) |
| `IDbConnection` execute/delete family (`Execute`, `ExecuteAsync`) | 0 | covered by `support/csharp/data/dapper/` |
| `IDbConnection` scalar family (`ExecuteScalar`, `ExecuteScalarAsync`) | 0 | covered by `support/csharp/data/dapper/` |
| `NpgsqlConnection` as `IDbConnection` receiver | 0 | covered by `support/csharp/data/npgsql/library.yaml` (`extends: System.Data.IDbConnection`) plus Dapper rules |

The Dapper example covers constant and local SQL, a schema-only interpolation
hole, non-literal concatenation/builder SQL that must not link, read-and-write
in one statement, and Dapper on an `NpgsqlConnection`; all 16 methods are in
both the read and write rules and the SQL text chooses the table and direction.

### Marten

Marten is not used in eShop: 0 package references, 0 imports, 0 calls. Its
forms are covered by `support/csharp/data/marten/` (`rules.yaml`,
`library.yaml`, `example/Handlers.cs`):

| Form | Count | Current coverage |
|---|---:|---|
| Document reads `LoadAsync`, `LoadManyAsync`, `Query` | 0 | covered; marten rules (`mt_doc_<type>`) |
| Document writes `Store`, `Insert`, `Update`, `Delete` | 0 | covered; marten rules (`mt_doc_<type>`) |
| Event reads `FetchForWriting`, `FetchForExclusiveWriting`, `AggregateStreamAsync` | 0 | covered; marten rules (`mt_events:<type>`) |
| Event writes `Append`, `StartStream` | 0 | covered; marten rules (`mt_events:<type>`) |

### Npgsql direct (ADO.NET)

Npgsql is present through EF Core providers and `Aspire.Npgsql`; one file uses
the direct ADO.NET client (`OrderProcessor/Services/GracePeriodOrdersRepository.cs`):

| Form | Count | Current coverage |
|---|---:|---|
| `NpgsqlDataSource` injected / `CreateConnection()` | 1 source | `support/csharp/data/npgsql/library.yaml` describes the types/methods only |
| `NpgsqlConnection.CreateCommand()` | 1 | `support/csharp/data/npgsql/library.yaml` returns `NpgsqlCommand`; no `NpgsqlCommand` type entries |
| `NpgsqlCommand.CommandText = <SQL>` | 1 | no rule; SQL names `ordering.orders` (1 read, 0 writes) |
| `NpgsqlCommand.ExecuteReaderAsync` | 1 | no rule; 0 table links in the fresh index |
| `NpgsqlConnection.OpenAsync()` | 1 | library type only |
| `NpgsqlParameterCollection.AddWithValue` | 1 | no library entry |
| `Database.GetDbConnection()` cast to `NpgsqlConnection`, `ReloadTypes()` | 1 each | no rule; connection setup, not a table query |

`support/csharp/data/npgsql/` currently has `about.yaml` and `library.yaml` only
(`NpgsqlConnection` extends `System.Data.IDbConnection`; `CreateCommand`,
`OpenAsync`, `BeginTransaction*`; `NpgsqlDataSource` connection methods). There
is no `rules.yaml` or `example/`, and the direct SQL site has 0 links.

### StackExchange.Redis

Redis is used by one file, `Basket.API/Repositories/RedisBasketRepository.cs`;
the project references `Aspire.StackExchange.Redis` and has one global
`using StackExchange.Redis`. There is no support folder for Redis.

| Form | Count | Current coverage |
|---|---:|---|
| `IConnectionMultiplexer.GetDatabase()` | 1 | missing; no support folder, 0 links |
| `IDatabase.KeyDeleteAsync` | 1 | missing; no support folder, 0 links |
| `IDatabase.StringGetLeaseAsync` | 1 | missing; no support folder, 0 links |
| `IDatabase.StringSetAsync` | 1 | missing; no support folder, 0 links |
| `GetBasketKey` helper (`RedisKey.Append` on `/basket/` prefix) | 2 call sites + 1 definition | project call links exist; no Redis datastore link |

The fresh index has 17 datastore nodes, all EF tables; none is a Redis key or
store. The Redis repository has 0 `READS`/`WRITES` links.

### Other clients

No tracked package reference or code use was found for SQL Server
(`Microsoft.Data.SqlClient`, `System.Data.SqlClient`), MySQL (`MySqlConnector`),
MongoDB (`MongoDB.Driver`), Cosmos (`Microsoft.Azure.Cosmos`), Dapper add-ons,
LinqToDB, RepoDb, ServiceStack.OrmLite, SqlSugar or FreeSql. Wolverine is also
unused (0 mentions); it is messaging rather than a data client and is not
counted here.

## Ranked gaps

Ranked by real frequency and value for an accepted link. Counts are from the
fresh eShop index; all existing EF table links stay unchanged.

| Rank | Missing form | Frequency | Current support folder | First bounded task candidate |
|---:|---|---:|---|---|
| 1 | Npgsql direct `DbCommand` raw SQL (`CommandText` + `ExecuteReaderAsync`) | 1 query site, 1 read of `ordering.orders` | `support/csharp/data/npgsql/` (library only) | Link literal `NpgsqlCommand.CommandText` read/write SQL to tables |
| 2 | StackExchange.Redis `IDatabase` string-key operations | 1 file, 4 operations (1 get DB, 1 delete, 1 get, 1 set) | none; create `support/csharp/data/redis/` | Link Redis string-key reads/writes/deletes to the key prefix datastore |
| 3 | EF Core raw SQL (`FromSqlRaw`/`FromSqlInterpolated`/`ExecuteSqlRaw*`/`SqlQuery*`) | 0 | `support/csharp/data/entity-framework/` (no raw SQL methods or rules) | Add literal raw SQL read/write links; defer until a repository uses one |

### 1. Npgsql direct command SQL

- **Goal:** the caller of `ExecuteReaderAsync`/`ExecuteNonQueryAsync` gets the
  table named by the literal SQL assigned to that command's `CommandText`, with
  `READS` or `WRITES` and the command's line. This is the only real raw SQL query
  in eShop.
- **Bounded task candidate:** add `NpgsqlCommand` members and execution methods
  to `support/csharp/data/npgsql/library.yaml`, add
  `support/csharp/data/npgsql/rules.yaml` using the existing `sql_reads` /
  `sql_writes` takes, and add `support/csharp/data/npgsql/example/`. If rules
  cannot see a receiver-held `CommandText` assignment, add one narrow C# fact in
  `src/languages/csharp/` rather than a new framework word. `sql_reads` and
  `sql_writes` already work for all languages; no new word is needed unless the
  receiver text truly needs one.
- **Input and expected output:** create
  `NpgsqlDataSource dataSource`, `connection = dataSource.CreateConnection()`,
  `command = connection.CreateCommand()`,
  `command.CommandText = "SELECT \"Id\" FROM ordering.orders WHERE ..."`,
  then `await command.ExecuteReaderAsync(...)`. Expected:
  `GetConfirmedGracePeriodOrdersAsync -READS-> orders` at the execute call.
- **Must not link:** a parameter or concatenation with an unknown table hole
  (`"SELECT * FROM " + table` or `$"SELECT * FROM {table}"`); an unrelated
  `CommandText` never executed; `OpenAsync`, parameter binding and
  `ReloadTypes`; a `CommandText` that is not SQL; and a Dapper call on the same
  `NpgsqlConnection` (that stays with `support/csharp/data/dapper/`). A
  non-literal SQL write must not guess a write table.
- **Proof sketch:** add the support example with `expected/graph.txt`, run
  `python3 tools/examples.py csharp/data/npgsql`, run `$BLOOD check`, reindex
  eShop, and query the graph: the direct command adds
  `GetConfirmedGracePeriodOrdersAsync -READS-> ordering.orders` while the 38
  existing EF table links and the Dapper example output stay identical.

### 2. StackExchange.Redis string keys

- **Goal:** link `IDatabase` string-key reads, writes and deletes from the
  calling function to one shared datastore named by the worked-out key prefix
  (`/basket/` in eShop), not just to external calls.
- **Bounded task candidate:** create
  `support/csharp/data/redis/{about.yaml,library.yaml,rules.yaml,example/}` for
  `StackExchange.Redis.IConnectionMultiplexer`, `IDatabase`, `RedisKey` and the
  string-key methods. A narrow C# key-text step may be needed to follow the
  one-call `GetBasketKey` helper and the `RedisKey.Append` prefix. Keep this to
  the StackExchange.Redis client; do not add a shared rule word unless another
  language needs the same key text.
- **Input and expected output:** the `RedisBasketRepository` shape with
  `GetBasketKey(id)` returning `"/basket/" + id`; expected
  `GetBasketAsync -READS-> /basket/`,
  `UpdateBasketAsync -WRITES-> /basket/`, and
  `DeleteBasketAsync -WRITES-> /basket/` at the three Redis calls. The exact
  key-prefix node name can be settled by the example before the rule is added.
- **Must not link:** `redis.GetDatabase()` alone; a key built only from an
  unknown parameter with no literal prefix; JSON serialization and logging; a
  `StringSetAsync`/`KeyDeleteAsync` lookalike on a non-Redis receiver; hash/list
  Redis operations and pipelines outside the first slice. Calls to project
  helpers such as `GetBasketKey` stay ordinary `CALLS` links.
- **Proof sketch:** add the support example and its expected graph, run
  `python3 tools/examples.py csharp/data/redis`, run `$BLOOD check`, reindex
  eShop, and check the three Redis functions gain the datastore links while
  all 38 EF table links remain unchanged.

### 3. EF Core raw SQL (deferred, zero real uses)

- **Goal:** literal EF raw SQL read and write methods link their caller to the
  SQL tables (`FromSqlRaw("SELECT ... FROM \"Catalog\"")` reads `Catalog`;
  `Database.ExecuteSqlRaw("UPDATE orders SET ...")` writes `orders`).
- **Bounded task candidate:** add the `FromSqlRaw`, `FromSqlInterpolated`,
  `FromSql`, `SqlQuery`, `SqlQueryRaw`, `ExecuteSqlRaw`, `ExecuteSqlRawAsync`,
  `ExecuteSqlInterpolated`, `ExecuteSqlInterpolatedAsync` signatures to
  `support/csharp/data/entity-framework/library.yaml` and a rule using the
  existing `sql_reads`/`sql_writes` takes in
  `support/csharp/data/entity-framework/rules.yaml` (with an `example/`). Note
  `FromSql*` on a query root already links to the mapped table, so the rule
  must add the SQL-named table and `Database.ExecuteSql*`/`SqlQuery*` without
  duplicating that link. Do not open this task until a real repository uses one
  of these forms; frequency in eShop is 0.
- **Input and expected output:** a `DbContext` with `DbSet<CatalogItem>`;
  `context.CatalogItems.FromSqlRaw("SELECT * FROM \"Catalog\"")` gives
  `READS Catalog`; `context.Database.ExecuteSqlRaw("DELETE FROM orders")` gives
  `WRITES orders`. The model's `ToTable`/`DbSet` mapping still supplies the
  table name when it differs from the SQL name.
- **Must not link:** a raw SQL string built from a variable or an interpolated
  hole that leaves the table unknown; a non-SQL `ExecuteSqlRaw` argument; a
  `Database` raw query with no resolvable table; and `FromSql` on an entity
  that is not mapped in the EF model. `ReloadTypes`/connection setup is not a table read.
- **Proof sketch:** add the example with an `expected/graph.txt` containing both
  links and the negative cases, run
  `python3 tools/examples.py csharp/data/entity-framework`, run `$BLOOD check`,
  and confirm existing EF example output is unchanged.

### Not ranked

- **Dapper and Marten** have no real eShop use (0 calls) and their listed forms
  are already covered by `support/csharp/data/dapper/` and
  `support/csharp/data/marten/`; no gap to open from this repository.
- **EF `SaveChanges`/`SaveChangesAsync`** (14 calls) name no table by themselves
  and are not ranked as a table-link gap.
- **EF `Database.*` connection/transaction/migration** (9 lines, 10 calls plus
  `ReloadTypes`) has no table identity in this repository; modeling
  transactions or migrations needs a separate question and accepted answer.
- **EF tracked mutations** (`Entry(...).CurrentValues.SetValues`,
  `Entry(...).Property(...).IsModified` in `CatalogApi.UpdateItem`, 2 calls)
  are excluded by the explicit-write counting rule and are not ranked.
- **Other data clients** and `ExecuteUpdateAsync`/`ExecuteDeleteAsync`,
  `AsNoTracking*`, EF raw SQL have 0 eShop occurrences (raw SQL deferred above).

## Commands

```sh
E=<public eShop checkout at f75cb1d>
T=<temporary index folder>
git -C "$E" rev-parse --short HEAD                         # f75cb1d
git -C "$E" ls-files '*.cs' | wc -l                        # 547
git -C "$E" grep -nE '\.(FromSql|FromSqlRaw|FromSqlInterpolated|ExecuteSql|ExecuteSqlRaw|ExecuteSqlRawAsync|ExecuteSqlInterpolated|SqlQuery|SqlQueryRaw)\s*\(' -- '*.cs' | wc -l  # 0
git -C "$E" grep -nE 'PackageReference Include="(Dapper|Marten|Wolverine)"' -- '*.csproj' '*.props' | wc -l  # 0
git -C "$E" grep -nE 'NpgsqlConnection|CreateCommand|CommandText|ExecuteReader|NpgsqlDataSource|GetDbConnection|ReloadTypes' -- '*.cs' | wc -l  # 6
git -C "$E" grep -nE 'StackExchange\.Redis|IConnectionMultiplexer|IDatabase|GetDatabase|KeyDeleteAsync|StringGetLeaseAsync|StringSetAsync' -- '*.cs' | grep -v tests | wc -l  # 6
./grafel index "$E" "$T/eshop" --yes --one-process
sqlite3 "$T/eshop/graph.db" "select l.kind,count(*) from link l join node d on d.id=l.dst where l.kind in (14,15) and d.kind=9 group by l.kind;"  # 14|26, 15|12
sqlite3 "$T/eshop/graph.db" "select count(*) from node where kind=9;"  # 17
```

## Open

- Only eShop is present; no second C# repository was compared, and it has no
  Dapper, Marten or Wolverine use. The raw SQL EF candidate remains deferred
  until a repository exercises it.
- The Redis datastore node name (literal key prefix versus a normalized key
  pattern) needs a small decision in the support example; the rank-2 candidate
  is otherwise bounded to one client and one repository file pattern.
- EF `Database.*` transactions/migrations and tracked-object writes are counted
  but outside table query/write links; they need their own accepted-answer
  definition before implementation.
