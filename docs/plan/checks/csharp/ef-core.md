# Check on EF Core depth: one public C# repository

Checked 2026-12-31 against one public reference repository at commit `f75cb1d` (547 tracked `.cs` files). It is the only C# repository present. "True" is read from source (`git grep`, latest EF Core snapshots and by reading the migration and configuration files), never from grafel. No private repository name or path is used.

Counting rules:
- Production model configuration excludes generated migration files (`*.Designer.cs`) and excludes snapshot code as a model source. Snapshots are read only as a second statement of the current model; the current model itself is counted from contexts, `DbSet` properties, entity configuration classes and explicit `ToTable`/`HasKey` calls.
- Current model tables: 18 model table entries in the four latest `*ModelSnapshot.cs` files, 17 distinct table names because `IntegrationEventLog` is shared by two contexts. Graph table nodes are shared by name.
- Relationships: current model `HasOne` associations (12: 6 app, 6 ASP.NET Identity base) plus one owned entity (`OwnsOne`). Navigation properties are counted as source forms when they are not a separate relationship.
- Fluent configuration: calls in the 8 `IEntityTypeConfiguration<T>` classes, 4 `OnModelCreating` overrides and the one model-builder extension in the production model, excluding generic C# API calls outside model setup. Attributes are listed separately because they are not fluent calls.
- Migrations: the 11 `: Migration` classes and their `Up`/`Down` bodies. `Designer.cs` files (11) are generated companions and are not source truth; the 4 snapshots are the current model statement. Every `migrationBuilder.*` call counts, including sequence and schema operations.
- Keys: current model keys in the latest snapshots (18 table entries, 22 key columns), plus key conventions and explicit `HasKey` calls in source. A migration `table.PrimaryKey` is counted separately as the migration form of the same key.

## Commands (every number)

```sh
. tools/env.sh
E=<public reference checkout>
T=<temporary output directory>
GRAFEL_METRICS=0 ./grafel index "$E" "$T/ef-core"

git -C "$E" rev-parse --short HEAD                                      # f75cb1d
git -C "$E" ls-files '*.cs' | wc -l                                      # 547
git -C "$E" grep -nE 'class .*: *(DbContext|IdentityDbContext)' -- '*.cs' | wc -l  # 4
git -C "$E" grep -nE 'DbSet<' -- '*.cs' | grep -vE 'Migrations/|Designer|Snapshot' | wc -l  # 8
git -C "$E" grep -nE '\.Set<[^>]+>\(' -- '*.cs' | grep -vE 'Migrations/|Designer|Snapshot' | wc -l  # 3
git -C "$E" grep -nE 'class .*EntityTypeConfiguration' -- '*.cs' | wc -l # 8
git -C "$E" grep -nE '\.ApplyConfiguration\(' -- '*.cs' | wc -l          # 8
git -C "$E" grep -nE '\.ToTable\("' -- '*.cs' | grep -vE 'Migrations/|Designer|Snapshot' | wc -l  # 9
git -C "$E" grep -nE '\.HasKey\(' -- '*.cs' | grep -vE 'Migrations/|Designer|Snapshot' | wc -l  # 1
git -C "$E" grep -nE '\[Key\]' -- '*.cs' | wc -l                         # 0
git -C "$E" grep -nE '\[Required\]' -- 'src/Catalog.API/Model/*.cs' 'src/Ordering.Domain/AggregatesModel/**/*.cs' 'src/Ordering.Infrastructure/Idempotency/ClientRequest.cs' 'src/Webhooks.API/Model/WebhookSubscription.cs' 'src/IntegrationEventLogEF/IntegrationEventLogEntry.cs' | wc -l  # 13
git -C "$E" grep -nE '\[NotMapped\]' -- 'src/Catalog.API/Model/*.cs' 'src/Ordering.Domain/AggregatesModel/**/*.cs' 'src/Ordering.Infrastructure/Idempotency/ClientRequest.cs' 'src/Webhooks.API/Model/WebhookSubscription.cs' 'src/IntegrationEventLogEF/IntegrationEventLogEntry.cs' | wc -l  # 2
git -C "$E" ls-files '*Migrations/*.cs' | grep -vE 'Designer.cs|Snapshot.cs' | wc -l  # 11
git -C "$E" ls-files '*Migrations/*.Designer.cs' | wc -l                 # 11
git -C "$E" ls-files '*ModelSnapshot.cs' | wc -l                         # 4
git -C "$E" grep -nE 'migrationBuilder\.[A-Za-z]+\(' -- '*Migrations/*.cs' | grep -vE 'Designer.cs|Snapshot.cs' | wc -l  # 110
git -C "$E" grep -nE 'table\.PrimaryKey\(' -- '*Migrations/*.cs' | grep -vE 'Designer|Snapshot' | wc -l  # 22 (20 Up + 2 Down)
git -C "$E" grep -nE 'table\.ForeignKey\(' -- '*Migrations/*.cs' | grep -vE 'Designer|Snapshot' | wc -l  # 14 (all Up)
git -C "$E" grep -nE 'b\.HasKey\(' -- '*ModelSnapshot.cs' | wc -l       # 18
git -C "$E" grep -nE 'b\.HasOne\(' -- '*ModelSnapshot.cs' | wc -l       # 12

sqlite3 "$T/ef-core/graph.db" "select count(*) from node where kind=9;"  # 17
sqlite3 "$T/ef-core/graph.db" "select count(*) from link l join node d on d.id=l.dst where l.kind=9 and d.kind=9;"  # 18
sqlite3 "$T/ef-core/graph.db" "select l.kind,count(*) from link l join node d on d.id=l.dst where d.kind=9 and l.kind in (14,15) group by l.kind;"  # 14|26, 15|12
sqlite3 "$T/ef-core/graph.db" "select key,value,count(*) from fact group by key,value order by count(*) desc limit 5;"  # only calls left out and operation
```

Detailed form counts were made by parsing the `Configure`/`OnModelCreating`/model-extension bodies (79 fluent calls in 13 production files) and the 11 `Up`/`Down` bodies (110 operations: 68 Up, 42 Down). The graph has no node, link or fact for EF Core relationships, keys or migrations; the only EF semantics in it are table nodes, `MAPS_TO`, `READS` and `WRITES`.

## Counts

### DbContext and DbSet

| Form | True | Found | Missing | Wrong | Current support folder |
|---|---:|---:|---:|---:|---|
| Context classes (`DbContext` 3, `IdentityDbContext<T>` 1) | 4 | 4 | 0 | 0 | `support/csharp/data/entity-framework/` + `support/csharp/web/identity/` |
| Direct `DbSet<T>` properties (3 Catalog, 4 Ordering, 1 Webhooks) | 8 | 8 table sources | 0 | 0 | `support/csharp/data/entity-framework/` |
| Inherited Identity base tables (`IdentityDbContext<ApplicationUser>`) | 7 | 7 table mappings | 0 | 0 | `support/csharp/web/identity/rules.yaml` |
| `Set<T>()` calls in queries/writes (3 sites) | 3 | 3 | 0 | 0 | `support/csharp/data/entity-framework/` (`library.yaml`, `ef.blood`) |
| Current table names | 17 | 17 | 0 | 0 | `support/csharp/data/entity-framework/` |
| Current model table mappings (`MAPS_TO`) | 18 | 18 | 0 | 0 | `support/csharp/data/entity-framework/` |
| EF query/write links (`READS` 26, `WRITES` 12) | 38 | 38 | 0 | 0 | `support/csharp/data/entity-framework/` |

All table names and mappings are correct: the graph has 17 distinct table nodes and 18 `MAPS_TO` links. `IntegrationEventLog` is one shared table for its two contexts; Identity contributes the 7 base tables and `ApplicationUser` contributes a second mapping to the shared `AspNetUsers` node. The 38 EF call links match the 26 reads and 12 writes read at the same commit. No table, mapping or read/write difference was found.

### Relationships

| Form | True | Found | Missing | Wrong | Current support folder |
|---|---:|---:|---:|---:|---|
| Current model foreign-key associations (6 app, 6 Identity base) | 12 | 0 | 12 | 0 | `support/csharp/data/entity-framework/` (tables only; no relationship emission) |
| Owned entity (`Order.OwnsOne(Address)`) | 1 | 0 | 1 | 0 | none |
| App navigation properties (3 reference, 2 collection) | 5 | 0 | 5 | 0 | none |
| Explicit app relationship calls (`HasOne` 4, `WithMany` 4, `HasMany` 1, `WithOne` 1, `HasForeignKey` 2, `OnDelete` 1, `OwnsOne` 1) | 14 calls | 0 semantic facts | 14 calls | 0 | none |

App relationships are 5 explicit configurations (`CatalogItem` → `CatalogBrand`/`CatalogType`, `Buyer` → `PaymentMethods`, `Order` → `Buyer`/`PaymentMethod`) plus one convention collection (`Order` → `OrderItems`). The 6 Identity base associations cover `AspNetRoleClaims`→`AspNetRoles`, `AspNetUserClaims`/`AspNetUserLogins`/`AspNetUserRoles`/`AspNetUserTokens`→`AspNetUsers`, and `AspNetUserRoles`→`AspNetRoles`. Ownership is one same-table `OwnsOne` for `Order.Address`. The graph emits no relationship link or fact for any of the 13 current relationships.

### Fluent configuration

| Form | Calls | Current EF coverage |
|---|---:|---|
| `ToTable(...)` | 9 | Found 9: all explicit table names (one more app table uses the `DbSet` name) |
| `ApplyConfiguration(...)` | 8 | Found 8: all configuration classes are connected from `OnModelCreating`; table effects found |
| `Entity<T>(...)` | 2 | Found 2 target tables (`IntegrationEventLog`, `Subscriptions`); lambda bodies other than `ToTable` are ignored |
| `UseIntegrationEventLogs()` | 2 | Shared `IntegrationEventLog` table found once; context calls are not represented |
| `Property(...)` | 15 | Missing 15: no column facts |
| `HasMaxLength(...)` | 7 | Missing 7 |
| `Ignore(...)` | 4 | Missing 4 |
| `UseHiLo(...)` | 4 | Missing 4 |
| `HasIndex(...)` | 4 | Missing 4 |
| `HasColumnName(...)` | 3 | Missing 3 |
| `HasColumnType(...)` | 1 | Missing 1 |
| `HasConversion(...)` | 1 | Missing 1 |
| `IsUnique(...)` | 1 | Missing 1 |
| `IsRequired(...)` | 1 | Missing 1 |
| `HasKey(...)` | 1 | Missing 1 key fact (counted under Keys) |
| `HasPostgresExtension(...)` | 1 | Missing 1 |
| `HasDefaultSchema(...)` | 1 | Missing 1 |
| Relationship calls (`HasOne` 4, `WithMany` 4, `HasMany` 1, `WithOne` 1, `HasForeignKey` 2, `OnDelete` 1, `OwnsOne` 1) | 14 | Missing 14 semantic facts (counted under Relationships) |

There are 79 fluent calls in 13 production model files: 21 are recognized for table/configuration structure, 58 are missing as model facts (14 relationship calls, 1 key call, and 43 other calls). Separately, model data annotations are 15 lines: 13 `[Required]` and 2 `[NotMapped]`; no annotation is emitted as an EF model fact.

### Migrations

| Form | True | Found | Missing | Wrong | Current support folder |
|---|---:|---:|---:|---:|---|
| Migration classes (`: Migration`) | 11 | 0 EF migration facts (11 `Up` + 11 `Down` C# functions exist) | 11 | 0 | none for EF C# migrations; `support/data/sql/` only covers `.sql` scripts |
| Generated companions (`Designer.cs` / `ModelSnapshot.cs`) | 11 Designer / 4 Snapshot | 0 Designer (excluded as generated) / 4 Snapshot as generic C# files | n/a | 0 | none |
| `migrationBuilder.*` operations | 110 (68 Up, 42 Down) | 0 EF links/facts | 110 | 0 | none |
| `Up` `CreateTable` with primary key | 20 tables / 20 PK constraints / 24 key columns | 0 | 20 | 0 | none |
| Up foreign-key constraints in `CreateTable` | 14 | 0 | 14 | 0 | none |

Operation forms across Up and Down: `CreateTable` 22 (20 Up, 2 Down), `DropTable` 22 (2 Up, 20 Down), `CreateIndex` 19 (17 Up, 2 Down), `DropColumn` 12 (10 Up, 2 Down), `CreateSequence` 10 (7 Up, 3 Down), `DropSequence` 10 (3 Up, 7 Down), `Sql` 3 (2 Up, 1 Down), `DropIndex` 3 (2 Up, 1 Down), `DropForeignKey` 2 (Up), `AddForeignKey` 2 (Down), `RenameSequence` 2 (1 each), `AlterDatabase` 1 (Up), `EnsureSchema` 1 (Up), `InsertData` 1 (Down). The 4 snapshots restate the current model as 18 `ToTable` entries, 18 `HasKey` calls and 12 `HasOne` calls; current grafel obtains the same 17 distinct tables from production model code, not from snapshots. No EF migration operation emits a table, constraint or migration fact.

### Keys

| Form | True | Found | Missing | Wrong | Current support folder |
|---|---:|---:|---:|---:|---|
| Current model keys in latest snapshots (15 single-column, 3 composite) | 18 keys / 22 key columns | 0 key facts | 18 keys / 22 columns | 0 | `support/csharp/data/entity-framework/` (tables only); Identity folder emits tables only |
| Explicit `HasKey` source call | 1 call (applied in 2 contexts = 2 model keys) | 0 | 1 call / 2 keys | 0 | none |
| App convention `Id` keys (9 app tables) | 9 keys | 0 | 9 | 0 | none |
| Identity base keys (4 single, 3 composite) | 7 keys / 11 key columns | 0 | 7 keys / 11 columns | 0 | `support/csharp/web/identity/` tables only |
| `[Key]` attributes | 0 | 0 | 0 | 0 | n/a |
| Migration `CreateTable` primary keys | 20 Up constraints / 24 key columns | 0 | 20 / 24 | 0 | none |

The 22 current key columns are the 15 single-column keys plus `AspNetUserLogins(LoginProvider, ProviderKey)` (2), `AspNetUserRoles(UserId, RoleId)` (2), and `AspNetUserTokens(UserId, LoginProvider, Name)` (3). There is one explicit `builder.HasKey(e => e.EventId)` in the model-builder extension, invoked by two contexts. The graph currently records no key columns on any table node.

## Ranked gaps

Ordered by table-graph effect and boundedness first, then frequency. `DbContext`/`DbSet` itself has no open gap: all 4 contexts, 8 direct `DbSet` properties, 7 Identity base tables, 17 table names and 18 mappings are covered. The four gaps below are the missing EF Core forms.

1. **Relationship table links.** Frequency: 12 current foreign-key associations (6 app, 6 Identity base), 1 owned entity, 14 relationship fluent calls, 5 app navigation properties; graph has 0 relationship links. Current support folder: `support/csharp/data/entity-framework/` has `model.yaml`/`library.yaml` only; no relationship rule. First bounded task candidate: emit a child-table `READS` principal-table link (the existing table-to-table `READS` normal form used by SQL views) for explicit app `HasOne`/`HasMany` + `WithOne`/`WithMany` + optional `HasForeignKey`/`OnDelete`; include the 5 explicit app associations and leave Identity base, convention collections and owned entities for follow-up slices. Proof sketch: input `b.HasOne(o => o.Buyer).WithMany().HasForeignKey(o => o.BuyerId);` and `b.HasOne<PaymentMethod>().WithMany().HasForeignKey(o => o.PaymentId).OnDelete(DeleteBehavior.Restrict);` gives `orders -READS-> buyers` and `orders -READS-> paymentmethods`; before the change no table link exists, after the change both appear once. Edge cases: unknown target entity/table gives nothing; `WithOne()` inverse without a resolvable source table gives nothing; `HasOne` on a non-EF builder gives nothing; duplicate calls give one link per child/principal pair. Folders: `support/csharp/data/entity-framework/example/`, `src/languages/csharp/ef.blood`, `src/languages/csharp/link_nodes.blood`.

2. **EF migration current-table history.** Frequency: 11 migration classes, 110 `migrationBuilder.*` operations (68 Up, 42 Down), 20 Up `CreateTable` calls with 20 primary keys and 14 foreign keys; graph has 0 EF migration table facts. Current support folder: `support/csharp/data/entity-framework/` (none for migrations); `support/data/sql/` covers raw `.sql` only. First bounded task candidate: read migration folders in timestamp order and emit a migration-file `CREATES` link for each `Up` `CreateTable`; a later `DropTable` removes the earlier file link/table reference, never a table still supplied by the model; ignore `Down` and generated Designer/Snapshot files; leave indexes/columns/sequences for later. Proof sketch: migration `20230101_One.cs` `Up` creates `A`, `20230102_Two.cs` `Up` drops `A`, so no current `A` link; a third file with only `Down` creating `B` gives nothing, while `Up` creating `C` gives `C CREATES` table `C`. Edge cases: same table in two migration folders gives two file links to one shared table node; `DropTable` before create gives nothing; table also mapped by a context keeps its model mapping; unknown operation argument gives nothing. Folders: `support/csharp/data/entity-framework/example/`, `src/languages/csharp/` (new migration reader/step), plus existing `src/documents/sql/sql_script.blood` behavior as the reference, not a new support technology.

3. **EF key facts on table nodes.** Frequency: 18 current model keys / 22 key columns (15 single, 3 composite), 20 Up migration primary-key constraints / 24 key columns, 1 explicit `HasKey` source call, 9 app convention keys, 7 Identity base keys, 0 `[Key]` attributes; graph has 0 key facts. Current support folder: `support/csharp/data/entity-framework/` and `support/csharp/web/identity/` emit tables only. First bounded task candidate: emit a sorted `key` fact beside each current table node for explicit `HasKey` lambdas/strings and `Id`/`{Entity}Id` conventions; use Identity base rules for the 7 base keys (including the 3 composite keys); omit migration PKs in this first slice. Proof sketch: input `b.HasKey(x => new { x.LoginProvider, x.ProviderKey });` on `UserLogin` gives table `logins` fact `key LoginProvider,ProviderKey`; input `class Order { public int Id { get; set; } }` gives table `orders` fact `key Id`. Before the change both tables have no key fact; after the task these facts appear. Edge cases: `HasNoKey` gives no key; ambiguous conventions (`Id` and `OrderId` both present) give no guessed key; `[NotMapped]` or unknown property in a key gives nothing; composite key order follows the lambda/string order. Folders: `support/csharp/data/entity-framework/example/`, `support/csharp/web/identity/example/`, `src/languages/csharp/ef.blood`, `src/languages/csharp/link_rules.blood`.

4. **EF column and ignored-property facts.** Frequency: 43 other missing fluent calls (`Property` 15, `HasMaxLength` 7, `Ignore` 4, `UseHiLo` 4, `HasIndex` 4, `HasColumnName` 3, `HasColumnType` 1, `HasConversion` 1, `IsUnique` 1, `IsRequired` 1, `HasPostgresExtension` 1, `HasDefaultSchema` 1) plus 15 data annotations (13 `[Required]`, 2 `[NotMapped]`); graph has 0 column/index facts. Current support folder: `support/csharp/data/entity-framework/` has no column/index model form. First bounded task candidate: emit sorted `column` facts for `Property(...)` chains (`HasMaxLength`, `HasColumnName`, `HasColumnType`, `HasConversion`, `IsRequired`) and `Ignore`/`[NotMapped]` as `ignored`; cover the 32 relevant calls (15 Property + 7 HasMaxLength + 3 HasColumnName + 1 HasColumnType + 1 HasConversion + 1 IsRequired + 4 Ignore) and 15 annotations; leave indexes and provider helpers (`UseHiLo`, `HasPostgresExtension`, `HasDefaultSchema`) for later slices. Proof sketch: input `b.Property(x => x.Name).HasMaxLength(50).HasColumnName("name").IsRequired(); b.Ignore(x => x.Temp);` on table `items` gives `column name:string,50,required` and `ignored Temp`; before the change there are no column/ignored facts, after the change both appear. Edge cases: `[Required]`/`[NotMapped]` on a DTO that is not an entity gives nothing; non-EF builder gives nothing; `HasMaxLength` on an ignored/unknown property gives nothing; unknown property lambda gives nothing; duplicate chain calls merge to one fact. Folders: `support/csharp/data/entity-framework/example/`, `src/languages/csharp/ef.blood`, `src/languages/csharp/link_rules.blood`.

## Open

- Only one public C# repository is present, so other providers (`UseSqlServer`, SQLite), alternate keys, temporal tables, query filters, migrations in other layouts and team conventions are not counted. A second public EF Core repository is needed before rarer forms are ranked.
- `DbContext` registration calls (`AddDbContext` 2, `UseNpgsql` 2) are not mapping forms and are not counted here.
- Migration generated `Designer.cs` files are excluded from the graph (11 files), as are other generated/packed files; the 4 snapshots are present only as ordinary C# files.
- No program, support rule or example was changed by this check.
