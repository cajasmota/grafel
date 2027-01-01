# Check on real source: C# data depth (EF Core, LINQ, Dapper/data clients)

Checked 2026-12-31 against the public eShop sample repository at `f75cb1d` (read only, 547 `.cs` files).
"True" is counted from source with `git grep` and by reading; "Found" is counted from
`./grafel index` and SQL on `graph.db`. The sample has no Dapper or Marten package
reference, so their coverage is checked against the support examples, not this repository.

## Commands (every number)

`$E` is the read-only eShop checkout and `$OUT` is a temporary output folder.

```sh
. tools/env.sh
GRAFEL_METRICS=0 ./grafel index "$E" "$OUT/eshop"
E="$E"; DB="$OUT/eshop/graph.db"
git -C "$E" rev-parse --short HEAD                                             # f75cb1d
git -C "$E" ls-files '*.cs' | wc -l                                             # 547
git -C "$E" grep -nE 'class .*: *(Identity)?DbContext' -- '*.cs' | grep -vE 'Migrations|Test' | wc -l  # 4
git -C "$E" grep -nE 'public .*DbSet<' -- '*.cs' | grep -v Migrations | wc -l   # 8
sqlite3 "$DB" "select count(*) from node where kind=9;"                        # 17
sqlite3 "$DB" "select count(*) from link where kind=9;"                        # 18
sqlite3 "$DB" "select count(*) from link l join node d on d.id=l.dst where l.kind=14 and d.kind=9;"  # 26 READS
sqlite3 "$DB" "select count(*) from link l join node d on d.id=l.dst where l.kind=15 and d.kind=9;"  # 12 WRITES
git -C "$E" grep -nE 'HasOne|HasMany|WithOne|WithMany|HasForeignKey|OnDelete|OwnsOne' -- '*.cs' | grep -vE 'Migrations/|Designer\.cs' | wc -l  # 14 calls
git -C "$E" grep -nE 'IEntityTypeConfiguration<|[.]Entity<' -- '*.cs' | grep -vE 'Migrations/|Designer\.cs' | wc -l  # 10 config sites
git -C "$E" grep -nE 'ToTable\(' -- '*.cs' | grep -vE 'Designer\.cs|ModelSnapshot\.cs' | wc -l  # 9 app ToTable
git -C "$E" grep -hoE 'migrationBuilder\.[A-Za-z]+' -- '*Migrations/*.cs' | grep -v Designer | wc -l  # 133 operations
git -C "$E" grep -rhoE 'migrationBuilder\.[A-Za-z]+' -- '*.cs' | wc -l          # 133 builder calls
git -C "$E" grep -nE 'class .* : Migration' -- '*.cs' | wc -l                  # 11 migration classes
git -C "$E" grep -nE 'class .*ModelSnapshot : ModelSnapshot' -- '*.cs' | wc -l # 4 model snapshots
git -C "$E" grep -nE '<PackageReference Include="(Dapper|Marten)' -- '*.csproj' | wc -l # 0
git -C "$E" grep -nE 'CommandText|ExecuteReaderAsync|CreateCommand' -- 'src/OrderProcessor/Services/GracePeriodOrdersRepository.cs' | wc -l # 3
```

Counted by reading, without a command: the 6 configured relationships, the 76 fluent
configuration calls (9 `ToTable` + 67 other calls), the 60 EF LINQ operator
occurrences, and the 1 raw Npgsql SELECT.

## Counts

### EF Core DbContext/DbSet

| Form | True | Found | Missing | Support folder |
|---|---:|---:|---:|---|
| Context declarations (`DbContext`, `IdentityDbContext<T>`) | 4 | 4 contexts indexed | 0 | `support/csharp/data/entity-framework/`, `support/csharp/web/identity/` |
| `DbSet<T>` properties | 8 | 8 mapped | 0 | `support/csharp/data/entity-framework/` |
| Context tables (10 app + 7 Identity) | 17 | 17 nodes | 0 | `support/csharp/data/entity-framework/`, `support/csharp/web/identity/` |
| Entity/context `MAPS_TO` table links | 18 | 18 | 0 | `support/csharp/data/entity-framework/`, `support/csharp/web/identity/` |
| EF table `READS`/`WRITES` links | 38 (R 26, W 12) | 38 (R 26, W 12) | 0 | `support/csharp/data/entity-framework/` |

Frequency: 4 contexts, 8 `DbSet` properties, 17 tables and 38 call links. All observed
forms are covered: `DbSet` reads/writes, `FindAsync(id)`, `Set<T>()`, `Add`/`AddRangeAsync`,
`Remove`/`RemoveRange`, `Entry(x).Collection(...).LoadAsync()`, `Entry(x).State = Modified`,
`Entity<T>(...)` callbacks, `[Table]`, `ToTable`, and Identity's seven default tables.
No wrong table link was found.

### Relationships

| Form | True | Found | Missing | Support folder |
|---|---:|---:|---:|---|
| Configured navigation relationships (`HasOne`/`HasMany` chains) | 5 | 0 | 5 | none; only `ToTable` is read in `support/csharp/data/entity-framework/` |
| Owned relationship (`OwnsOne`) | 1 | 0 | 1 | none |
| Fluent relationship calls (`HasOne`, `HasMany`, `WithMany`, `WithOne`, `HasForeignKey`, `OnDelete`, `OwnsOne`) | 14 | 0 | 14 | none |

Frequency: 6 relationships in 3 entity configurations (CatalogItem→CatalogBrand,
CatalogItem→CatalogType, Buyer→PaymentMethods, Order→PaymentMethod, Order→Buyer,
Order owns Address). The graph has no relationship node, fact, or link kind for these;
only table nodes and reads/writes exist.

### Fluent config

| Form | True | Found | Missing | Support folder |
|---|---:|---:|---:|---|
| Configuration sites (`IEntityTypeConfiguration<T>`, inline `Entity<T>`) | 10 | 8 classes + 2 inline callbacks indexed | 0 | `support/csharp/data/entity-framework/` |
| `OnModelCreating` / `ApplyConfiguration` sites | 4 contexts; 8 `ApplyConfiguration` calls | contexts and calls indexed | 0 | `support/csharp/data/entity-framework/` |
| Table-name config (`ToTable`) | 9 app calls (+4 snapshot files) | 9 mapped to tables | 0 | `support/csharp/data/entity-framework/` |
| Other fluent calls (`Property`, `HasMaxLength`, `HasColumnType`, `HasColumnName`, `HasConversion`, `IsRequired`, `UseHiLo`, `Ignore`, `HasIndex`, `HasKey`, `IsUnique`, `HasDefaultSchema`) | 67 | 0 config facts | 67 | none; only `ToTable` and `[Table]` are read |

Frequency: 76 fluent calls across entity configurations and contexts. `ToTable`
(9) and table mapping work; property, column, index, key, conversion, sequence and
schema configuration is not represented in the graph.

### Migrations

| Form | True | Found | Missing | Support folder |
|---|---:|---:|---:|---|
| Migration classes (non-generated) | 11 | 11 C# files indexed | 11 have no migration facts | none |
| Model snapshots | 4 | 4 files indexed | 4 have no model facts | none |
| Generated `Designer.cs` files | 11 | 0 (left out as generated) | not expected | n/a |
| `migrationBuilder` operations | 133 (22 CreateTable, 22 DropTable, 19 CreateIndex, 12 AddColumn, 12 DropColumn, 11 AlterColumn, 10 CreateSequence, 10 DropSequence, 3 Sql, 3 DropIndex, 2 AddForeignKey, 2 DropForeignKey, 2 RenameSequence, 1 InsertData, 1 EnsureSchema, 1 AlterDatabase) | 0 | 133 | none |

Frequency: 133 migration calls in 11 migration files across 4 contexts (Catalog,
Identity, Ordering, Webhooks). Current table nodes (17) come from EF model/identity
rules and are correct; migration history operations and snapshot model details
are ignored.

### LINQ

| Form | True | Found | Missing | Support folder |
|---|---:|---:|---:|---|
| EF query operator occurrences | 60 | 60 collapse to table reads | 0 table links | `support/csharp/data/entity-framework/` (model), `support/csharp/language/library-io-net.yaml` |
| Operator breakdown | Where 14, Select 4, OrderBy 5, Include 5, ToListAsync 12, SingleOrDefaultAsync 7, FirstOrDefaultAsync 1, Skip 3, Take 3, GroupBy 2, LongCountAsync 2, ToDictionaryAsync 2 | same 60 occurrences | 0 table links | same; no per-operator facts |
| EF table `READS` from queries | 26 | 26 | 0 | `support/csharp/data/entity-framework/` |

Frequency: 60 EF query operator occurrences; all
26 query reads (including `Where`, `GroupBy`/`Select`, projections, `Include`,
`Skip`/`Take`, `LongCountAsync`, `ToDictionaryAsync`) are found on the right table.
`Include` is not a separate table read, by rule. No wrong table read was found.
No per-operator or query-shape facts are stored.

### Dapper/data clients

| Form | True | Found | Missing | Support folder |
|---|---:|---:|---:|---|
| Dapper package uses in sample | 0 | n/a | n/a | `support/csharp/data/dapper/` has a working support example (16 connection methods, literal SQL reads/writes) |
| Marten package uses in sample | 0 | n/a | n/a | `support/csharp/data/marten/` has a working support example (document and event-stream reads/writes) |
| Npgsql package references | 2 (EF provider) | n/a | n/a | `support/csharp/data/npgsql/` covers connection/data-source methods |
| Raw Npgsql ADO queries (`CreateConnection`, `CreateCommand`, literal `CommandText`, `ExecuteReaderAsync`) | 1 query (`GracePeriodOrdersRepository.GetConfirmedGracePeriodOrdersAsync`, `SELECT ... FROM ordering.orders`) | 0 table links | 1 `READS orders` | none; `Npgsql.NpgsqlCommand`/`IDbCommand` and literal `CommandText` SQL are not linked |

Frequency: Dapper and Marten are 0 in the only C# sample; Npgsql raw ADO has 1
real query and 3 client calls, missing its `READS orders` link. Dapper coverage is
present only in its support example; it handles literal SQL and leaves dynamic
SQL unresolved. Raw ADO command text, parameters and `ExecuteReaderAsync` are not
covered.

## Ranked gaps

### 1. Relationships — EF relationship facts on entity types

Goal: emit one bounded relationship fact per configured EF relationship, from the
source entity type to the target type or property, for `HasOne`, `HasMany`,
`WithMany`, `WithOne`, `OwnsOne`, with `HasForeignKey` and `OnDelete` as
sub-facts. Keep them as facts on existing type nodes (no new link kind) so later
steps can join entity tables without guessing.

Bounded task: extend `src/languages/csharp/ef.blood` and the EF example under
`support/csharp/data/entity-framework/example/`; read relationship calls from the
same saved syntax facts as `ToTable` and resolve the entity receiver from
`IEntityTypeConfiguration<T>`, `ModelBuilder.Entity<T>()`, `HasOne(x => x.Prop)`
and `HasOne<T>()`.

Proof sketch: input `builder.HasOne(ci => ci.CatalogBrand).WithMany();` and
`orderConfiguration.HasOne(o => o.Buyer).WithMany().HasForeignKey(o => o.BuyerId);`
and `orderConfiguration.OwnsOne(o => o.Address);` gives facts on `CatalogItem`
(target `CatalogBrand`), `Order` (target `Buyer`, FK `BuyerId`) and `Order` owned
`Address`. Edge cases: unknown target type or lambda property gives no fact; a
`HasOne<PaymentMethod>()` with only a generic argument uses that type; two
relationships between the same pair keep separate property facts; `WithMany()`
with no target does not invent a navigation; lookalike `HasOne` on a non-builder
receiver gives nothing. Proof command: index an example with the three inputs and
assert the entity facts/lines and no change to the eShop 17 tables, 18 maps and 38 reads/writes.

### 2. Dapper/data clients — raw ADO `CommandText` reads and writes

Goal: cover literal ADO command SQL on `IDbCommand`/`NpgsqlCommand` the same way
Dapper SQL is covered: a literal `command.CommandText` assigned or initialized
with `SELECT`/`INSERT`/`UPDATE`/`DELETE` gives `READS`/`WRITES` from the enclosing
function to the named shared table, at the command execution line.

Bounded task: add command/reader types and a small rule in
`support/csharp/data/npgsql/` (and/or reuse `support/csharp/data/dapper/rules.yaml`
SQL extraction), register the command library type, and add the raw ADO form to
the Npgsql/Dapper support example.

Proof sketch: input `var cmd = connection.CreateCommand(); cmd.CommandText = """
SELECT "Id" FROM ordering.orders WHERE ..."""; await cmd.ExecuteReaderAsync();`
gives `GetConfirmedGracePeriodOrdersAsync -READS-> orders`. Edge cases: an
interpolated or variable `CommandText` gives nothing; SQL in a non-executed
command still gives no link; `INSERT`/`UPDATE`/`DELETE` give `WRITES` in a
transaction or plain execute; `oracle.orders` keeps the table name normal form
without schema; a `DbCommand` from another provider stays unresolved; Dapper's
literal/dynamic cases stay unchanged. Proof: the sample's 1 missing raw Npgsql
read becomes 1 found read; Dapper and Marten examples unchanged.

### 3. Fluent config — property, column, index, key and conversion facts

Goal: record the remaining 67 fluent configuration calls as bounded facts on the
configured entity type or table (column name, max length, column type, conversion,
required, sequence, ignore, index/key, default schema), without changing table
nodes or existing table links.

Bounded task: extend the EF model parser in `src/languages/csharp/ef.blood`
using the existing `EntityTypeBuilder` receiver resolution, and add one example
case per form group under `support/csharp/data/entity-framework/example/`.

Proof sketch: input `orderConfiguration.Property(o => o.OrderStatus)
.HasConversion<string>().HasMaxLength(30);`,
`orderConfiguration.Property(o => o.PaymentId).HasColumnName("PaymentMethodId");`,
`orderConfiguration.Property(o => o.Id).UseHiLo("orderseq");` and
`builder.HasIndex(ci => ci.Name);` gives bounded facts on `Order`/`CatalogItem`
with literal names and numbers; the table mapping stays `orders` / `Catalog`.
Edge cases: string property names (`Property("_alias").HasColumnName("Alias")`)
keep the quoted name; lambda property resolution uses the entity type; unknown
property gives no fact; a non-literal argument or chained `HasColumnType` expression
gives no guessed value; `Ignore` records the ignored property but does not remove
a table. Proof: count the 9 `ToTable` + 67 other calls in the sample; after the
task the example shows each form and table links remain 17/18/38.

### 4. Migrations — EF migration operation facts

Goal: represent EF migration operations without polluting current table nodes:
for each non-generated `Migration` class, record literal `CreateTable`,
`DropTable`, `AddColumn`, `DropColumn`, `AlterColumn`, `CreateIndex`,
`DropIndex`, `AddForeignKey`, `DropForeignKey`, `CreateSequence`, `DropSequence`,
`RenameSequence`, `Sql`, `EnsureSchema`, `AlterDatabase` and `InsertData` calls
as bounded facts on the migration file/class, with table name only when literal.

Bounded task: add a small migration reader/summary in
`src/languages/csharp/ef.blood` (or a new helper beside it), skip `Designer.cs`
and `ModelSnapshot.cs`, and add a migration example under
`support/csharp/data/entity-framework/example/`.

Proof sketch: input a `Migration` with `Up` calling
`migrationBuilder.CreateTable(name: "orders", ...)` and
`migrationBuilder.CreateIndex(...)` and `Down` calling `DropTable("orders")`
gives one migration fact set on the migration class (`CreateTable orders`,
`CreateIndex`, `DropTable orders` in `Down`), while the current table node set
stays unchanged (no extra historical table nodes). Edge cases: literal table
names only; named argument `name:` and positional first argument both work;
`AlterColumn`/`AddColumn` name the table via the second/`table:` argument; `Sql`
with no literal table records no table; Designer and snapshots are skipped; a
`Migration` subclass without builder calls gives an empty fact set; `Down` drops
do not delete the current table node. Proof: sample has 11 migrations and 133
builder calls; example shows each operation family and graph table count remains
17.

### 5. LINQ — optional query-shape facts

Goal: keep all 60 EF query operator occurrences covered for table reads, and
optionally record distinct operator forms on the existing `READS` link or table
node (`Where`, `Select`, `GroupBy`, `Include`, `Skip`, `Take`, terminal form) so
query shape is queryable without changing table links.

Bounded task: add a narrow fact only if a question needs query shape; otherwise
add a regression example in `support/csharp/data/entity-framework/example/` for
local `IQueryable` reassignment, `LongCountAsync`, `ToDictionaryAsync` and
`Include`/`GroupBy`/`Select` chains.

Proof sketch: input `var root = (IQueryable<CatalogItem>)context.CatalogItems;
root = root.Where(...); await root.Include(x => x.CatalogBrand).OrderBy(...)
.Skip(...).Take(...).ToListAsync();` gives `READS Catalog` once, including a
probe with `LongCountAsync` and `ToDictionaryAsync`. Edge cases: in-memory
`Select`/`Where` on a `List` gives no EF table link; `Include` does not add a
second table; write terminals still give `WRITES`; unknown query receiver gives
nothing. Proof: sample shows 26 query reads and 60 EF operators with 0 missing
and no new nodes.

### 6. EF Core DbContext/DbSet — regression guard only

Goal: no implementation gap: the sample has 4 contexts, 8 `DbSet` properties,
17 tables, 18 mappings and 38 reads/writes, all found with no wrong table link.
Keep the existing forms as a regression baseline.

Bounded task: add one example line under
`support/csharp/data/entity-framework/example/` for `DbSet.FindAsync(id)` on a
`DbSet` property and `context.Set<T>().Add(...)` only if a new context form
needs guarding.

Proof sketch: input `context.CatalogItems.FindAsync(id)`,
`context.Orders.Add(order).Entity` and `context.Set<IntegrationEventLogEntry>()
.Add(entry)` gives `READS`/`WRITES` on the mapped tables; edge cases: a
non-context `DbSet`-like class gives nothing, `SaveChangesAsync` alone gives no
table write, and an unmapped entity type gives nothing. Proof: existing sample
counts stay 17 tables / 18 maps / 26 reads / 12 writes and the guard example
shows the two extra forms without adding tables.

## Open

- Only one public C# sample was available; Dapper and Marten have 0 uses there,
  so Dapper/Marten counts come from their support examples only. A second
  project with Dapper or Marten is still needed before trusting those counts.
- Migration facts and relationship facts have no existing graph normal form in
  the format document; candidates 1, 3 and 4 intentionally keep them as
  facts/metadata and do not propose a new link kind without a real consumer.
- `Designer.cs` files (11) are left out as generated; their `BuildTargetModel`
  bodies are not counted as migration operations.
