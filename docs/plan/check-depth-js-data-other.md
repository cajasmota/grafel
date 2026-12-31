# Check on real projects: Sequelize, Drizzle and Knex

Checked 2026-12-31 against the local public corpus, read only. The only public project present with any of
`sequelize`, `drizzle-orm` or `knex` in `package.json` is `fastify/demo` at `d4ee38f` (74 tracked files,
46 TypeScript files). It depends on `knex ^3.3.0`, `mysql2 ^3.23.1` and `postgrator ^8.0.0`; it has no
Sequelize or Drizzle dependency. No repository was fetched (network is off), so no real-use count is
claimed for Sequelize or Drizzle, and none is guessed from framework documentation.

Counts are by reading the source and by querying a fresh index:

```sh
. tools/env.sh
E=~/Developer/grafel-work/corpora/demo
T=/private/var/folders/6f/1pcqcm250bg1zc4w6yx1x5fm0000gn/T/opencode/T1199
./grafel index "$E" "$T/demo"
G="$T/demo/graph.db"
git -C "$E" rev-parse --short HEAD                                      # d4ee38f
git -C "$E" ls-files | wc -l                                            # 74
git -C "$E" ls-files '*.ts' | wc -l                                     # 46
git -C "$E" grep -nE '\bknex\b|\.from\(|\.join\(|\.transaction\(|\.raw\(' -- '*.ts'
sqlite3 "$G" "select kind,count(*) from node group by kind order by kind;"  # kind 9: 3
sqlite3 "$G" "select name,extra from node where kind=9 order by name;"
sqlite3 "$G" "select s.name,t.name,l.kind from link l join node s on s.id=l.src join node t on t.id=l.dst where t.kind=9 order by 1,2;"
```

One Knex query chain (from the client/table call through its final operation) is one query site. A chain
that touches several tables through `.join(...)` is one site but several table references. The query
sites below were counted by reading `src/plugins/app/{tasks,users}/*-repository.ts` and
`test/routes/api/{tasks,users}/*.test.ts`; the grep lists every candidate for that reading.

## Counts

### Framework, area, frequency and current coverage

| Framework | Area | Real forms observed | Frequency | Current support folder | Current coverage in graph |
|---|---|---|---:|---|---|
| Sequelize | schemas | none in local public corpus | 0 | none (`support/typescript/data/` has no `sequelize/`) | 0 |
| Sequelize | queries | none in local public corpus | 0 | none | 0 |
| Sequelize | migrations | none in local public corpus | 0 | none | 0 |
| Drizzle | schemas | none in local public corpus | 0 | none (`support/typescript/data/` has no `drizzle/`) | 0 |
| Drizzle | queries | none in local public corpus | 0 | none | 0 |
| Drizzle | migrations | none in local public corpus | 0 | none | 0 |
| Knex | schemas | no Knex schema-builder call; 5 tables are declared in separate plain SQL files | 0 schema-builder sites; 5 SQL tables | none (`support/typescript/data/` has no `knex/`); plain SQL files use `support/data/sql/` | 0 of 5 tables kept from the SQL migration scripts |
| Knex | queries | client/builder calls, fallback receiver, transaction receiver, `.from(...)`, `.join(...)` | 24 query sites / 26 table references (11 reads, 13 writes by site; production 11, tests 13) | none; generic `support/typescript/data/mysql2/` only matches `mysql2` `query`/`execute` receivers | 0 of 24 query sites; 0 of 26 table references; 0 Knex `READS`/`WRITES` links |
| Knex | migrations | no Knex migration API/`knexfile`; 5 forward and 5 undo SQL scripts run through Postgrator | 0 Knex migration sites; 5 `*.do.*.sql` + 5 `*.undo.*.sql` files | plain SQL files use `support/data/sql/files.yaml`; no Knex migration support | 0 of 5 current tables kept from SQL scripts (the 3 table nodes present are from raw mysql2 seed SQL, not migrations) |

### Observed Knex query forms

| Form | Production sites | Test sites | Total | Direction / tables |
|---|---:|---:|---:|---|
| `knex('t')`, `app.knex('t')`, `fastify.knex<T>('t')` table-call chain | 5 | 13 | 18 | mixed reads/writes; tasks, users |
| `(trx ?? knex)('t')` / `(trx ?? knex)<T>('t')` fallback receiver | 3 | 0 | 3 | 2 reads (`tasks`, `users`), 1 write (`tasks`) |
| `trx('t')` typed `trx: Knex` transaction receiver | 2 | 0 | 2 | read `roles` + joined `user_roles`, `users`; write `tasks` |
| `knex.select('*').from('tasks').stream()` table via `.from` | 1 | 0 | 1 | read `tasks` |
| **Total Knex query sites** | **11** | **13** | **24** | **26 table references: tasks 9R/9W, users 2R/4W, roles 1R, user_roles 1R** |

Operation frequencies inside those chains (production + tests): `.select` 6, `.first` 8, `.stream` 1,
`.insert` 5, `.update` 5, `.delete` 3. There are also 3 `fastify.knex.transaction(...)` call sites and
2 `knex.raw(...)` call sites (`SELECT 1` health check and a `count(*) OVER()` select expression); neither
names an application table by itself. Knex schema-builder methods (`createTable`, `alterTable`,
`dropTable`, `renameTable`, `createView`) and Knex migration configuration have 0 sites.

### Observed migration forms

| Form | Frequency | Source result | Graph result | Support folder |
|---|---:|---|---|---|
| Forward `CREATE TABLE` SQL scripts (`001.do.users.sql` ... `005.do.user_roles.sql`) | 5 files, 5 tables: `users`, `tasks`, `user_tasks`, `roles`, `user_roles` | current schema is 5 tables | 0 tables from these files | `support/data/sql/` |
| Undo `DROP TABLE IF EXISTS` SQL scripts (`001.undo.users.sql` ... `005.undo.user_roles.sql`) | 5 files, same 5 tables | rollback steps, not current drops | scanning all files as one sequence removes every forward table | `support/data/sql/` |
| Knex migration modules (`export async function up(knex)`, `down(knex)`, `knex.schema`) | 0 | none | 0 | none |
| Postgrator driver wiring `scripts/migrate.ts` | 1 file | selects the SQL files | no table link | none |

The 3 `kind=9` nodes in the graph are `roles`, `user_roles` and `users`, all with extra
`mysql2-sql-writes`; the 3 links are `seedUsers -WRITES->` those tables. They come from the raw
`INSERT INTO` statements in `scripts/seed-database.ts`, not from the migration files. `tasks` and
`user_tasks` have no datastore node at all.

## Ranked gaps

1. **Knex query builder table links (24 query sites, 26 table references missing).**
   Rank 1 because it is the largest real-use surface and every Knex query currently produces no table link.
   - **First bounded task candidate:** add a Knex support folder and follow the table argument of the client
     call through common builder methods so reads and writes become `READS`/`WRITES` links. Folders:
     `support/typescript/data/knex/{about,library,rules}.yaml`, `support/typescript/data/knex/example/`;
     use `src/systems/values/` or `src/languages/typescript/values/` only for the receiver/table follow the
     existing engine cannot already do. No framework name in shared code.
   - **Input:** `knex('tasks').select('*').where({id}).first()`,
     `(trx ?? knex)('users').update({password}).where({email})`,
     `knex.select('*').from('tasks').stream()`,
     `trx('roles').select('roles.name').join('user_roles', ...).join('users', ...)`.
   - **Expected:** `findById -READS-> tasks`, `updatePassword -WRITES-> users`,
     `createStream -READS-> tasks`, `findUserRolesByEmail -READS-> roles`,
     `findUserRolesByEmail -READS-> user_roles`, `findUserRolesByEmail -READS-> users`.
   - **Must not find:** `knex.raw('SELECT 1')` (no table), a dynamic table/variable name (unresolved, not
     guessed), `SHOW TABLES` from mysql2 (no static table), a non-Knex object named `knex` with no Knex
     type (nothing), and a read-only chain must not also emit a write. Method order (`.update(...).where(...)`
     as well as `.where(...).update(...)`) must still be a write.
   - **Proof sketch:** add `support/typescript/data/knex/example/` with all four receiver forms and negative
     lines; index the example and compare `graph.txt`; then rerun the public demo and check the 24 sites /
     26 table references become links with no link on the 2 raw calls or 3 transaction wrappers.

2. **Paired `.do`/`.undo` SQL migrations erase the current schema (5 create/drop pairs, 5 current tables missing from SQL).**
   Rank 2 because it affects all 5 tables of the only Knex project, even though the individual SQL script
   rules already exist in `support/data/sql/files.yaml`.
   - **First bounded task candidate:** treat a sibling `.undo` script as the rollback of its `.do` script,
     not as a later current-state `DROP`, while keeping ordinary forward-only create/drop ordering. Folders:
     `support/data/sql/files.yaml`, `src/systems/files/scan.blood`, `support/data/sql/example/` (and its
     `example/expected/`); no framework name in shared code.
   - **Input:** `migrations/001.do.users.sql` with `CREATE TABLE users (...)` plus
     `migrations/001.undo.users.sql` with `DROP TABLE IF EXISTS users;`, alongside ordinary `Z1` create and
     `Z2` drop scripts.
   - **Expected:** current `users` table exists from the pair; the ordinary forward `Z1` table is removed by
     `Z2`; the public demo has all 5 current tables (`users`, `tasks`, `user_tasks`, `roles`, `user_roles`).
   - **Must not find:** an undo script for a different name must not remove the other table; `DROP TABLE
     IF EXISTS reused; CREATE TABLE reused` must still keep `reused`; scripts without `.do`/`.undo` keep
     current forward-only behavior.
   - **Proof sketch:** add the pair and the ordinary drop to the SQL support example, expect only the
     non-undone tables, show that old forward drop is unchanged, then rerun the public demo index and
     check 5 current tables from the migration files (with `CREATES` links to the 5 forward scripts).

3. **Not ranked from this corpus:** Sequelize schemas/queries/migrations, Drizzle schemas/queries/migrations,
   Knex schema-builder calls and Knex migration modules have 0 observed sites. No implementation task should
   be opened for them until a real project using those forms is available and counted; guessing forms here
   would violate the rule that a framework task starts from a real-use count.

## Open

- Only one public project in the local corpus uses any of the three packages, and it uses Knex only. There
  is no Sequelize or Drizzle repository to count; network access is off, so those counts are 0 observed,
  not 0 in real projects.
- The demo's migration tool is Postgrator with plain SQL `.do`/`.undo` files, not Knex's migration API, so
  the Knex migration form itself remains unmeasured.
- The 3 mysql2 raw seed writes show that `support/typescript/data/mysql2/` works for direct `query` calls,
  but not for Knex builders; no `mysql2` read links exist because the only dynamic `SHOW TABLES`/truncate
  statements do not name a static table.
