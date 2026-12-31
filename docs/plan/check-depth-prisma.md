# Prisma depth check: schema models/relations and client calls

Checked 2026-12-31 against two public projects, read only: `dub` (18 `.prisma`
files, 2,206 indexed files) and `node-express-realworld-example-app` (one
`.prisma` file, 40 indexed files). Counts are from a fresh
`./grafel index <project> $OUT` and `git ls-files`/`git grep` in the sources;
comments are excluded from call counts. Paths below are relative to each
project. Commands use `$A` and `$B` for the two project roots so no local path
is recorded.

```sh
./grafel index "$A" "$OUT/dub"
./grafel index "$B" "$OUT/express"
sqlite3 "$OUT/dub/graph.db" "select name,extra from node where kind=9 order by name"
sqlite3 "$OUT/express/graph.db" "select name,extra from node where kind=9 order by name"
sqlite3 "$OUT/dub/graph.db" "select l.kind,count(*),sum(l.n) from link l join node d on d.id=l.dst where d.kind=9 and d.extra like 'prisma-model-%' group by l.kind"
```

Schema file, model, field, enum and relation counts were counted by reading the `.prisma`
files and `git grep`, without a command.

## Counts

### Prisma schema models and relations

| Form | dub | Express | Total | Current coverage |
|---|---:|---:|---:|---|
| `.prisma` schema files | 18 | 1 | 19 | Lookup checks the calling file's folder and its `prisma/` subfolder, not `prisma/schema/`; dub's 34 called models resolve only by default name |
| `model` declarations | 40 | 4 | 44 | 38/44 appear as datastore nodes, all 38 through a client call; 6 uncalled models have no node |
| `enum` declarations / values | 11 / 35 | 0 / 0 | 11 / 35 | 0 represented |
| enum-typed fields | 12 | 0 | 12 | 0 represented |
| all fields / scalar fields | 511 / 401 | 35 / 23 | 546 / 424 | Only model-to-table name mapping; field definitions are not read |
| relation fields | 110 | 12 | 122 | 0 relation links or relation facts |
| owning `@relation(fields: [...], references: [...])` | 55 | 3 | 58 | 0 |
| list back side with `@relation` | 0 | 5 | 5 | 0 |
| list side without `@relation` | 49 | 4 | 53 | 0 |
| optional singular back side without `@relation` | 6 | 0 | 6 | 0 |
| named relation pairs (fields) | 0 (0) | 3 (6) | 3 (6) | 0 |
| self-relation pair (fields) | 0 (0) | 1 (2) | 1 (2) | 0 |
| `onDelete` actions | 47 | 3 | 50 (`Cascade` 47, `SetNull` 3) | 0 |
| `onUpdate` actions | 14 | 0 | 14 (`Cascade` 14) | 0 |
| non-id references | 2 (`slug` 1, `clientId` 1) | 0 | 2 | 0 |
| `@@map` model table rename | 0 | 0 | 0 | Covered by the support example and `src/languages/typescript/data/model_tables.blood`; not used in these repos |
| `@@index` / `@@unique` / `@@fulltext` | 60 / 19 / 1 | 0 / 0 / 0 | 60 / 19 / 1 | 0 represented |
| field `@id` / `@unique` / `@default` / `@updatedAt` / `@db` | 36 / 29 / 124 / 18 / 51 | 4 / 4 / 10 / 0 / 0 | 40 / 33 / 134 / 18 / 51 | 0 represented |

Covered schema form: a model named by a Prisma client call maps to its table
name, with `@@map("...")` and `@@map(name: "...")` supported, in
`support/typescript/data/prisma/` (reader:
`src/languages/typescript/data/model_tables.blood`). No relation, enum, field
or index metadata is read. In Express the three implicit many-to-many names
`_ArticleToTag`, `_UserFavorites` and `_UserFollows` come from migration SQL,
not from the Prisma schema.

### Prisma client calls

| Form | dub | Express | Total | Found | Current coverage |
|---|---:|---:|---:|---:|---|
| model delegate read calls | 410 | 18 | 428 | 427 | `support/typescript/data/prisma/rules.yaml` (`prisma-model-reads`) |
| model delegate write calls | 315 | 12 | 327 | 326 | `support/typescript/data/prisma/rules.yaml` (`prisma-model-writes`) |
| imported `prisma.*` delegate calls | 686 | 30 | 716 | 716 | Covered |
| `tx.*` delegate calls in `$transaction` | 26 | 0 | 26 | 26 | Covered (`Prisma.TransactionClient`, `support/typescript/data/prisma/`) |
| `prismaEdge.*` / named `new PrismaClient` calls | 8 | 0 | 8 | 8 | Covered |
| `p: PrismaClient` typed parameter calls | 3 | 0 | 3 | 3 | Covered |
| narrowed client parameter calls (`Pick<PrismaClient["project"], ...>`) | 2 | 0 | 2 | 0 | Missing |
| `$transaction` call sites | 15 (10 async, 5 array) | 0 | 15 | 15 | Covered by `support/typescript/data/prisma/` |
| `Prisma.TransactionClient` parameter annotations | 0 | 0 | 0 | — | Covered by the support example |
| `$queryRaw` calls | 2 | 0 | 2 | 1 | One reads `Project`+`Domain`; the `tx.$queryRaw<Array<...>>` multiline call reads nothing |
| `$executeRaw` calls | 1 | 0 | 1 | 1 | Reads SQL and writes `Project` |
| `$executeRawUnsafe` calls | 1 | 0 | 1 | 0 correct | Dynamic table interpolation emits wrong table `\` |
| `Prisma.sql` tags | 3 | 0 | 3 | 3 | Covered by `support/typescript/data/prisma/` |
| `$extends` calls | 0 | 0 | 0 | — | Covered by the support example |
| calls in top-level object methods/callbacks | 19 | 0 | 19 | 19 | Covered via the file node (`lib/auth/options.ts`, two Playwright specs) |

Method frequencies over both projects (15 delegate methods): `findUnique` 164,
`update` 147, `findMany` 125, `findFirst` 60, `create` 47,
`findUniqueOrThrow` 40, `delete` 40, `deleteMany` 35, `count` 25,
`createMany` 24, `updateMany` 23, `upsert` 11, `findFirstOrThrow` 8,
`groupBy` 5, `aggregate` 1. Model delegate links: 753/755 found
(99.7%), 2 missing, 0 wrong. Raw SQL known table links: 4 expected (two in the
sitemaps query, one in the folder transaction, one in the usage update), 3
found, 1 missing, and 1 wrong `\` table.

## Ranked gaps

1. **Prisma schema models and relations** — 44 model declarations (6 without
   a call have no node), 122 relation fields, 58 owning foreign-key relations,
   0 relation links. Current support only reads a called model name and
   `@@map`; it ignores all relation fields, enums, fields, indexes and
   referential actions.
   **First bounded task:** read standalone `model` blocks and explicit owning
   relations (`@relation(fields: [...], references: [...])`) in
   `src/languages/typescript/data/model_tables.blood` (including lookup in
   `prisma/schema/*.prisma`) with `support/typescript/data/prisma/`. Create a
   datastore node for every model
   (44 here, including uncalled models) and one model-to-model relation record
   per owning relation (58 here), preserving `@@map`, named relations, self
   relations and non-id references; do not treat comments, strings or
   datasource URLs as schema.
   **Proof sketch:** add a schema example under
   `support/typescript/data/prisma/example/` with a named relation, a self
   relation, a non-id reference and an uncalled model; the graph must show
   the uncalled model and relation endpoints/targets with no duplicate for
   back-relation list fields. `python3 tools/examples.py NAME` fails before
   and passes after; `sqlite3` count on the real repo rises from 0 to 58
   owning relations and 44 model nodes.

2. **Raw SQL identifier placeholder emits a wrong table** — `$executeRawUnsafe`
   with ``TRUNCATE TABLE `${tableName}` `` creates a datastore node named `\`
   and a WRITES link (1 wrong link). A dynamic identifier cannot name a table,
   so the right result is no link, not a guess.
   **First bounded task:** in `src/languages/typescript/data/sql.blood` and
   `support/typescript/data/prisma/example/`, reject a template interpolation
   that stands for an identifier/table name while keeping literal tables and
   value placeholders working.
   **Proof sketch:** this input yields no datastore node and no link:

   ```ts
   prisma.$executeRawUnsafe(`TRUNCATE TABLE \`${tableName}\`;`)
   ```

   Literal `DELETE FROM shipments` still writes `shipments`; a parameter
   placeholder in `WHERE id = ${id}` still reads its table. Real check: no
   `\` node, and the three known raw links stay.

3. **Narrowed Prisma client parameter type** — 2/755 model delegate calls are
   missing. A parameter typed as `TrialEmailCronPrisma = { project:
   Pick<PrismaClient["project"], "findMany">; sentEmail:
   Pick<PrismaClient["sentEmail"], "create"> }` loses the Prisma delegate type,
   so both calls in `lib/email/run-trial-email-cron.ts` get no READ/WRITE link.
   **First bounded task:** in `src/languages/typescript/values/` (and
   `support/typescript/data/prisma/library.yaml` if needed), resolve indexed
   access `PrismaClient["model"]` inside `Pick`/type aliases to the Prisma
   receiver type used by `prisma-model-reads`/`prisma-model-writes`.
   **Proof sketch:** support example with the type alias and calls
   `prisma.project.findMany()` and `prisma.sentEmail.create()` produces READ
   `Project` and WRITE `SentEmail`; unknown key, non-model key, missing
   `Pick`, or a plain structural object with a same-named member does not.
   Real check: the two missing calls become links, 755/755 found.

4. **`tx.$queryRaw` with generic type arguments and a newline** — 1 missing raw
   read. Inside `$transaction(async (tx) => ...)`,
   `tx.$queryRaw<Array<{ ... }>>` before a multiline template reads no table;
   the SQL clearly reads `Project`.
   **First bounded task:** in `src/languages/typescript/data/sql.blood` and
   `support/typescript/data/prisma/example/`, allow generic type arguments and
   line breaks between the raw call and its tagged template while keeping
   `Prisma.sql` and substitution placeholders intact.
   **Proof sketch:** add the exact `tx.$queryRaw<Array<...>>` shape to the
   support example; it yields READ `Project`; the same call with a dynamic
   table name still yields nothing; existing raw reads/writes unchanged. Real
   check: the folder transaction gains its READ `Project`.

5. **Schema enums and field/model attributes** — 11 enums (35 values), 12
   enum-typed fields, 80 model attributes (`@@index` 60, `@@unique` 19,
   `@@fulltext` 1) and 276 field attribute occurrences (`@id` 40, `@unique`
   33, `@default` 134, `@updatedAt` 18, `@db` 51, plus `@relation` on 63
   fields) have no graph representation. No accepted question asks for them
   yet, so this is below the link gaps.
   **First bounded task:** extend the schema reader in
   `src/languages/typescript/data/model_tables.blood` and the support example
   to record enum names/values and schema attributes as facts on the model or
   schema node, without changing model call links.
   **Proof sketch:** a schema with an enum field, `@@index`, `@default` and a
   commented-out attribute yields the enum/attribute facts once; comments and
   datasource URLs add nothing; all existing model READ/WRITE links stay
   identical.
