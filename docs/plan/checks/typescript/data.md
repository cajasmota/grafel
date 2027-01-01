# TypeScript/JS data and ORM depth check

Checked 2026-12-31 against the local public corpus (no network). Only three
projects use a data library in code: `node-express-realworld-example-app`
(Prisma, 40 files), `dub` (Prisma, 2206 files), and `fastify/demo` (Knex +
mysql2, 51 files). A dependency scan of all 65 `package.json` files found no
code using TypeORM, Sequelize, Drizzle or Mongoose; the local `elk` docs
package declares `better-sqlite3` but has no call sites.

"Frequency" below is source call sites or statement chains counted with
`rg`/reading. "Fixture" is a link count in a support example's `expected/graph.txt`;
it is coverage evidence, not real-project demand. Graph links are one
`READS`/`WRITES` link per function, table and direction. Commands used:
`./grafel index <project> <out>`, then `sqlite3 <out>/graph.db` queries
`kind=9` nodes and `kind in (14,15)` links, plus `rg` over each project.

## Counts

### Prisma

Current folder: `support/typescript/data/prisma/` (`rules.yaml`, `library.yaml`,
`example/`). The fixture covers direct model calls, `$transaction` array and
callback clients, typed `Prisma.TransactionClient`, `@@map`/`@@map(name: ...)`,
imported and global singleton clients, factory returns, `$extends`, subclassed
client, typed parameter, and static raw SQL with `Prisma.sql`.

| Form | Local frequency | Current coverage |
|---|---:|---|
| Model delegate reads (`findMany` 125, `findUnique` 164, `findFirst` 60, `findUniqueOrThrow` 40, `count` 25, `findFirstOrThrow` 8, `groupBy` 5, `aggregate` 1) | 428 calls | Covered (`prisma-model-reads`) |
| Model delegate writes (`update` 147, `create` 48, `delete` 40, `deleteMany` 35, `createMany` 24, `updateMany` 23, `upsert` 11) | 328 calls | Covered (`prisma-model-writes`) |
| Client construction/alias (`new PrismaClient`, `global.prisma ||`, `global ?? factory`, imported client, `$extends`) | 4 `new PrismaClient`; callers throughout both projects | Covered (fixture: singleton/factory/imported/extends/subclass/parameter) |
| `$transaction` callback, array and typed transaction client | 15 calls in `dub` | Covered (fixture: both callback forms and `Prisma.TransactionClient`) |
| Schema models and `@@map` table names | 4/4 declared models in `node-express-realworld-example-app`; 34 used of 40 declared in `dub`; 0 local `@@map` | Covered (fixture: `@@map("orders")` and `@@map(name: "people")`; comments ignored) |
| Raw SQL `$queryRaw`, `$queryRawUnsafe`, `$executeRaw`, `$executeRawUnsafe`, `Prisma.sql` | 4 calls in `dub`: 2 tagged, 1 `Prisma.sql`, 1 unsafe dynamic template | Partial: static queries link `Project`/`Domain`; dynamic `TRUNCATE TABLE \`${tableName}\`` wrongly creates table `\` |

Measured graph: 26 links in `node-express-realworld-example-app` (14 reads,
12 writes) and 654 links in `dub` (379 reads, 275 writes), covering all 34
used model tables. The 680 total links include 3 raw-SQL links in `dub`.

### TypeORM

Local projects: 0. All counts here are fixture counts from
`support/typescript/data/typeorm/example/`; real-project frequency is not
known. Current folder: `support/typescript/data/typeorm/`.

| Form | Local frequency | Fixture coverage |
|---|---:|---|
| `@Entity` / `@Entity('name')` table mapping | 0 | 5 tables: `orders`, `invoice`, `roles`, `templates`, `versions` |
| Repository, `EntityManager`, `DataSource`, inherited `Repository`, `getRepository`, raw `query` | 0 | 16 reads, 21 writes, plus 6 entity `CREATES` links (7 with the unrelated `Cache`) |
| `Repository.createQueryBuilder('alias')...getMany` | 0 | Covered (`SelectQueryBuilder<E>`, read) |
| `DataSource.createQueryBuilder().delete().from(Entity).execute()` | 0 | Missing: 0 link, 3 calls left out in fixture |
| `runner.manager().save(...)` callable member | 0 | Missing: 0 link, 1 call left out in fixture |

### Sequelize

Local projects: 0. No support folder and no fixture. Current coverage: none.
Forms to test when a project exists, not counted as observed:
`sequelize.define('table', ...)` / `Model.init(..., { tableName })`,
`Model.findAll/findOne/create/update/destroy`, instance `.save()/.destroy()`,
and `sequelize.query(...)`.

### Drizzle

Local projects: 0. No support folder and no fixture. Current coverage: none.
Forms to test when a project exists, not counted as observed:
`pgTable/mysqlTable/sqliteTable('table', ...)`, `db.select().from(table)`,
`db.insert(table).values(...)`, `db.update(table)`, `db.delete(table)`.

### Knex

Local project: `fastify/demo`. Current folder: none. Graph found 0 datastore
links for Knex (the 3 datastore nodes in that project come from its mysql2
seed script).

| Form | Local frequency | Current coverage |
|---|---:|---|
| Query-builder statement chains (`knex('t')` / `knex<T>('t')` / `trx('t')` / `(trx ?? knex)('t')`) | 11 chains, 14 table references (6 read chains / 9 table refs; 5 write chains / 5 table refs) | Missing |
| Chain operations `.select`, `.where`, `.first`, `.insert`, `.update`, `.delete`, `.from`, `.stream` | 11 statements use these; `.join` 2 SQL joins; `.stream` 1 | Missing |
| Transaction callback `knex.transaction(async trx => ...)` and `trx` parameter | 3 callbacks; 4 `trx` arguments passed to repository helpers | Missing |
| `knex.raw(...)` | 2 calls (one table-less health check, one raw fragment inside a select) | Missing |
| Generic table calls `knex<T>('t')` / `fastify.knex<T>('t')` | 5 calls | Missing |

### Mongoose

Local projects: 0. Current folders: `support/typescript/data/mongoose/` and
`support/typescript/data/mongodb/` (pipeline stages for `mongoose` and
`@nestjs/mongoose`). Fixtures cover 2 collections and 14 table links: the
mongoose example has 1 map, 1 read, 2 writes; the typeorm example also has a
mongoose fixture with 1 map, 5 reads, 6 writes.

| Form | Local frequency | Current coverage |
|---|---:|---|
| `@Schema({ collection: 'cats' })`, `SchemaFactory.createForClass`, injected `Model` | 0 | Covered (fixture) |
| `Model.find/findOne/findById/countDocuments/aggregate/exists` | 0 | Covered by `mongoose-model`; fixture lacks `findById` |
| `Model.create/insertMany/update/updateOne/findOneAndUpdate/deleteMany/save/bulkWrite` | 0 | Covered by `mongoose-model`; fixture lacks `update` and `bulkWrite` |
| Pipeline stages `$lookup`, `$graphLookup`, `$unionWith`, `$out`, `$merge` | 0 | Covered by `support/typescript/data/mongodb/` rules; fixture lacks `$graphLookup` and `$merge` |
| `new Schema({ ... }, { collection: 'cats' })` + `mongoose.model('Cat', schema)` | 0 | Missing (not in fixture) |

### SQL clients

Local project: `fastify/demo` uses `mysql2/promise` directly. Current folders:
`support/typescript/data/pg/` and `support/typescript/data/mysql2/`; the shared
wrapper example is `examples/typescript/small/g/`.

| Form | Local frequency | Current coverage |
|---|---:|---|
| `mysql2/promise` `createConnection` + `connection.query`/`execute` | 10 direct calls (7 `query`, 3 `execute`); 3 literal table writes found | Covered (`mysql2-sql-reads`/`mysql2-sql-writes`); other calls are database/session statements or dynamic SQL with no decidable table |
| `pg` `Pool.query`/`Client.query` literal read/write | 0 local calls | Covered (fixture: 1 read, 1 write) |
| Project SQL wrapper methods to pg | 0 local calls | Covered by `examples/typescript/small/g/` (4 reads, 1 write; depth 2, too-deep and non-pg objects stay unresolved) |
| `pg` query config object (`query({ text, values })`), `mysql2` callback connection and callback `.query` | 0 | Not covered, not observed |
| Other clients: `better-sqlite3`, `sqlite3`, `mariadb`, `mssql`, `oracledb`, `postgres`, serverless clients | 1 declared `better-sqlite3` dependency in the local `elk` docs package, 0 calls; 0 for the rest | None |

## Ranked gaps

Ranking rule: observed local-project gaps first, then explicit gaps in existing
fixtures, then absent libraries with no local demand yet. Every candidate is
intended to fit one 10-20 minute task.

1. **Knex table reads and writes.** Frequency: 11 statements and 14 table
   references in one local project, 0 links. Current support: none. Candidate:
   add `support/typescript/data/knex/` with `about.yaml`, `library.yaml`,
   `rules.yaml` and an example; cover direct table-call chains
   `knex('tasks')`, `knex<Task>('tasks')`, `trx('tasks')`, `(trx ?? knex)('tasks')`
   and `.select/.where/.first/.from/.insert/.update/.delete`; add callable
   library table result handling in `src/languages/typescript/values/` if the
   existing table cannot return `Knex` from `knex(...)`. Proof sketch: fixture
   `await knex('tasks').select('*')` -> `READS tasks`;
   `await knex<Task>('tasks').insert(x)` -> `WRITES tasks`;
   `await trx('tasks').where({ id }).update(x)` -> `WRITES tasks`;
   `knex.select('*').from('tasks').stream()` -> `READS tasks`; non-Knex
   callable object and table name from an unknown parameter -> no link.
2. **Prisma dynamic raw table false positive.** Frequency: 1 wrong link (`\`)
   from 1 local `dub` call; 3 other raw calls link correctly. Current support:
   `support/typescript/data/prisma/`. Candidate: make SQL text parsing treat a
   backtick table interpolation as unknown, emit no table, and add the case to
   `support/typescript/data/prisma/example/` (SQL text in
   `src/languages/typescript/data/sql.blood`). Proof sketch:
   `$executeRawUnsafe(\`TRUNCATE TABLE \\\`${tableName}\\\`;\`)` -> no datastore;
   `$executeRaw\`UPDATE Project SET ...\`` -> `WRITES Project`;
   `$queryRaw\`SELECT ... FROM Domain\`` -> `READS Domain`.
3. **Mongoose direct schema/model declarations.** Frequency: not observed in a
   local project; 0 fixture links for this form. Current support:
   `support/typescript/data/mongoose/` only covers decorator/injected-model
   fixtures. Candidate: add a rule for `new Schema({ ... }, { collection })` plus
   `mongoose.model('Name', schema)` mapping to `collection:<name>`, and link
   calls on the returned model value; extend
   `support/typescript/data/mongoose/example/`. Proof sketch: fixture
   `const schema = new Schema({}, { collection: 'cats' }); const Cat = mongoose.model('Cat', schema);`
   -> `collection:cats`; `Cat.find()` -> `READS collection:cats`; a project
   object's `.model(...)` and a schema with no explicit collection -> no link.
4. **TypeORM QueryBuilder entity target.** Frequency: not observed locally; 1
   fixture form leaves 3 calls out. Current support:
   `support/typescript/data/typeorm/`. Candidate: resolve `QueryBuilder.from(Entity)`
   and bare `DataSource.createQueryBuilder()` chains in
   `support/typescript/data/typeorm/` plus any needed TypeScript value typing,
   and fill the existing `builder` fixture. Proof sketch:
   `dataSource.createQueryBuilder().delete().from(Version).execute()` ->
   `WRITES versions`; `from(UnknownEntity)` -> no link; existing
   `repository.createQueryBuilder('o')...getMany()` unchanged.
5. **TypeORM callable `runner.manager()` member.** Frequency: not observed
   locally; 1 fixture call left out. Current support:
   `support/typescript/data/typeorm/`. Candidate: make a library `members` entry
   that holds a type also return that type when called, so
   `runner.manager()` has `EntityManager`; extend the existing `asCall` fixture.
   Proof sketch: `runner.manager().save(Template, { id })` -> `WRITES templates`;
   destructured `const { manager } = runner; manager.save(...)` unchanged;
   unknown object's `.manager()` -> no link.
6. **Additional SQL clients (start with `better-sqlite3`).** Frequency: 1
   declared dependency in the local `elk` docs package, 0 calls; other clients 0. Current
   support: only `pg` and `mysql2`. Candidate: add
   `support/typescript/data/better-sqlite3/` with `Database.exec` and
   `Database.prepare(...).run/get/all` SQL read/write rules and an example.
   Proof sketch: `const db = new Database('x.db'); db.exec('DELETE FROM claims')`
   -> `WRITES claims`; `db.prepare('SELECT * FROM claims').all()` -> `READS claims`;
   unknown receiver or dynamic SQL -> no link. Follow with `sqlite3`, `mariadb`,
   `mssql`, `oracledb`, `postgres` only when a real project uses them.
7. **Sequelize first slice: table declaration and raw query.** Frequency: not
   measured (0 local projects); current support: none. Candidate: add
   `support/typescript/data/sequelize/` first for `sequelize.query('...')`
   reads/writes and `sequelize.define('table', ...)` table nodes; leave model
   CRUD for a later task. Proof sketch: `new Sequelize(...).query('SELECT * FROM users')`
   -> `READS users`; `.query('UPDATE users SET ...')` -> `WRITES users`;
   `sequelize.define('orders', {})` -> `table orders`; a non-sequelize object
   with `query/define` -> no link.
8. **Drizzle first slice: table declarations.** Frequency: not measured
   (0 local projects); current support: none. Candidate: add
   `support/typescript/data/drizzle/` for `pgTable/mysqlTable/sqliteTable` literal
   table names as table nodes, with an example; leave `select/from` links for a
   later task. Proof sketch: `const users = pgTable('users', { id: serial('id') })`
   -> `table users`; literal name in `mysqlTable`/`sqliteTable` likewise;
   non-Drizzle `pgTable` call or non-literal name -> no node.
