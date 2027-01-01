# TypeORM and Mongoose depth check

Checked 2026-12-31. Scope: TypeORM entities, repositories and query builder; Mongoose schemas and models.
Current support lives in `support/typescript/data/typeorm/` and `support/typescript/data/mongoose/`, which
build `rules/typescript/data-typeorm.json`, `rules/typescript/data-mongoose.json` and their library entries
in `rules/typescript/library.json`.

No representative public TypeORM or Mongoose project is present in the offline corpora. Public-repository
frequency is therefore **not known**; the frequency columns below are occurrence counts in the in-repo
fixtures (`support/typescript/data/typeorm/example`, `support/typescript/data/mongoose/example`,
`examples/typescript/small/c`) plus a bounded temporary probe of documented framework forms. They show what
works and the size of each gap on the checked sample, not prevalence in real repositories. Ranking uses
blast radius (wrong or missing table links) and coverage of the framework's common API; refresh the counts
on a public project before treating them as popularity numbers.

## Counts

Checked in-repo fixtures with the current binary:

```sh
. tools/env.sh
./grafel index support/typescript/data/typeorm/example   /tmp/check-tm/typeorm
./grafel index support/typescript/data/mongoose/example  /tmp/check-tm/mongoose
./grafel index examples/typescript/small/c                  /tmp/check-tm/helper
sqlite3 /tmp/check-tm/typeorm/graph.db  "select name,extra from node where kind=9 order by name;"
sqlite3 /tmp/check-tm/mongoose/graph.db "select name,extra from node where kind=9 order by name;"
```

Fixture totals: TypeORM example has 5 entity tables (`orders`, `invoice`, `roles`, `templates`,
`versions`), 5 raw-SQL tables and 31 entity + 6 raw-SQL table links; it also contains 1 Mongoose
collection (`collection:customers`) with 11 links. Mongoose example has 1 collection (`collection:cats`)
with 3 links; `examples/typescript/small/c` has 1 collection (`collection:notes`) with 6 links. The bounded probe
exercised the missing forms listed below against the same binary.

| Area | Form | Frequency (fixtures; probe) | Current coverage and result | Support folder |
|---|---|---|---|---|
| TypeORM entities | `@Entity('name')` and `@Entity({ name: 'name' })` | 4; 3 | Covered: `typeorm-table`, table node and class `MAPS_TO` | `support/typescript/data/typeorm/` |
| TypeORM entities | `@Entity()` with default table name | 1; 1 | Covered: `typeorm-table`, snake_case class name (`invoice`, `plain_entity`) | `support/typescript/data/typeorm/` |
| TypeORM repositories | `Repository<T>` field/param, `class X extends Repository<T>`, `DataSource`/`EntityManager.getRepository`, `InjectRepository`, manager/query-runner methods, transaction callback manager, custom repository interface extending `Repository<T>` | 31 entity links; custom repo + manager links found | Covered: reads by default, writes for `save/insert/update/upsert/delete/remove/softDelete/increment/decrement`; `create`/`merge` are neither | `support/typescript/data/typeorm/` |
| TypeORM raw SQL | `query('SELECT/DELETE/UPDATE ...')` on `DataSource`, manager, query runner or repository | 6 raw-SQL links; covered | Covered by `typeorm-sql-reads` / `typeorm-sql-writes` | `support/typescript/data/typeorm/` |
| TypeORM query builder, read | Repository or `EntityManager.createQueryBuilder(Entity, ...)` with read chain ending in `getMany`/`getOne` | 1; 2 | Covered as `READS` of the repository entity / manager entity | `support/typescript/data/typeorm/` |
| TypeORM query builder, write | Repository `.createQueryBuilder().delete()`, `DataSource.createQueryBuilder().update(Entity)/.delete().from(Entity)/.insert().into(Entity)`, manager builder update/delete | 1 (DataSource delete, no link); 4 write sites (1 wrong READ, 3 no link) | **Wrong/missing:** repository createQueryBuilder defaults to `READS`; `UpdateQueryBuilder`/`DeleteQueryBuilder`/`InsertQueryBuilder` do not emit `WRITES`; `DataSource.createQueryBuilder` has no library entry; manager builder loses entity type | `support/typescript/data/typeorm/` |
| TypeORM entities | `@ViewEntity`, `@ChildEntity`, `EntitySchema({ name, tableName })` | 0; 1 each | Missing: no table node (`@ChildEntity` currently becomes no node) | `support/typescript/data/typeorm/` |
| TypeORM entities | Active Record: `class Author extends BaseEntity`, `Author.find()`, `Author.create(...).save()`, `new Author().save()` | 0; 4 calls | Missing: no table links; `BaseEntity` is not in the library table and active-record calls are not mapped | `support/typescript/data/typeorm/` |
| Mongoose schemas | `@Schema({ collection: 'cats' })` + `SchemaFactory.createForClass` + typed `Model<X>`/`HydratedDocument<X>`/`@InjectModel` | 3 schemas, 20 links; 2 schemas direct | Covered: `mongoose-collection`, `collection:<arg>`; helper propagation from `Model<...>` covered by `examples/typescript/small/c` | `support/typescript/data/mongoose/` |
| Mongoose schemas | `@Schema()` with no `collection` option | 0; 1 | **Wrong guess:** maps class `NoCollection` to `collection:no_collection` (snake_case class), not Mongoose's model/collection default | `support/typescript/data/mongoose/` |
| Mongoose schemas | `import { Schema as NestSchema } from '@nestjs/mongoose'` (aliased decorator) | 0; 2 files | Missing: no collection node when the decorator import is aliased | `support/typescript/data/mongoose/` |
| Mongoose schemas | Plain `new Schema(..., { collection: 'users' })`, `new mongoose.Schema(...)` | 0; 2 schema files | Missing: no collection node for constructor schemas | `support/typescript/data/mongoose/` |
| Mongoose models | Typed `Model<X>` methods: `find`, `findOne`, `findById`, `countDocuments`, `aggregate`, `exists`, `create`, `insertMany`, `updateOne`, `findOneAndUpdate`, `deleteMany`, `new Model().save()` | 20 links; covered | Covered: reads/writes mapped to the schema collection | `support/typescript/data/mongoose/` |
| Mongoose models | `model('User', Schema)`, `mongoose.model(...)`, `mongoose.models.X \|\| mongoose.model(...)`, inline `model<X>(...)` constants | 0; 4 sites | Missing: calls on the resulting model constants have no `READS`/`WRITES` links | `support/typescript/data/mongoose/` |
| Mongoose models | `Model.findByIdAndRemove(...)`, `Model.remove(...)` | 0; 2 sites | **Wrong:** classified `READS` instead of `WRITES` because they are absent from the write list | `support/typescript/data/mongoose/` |
| Mongoose models | Document instance after load: `const d = await Model.findById(); d.save(); d.deleteOne()` | 0 (`new this.model().save()` covered: 1); 2 files | Missing: load is `READS`, instance `save`/`deleteOne` emit no `WRITES` | `support/typescript/data/mongoose/` |
| Mongoose models | `Model.find().populate('owner')` with a schema `ref` | 0; 1 site | Only own collection `READS`; referenced collection is not mapped or read | `support/typescript/data/mongoose/` |

## Ranked gaps

Ordered by wrong-or-missing table links and common API surface in the checked forms; public frequency is
not known. Each gap names the first bounded implementation candidate and its proof sketch.

1. **TypeORM query builder writes (wrong READ and no links).**
   - Forms: `repo.createQueryBuilder('b').delete().where(...).execute()` currently gives `READS` of the
     repository table, not `WRITES`; `dataSource.createQueryBuilder().update(Entity)...`, `.delete().from(Entity)`,
     `.insert().into(Entity)` give no table link; manager builder loses the entity type.
   - Frequency: fixture 1 missing site (`TransactionsService.builder`, calls left out = 3); probe 4 write
     sites (1 wrong `READS`, 3 absent).
   - Support folder: `support/typescript/data/typeorm/`.
   - First bounded task candidate: TypeORM query builder writes. Add `Select`/`Update`/`Delete`/`Insert`
     query-builder types and methods to `library.yaml`, add the `DataSource`/`EntityManager` builder entries,
     and emit `WRITES` for `.update(Entity)`, `.delete()` from a repository/manager builder, and
     `.insert().into(Entity)`; keep reads on read builders and stop emitting a default `READS` for write
     builders. Files: `support/typescript/data/typeorm/{library.yaml,rules.yaml,example/}` and, if the
     chain target needs following, `src/languages/typescript/` value/link code.
   - Proof sketch: add a repository delete builder and a DataSource update/delete/insert builder to the
     TypeORM example. Before: `READS` or absent. After: `WRITES` on the target entity table, with read
     builder `getMany()` still `READS`; a local `class Cache { query() {} }` or a non-entity target gives no
     link.

2. **Mongoose write method list misses `findByIdAndRemove` and `remove` (wrong direction).**
   - Form: `this.catModel.findByIdAndRemove('1')` is recorded as `READS collection:cats`; `remove` is not a
     write word either.
   - Frequency: fixture 0; probe 2 sites.
   - Support folder: `support/typescript/data/mongoose/`.
   - First bounded task candidate: add `findByIdAndRemove` and `remove` to the `writes` list in
     `support/typescript/data/mongoose/rules.yaml` (keep `find`/count/aggregate reads, and keep `create`/
     `merge`-like neither unchanged). Bounded to one rule file plus the support example.
   - Proof sketch: probe `findByIdAndRemove` changes from `READS collection:cats` to
     `WRITES collection:cats`; `find`, `findOne`, `countDocuments` stay `READS`; a method on a non-model
     receiver still gives no link.

3. **Mongoose plain constructor schemas have no collection node.**
   - Forms: `const UserSchema = new Schema({...}, { collection: 'users' })` and
     `new mongoose.Schema({...}, { collection: 'pets' })`; currently no `collection:*` datastore node and no
     model links for these schemas.
   - Frequency: fixture 0; probe 2 schema forms (plus 4 model sites).
   - Support folder: `support/typescript/data/mongoose/`.
   - First bounded task candidate: read a `Schema`/`mongoose.Schema` constructor call with an explicit
     `collection` option as `collection:<value>` (shared `MAPS_TO`/datastore node, same node as the decorator
     rule). Leave a schema without an explicit collection unknown rather than guessing a name. If the rule
     table cannot bind `new` options, keep the reader in the TypeScript Mongoose data code and keep the
     rule table generic. Files: `support/typescript/data/mongoose/{rules.yaml,example/}` and any TypeScript
     schema-call fact code it needs.
   - Proof sketch: `new Schema(..., { collection: 'users' })` and `new mongoose.Schema(..., { collection:
     'pets' })` each make one collection node; `new Schema({ name: String })` makes none; a same-named
     local class/function named `Schema` imported from the project makes none.

4. **Mongoose `model(...)` constants are not typed.**
   - Forms: `export const User = model('User', UserSchema)`, `mongoose.model('Pet', PetSchema)`,
     `mongoose.models.Cat || mongoose.model('Cat', schema)`, and inline `model<Dog>('Dog2', DogSchema)`.
     Calls on these constants (`User.find()`, `User.create()`) currently have no table links.
   - Frequency: fixture 0; probe 4 model sites.
   - Support folder: `support/typescript/data/mongoose/` (plus value following if free-function return
     types need it).
   - First bounded task candidate: bind the model returned by `model(name, schema)` / `mongoose.model(...)`
     to `mongoose.Model<...>` associated with the schema's collection (depends on gap 3 for plain schemas);
     cover `mongoose.models.X || model(...)` like the existing client-in-global pattern. Files:
     `support/typescript/data/mongoose/{library.yaml,rules.yaml,example/}` and
     `src/systems/values/` if the free function return is not represented by the library table.
   - Proof sketch: after gap 3, `const User = model('User', UserSchema); User.find()` gives `READS
     collection:users`, `User.create()` gives `WRITES collection:users`; `mongoose.models.Cat || model(...)`
     works through the known side; `model('X', unknownSchema)` and a project function named `model` give
     no link.

5. **TypeORM Active Record (`BaseEntity`) is not mapped.**
   - Forms: `class Author extends BaseEntity`, `Author.find()`, `Author.create(...).save()`, and
     `const a = new Author(); await a.save()`. The entity table node exists but no read/write link is made.
   - Frequency: fixture 0; probe 4 calls (3 statements).
   - Support folder: `support/typescript/data/typeorm/`.
   - First bounded task candidate: add `typeorm.BaseEntity` library methods and rule linking static/instance
     calls on an `@Entity` subclass to its table with the repository read/write classification. Files:
     `support/typescript/data/typeorm/{library.yaml,rules.yaml,example/}` and
     `src/languages/typescript/` if entity instance receivers need the class-to-table lookup.
   - Proof sketch: the probe `Author.find()` / `Author.create().save()` / `a.save()` produces `READS` and
     `WRITES named_authors`; a non-`@Entity` class extending a lookalike `BaseEntity` gives no link; a
     `Bean` without `@Entity` gives none.

6. **Mongoose document instance writes after a load are missing.**
   - Forms: `const d = await catModel.findById('1'); await d.save(); await d.deleteOne()` currently only
     emits the `READS collection:cats` from `findById`; `new this.model(...).save()` is already covered.
   - Frequency: fixture 0 (instance form); probe 2 files.
   - Support folder: `support/typescript/data/mongoose/`.
   - First bounded task candidate: give the document type returned by `Model` methods (`findById`,
     `findOne`, `create`, `save`) the model's collection and map instance `save`, `deleteOne`, `remove`,
     `updateOne` to `WRITES` of that collection. Files:
     `support/typescript/data/mongoose/{library.yaml,rules.yaml,example/}` and value code for model result
     receivers if needed.
   - Proof sketch: probe adds `WRITES collection:cats` at `d.save()`/`d.deleteOne()` while `findById` keeps
     its `READS`; a plain object `{ save() {} }` or `Model<unknown>` document gives no link.

7. **TypeORM entity variants (`@ViewEntity`, `EntitySchema`, `@ChildEntity`).**
   - Forms: `@ViewEntity({ expression: ... })`, `new EntitySchema({ name: 'Contact', tableName: 'contacts' })`,
     and `@ChildEntity()` extending a mapped entity currently produce no table node (child currently no
     node).
   - Frequency: fixture 0; probe 1 each.
   - Support folder: `support/typescript/data/typeorm/`.
   - First bounded task candidate: map `@ViewEntity` and `EntitySchema` literal `name`/`tableName` to table
     nodes like `@Entity`; handle `@ChildEntity` as sharing its parent table in a separate bounded task so
     it never creates an extra table. Files:
     `support/typescript/data/typeorm/{rules.yaml,example/}` and the TypeScript schema-call reader for
     `EntitySchema` if needed.
   - Proof sketch: probe `@ViewEntity({ name: 'book_view' })` and `EntitySchema({ name: 'Contact',
     tableName: 'contacts' })` make `book_view` and `contacts`; `@ChildEntity()` shares `renamed_books`
     (no `special_book` table); `@Entity()` default unchanged; a local `ViewEntity` decorator imported
     from the project gives no table.

8. **Mongoose default and aliased `@Schema` collection handling.**
   - Forms: `@Schema()` with no `collection` currently guesses `collection:no_collection` from the class
     name; `import { Schema as NestSchema } ... @NestSchema({ collection: 'cats' })` produces no collection
     node at all.
   - Frequency: fixture 0; probe 1 default + 2 aliased files.
   - Support folder: `support/typescript/data/mongoose/`.
   - First bounded task candidate: resolve the imported decorator through an alias so
     `@Schema({ collection: ... })` works regardless of local name, and do not emit a guessed snake_case
     collection for a bare `@Schema()`; bind the collection only from an explicit option (or a known model
     name later). Files: `support/typescript/data/mongoose/{rules.yaml,example/}` and the shared
     TypeScript annotation matching for `src/languages/typescript/` if aliases are resolved there.
   - Proof sketch: aliased `@NestSchema({ collection: 'dogs' })` makes `collection:dogs`; bare `@Schema()`
     makes no wrong `collection:no_collection`; explicit `@Schema({ collection: 'cats' })` unchanged;
     a project-local decorator named `Schema` still gives nothing.

9. **Mongoose `populate` does not read the referenced collection.**
   - Form: `Model.find().populate('owner')` with a schema field `owner: { type: ObjectId, ref: 'Owner' }`
     only gives `READS collection:dogs` for the parent collection, not the referenced collection.
   - Frequency: fixture 0; probe 1 site.
   - Support folder: `support/typescript/data/mongoose/`.
   - First bounded task candidate: read literal schema `ref` fields and map a literal `populate('field')` /
     `populate({ path: 'field' })` argument to a `READS` link on the referenced collection. Files:
     `support/typescript/data/mongoose/{rules.yaml,library.yaml,example/}` and a small TypeScript schema
     ref reader if the rule table cannot hold field metadata.
   - Proof sketch: schema with `ref: 'Owner'` plus `populate('owner')` adds `READS collection:owners` while
     keeping `READS collection:dogs`; `populate({ path: 'owner' })` works; a non-ref field, unknown path or
     dynamic ref expression gives no link; populate on a plain object gives none.
