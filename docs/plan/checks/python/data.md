# Check: Python data depth (SQLAlchemy 2/Alembic, Pydantic, async DB clients)

Checked 2026-12-31 on the public repository `full-stack-fastapi-template` at
`7578e89` (43 Python files, 2 SQLModel table models, 5 Alembic revisions,
19 Pydantic/SQLModel schema classes). This is the only available public Python
data repository in the local corpus. Async database client use was not present
in it, so its frequency outside this corpus is not known and is not guessed.
No private repository name or path is used here.

## Sources and method

- Counted source forms with `grep`, `find`, and Python AST reads of the
  checked-out repository.
- Indexed the repository with the current `./grafel index` and queried
  `graph.db`: 2 datastore nodes (`user`, `item`), 2 `MAPS_TO` links,
  30 `READS` and 18 `WRITES` links on those tables, 0 links from Alembic
  revisions, and 0 Pydantic validator/field facts.
- Read the support folders under `support/python/data/`: `sqlalchemy`,
  `sqlmodel`, `psycopg`, `pymongo`, `redshift-connector`, plus
  `support/python/language/library.yaml` and `src/languages/python/`.
- There is no `support/python` folder for Alembic, Pydantic, or async DB
  drivers.

## Commands

```sh
P=<checkout of public full-stack-fastapi-template at 7578e89>
T=<temporary index folder>
GRAFEL_METRICS=0 ./grafel index "$P" "$T"
find "$P" -name '*.py' | wc -l                                        # 43
grep -RhE 'class .*\(SQLModel, table=True\)' --include='*.py' "$P" | wc -l # 2 table classes
grep -RhoE '\bRelationship\(' --include='*.py' "$P" | wc -l          # 2 calls
grep -RhoE '\bField\(' --include='*.py' "$P" | wc -l                 # 23 calls
find "$P" -path '*/alembic/versions/*.py' | wc -l                      # 5 revisions
grep -RhoE '\bop\.[a-z_]+\(' --include='*.py' "$P" | wc -l          # 64 op calls
grep -RhoE '\bop\.execute\(' --include='*.py' "$P" | wc -l          # 10 op.execute calls
grep -RhoE 'class [A-Za-z0-9_]+\(BaseModel\)' --include='*.py' "$P" | wc -l # 1 BaseModel
grep -RhoE 'class [A-Za-z0-9_]+\(BaseSettings\)' --include='*.py' "$P" | wc -l # 1 BaseSettings
grep -RhoE '@(field_validator|model_validator|computed_field)' --include='*.py' "$P" | sort | uniq -c # 1 / 2 / 1
sqlite3 "$T/graph.db" "select kind,extra,count(*) from node where kind=9 group by kind,extra;" # user, item
sqlite3 "$T/graph.db" "select l.kind,count(*) from link l join node d on d.id=l.dst where d.kind=9 and l.kind in (9,14,15) group by l.kind;" # 2 MAPS_TO, 30 READS, 18 WRITES
```

## Counts

### SQLAlchemy 2 / SQLModel models

| Form observed in `full-stack-fastapi-template` | Frequency | Current support folder | Current coverage |
|---|---:|---|---|
| SQLModel `table=True` model classes (`User`, `Item`) | 2 classes | `support/python/data/sqlmodel` | Covered: 2/2 datastore nodes, 2/2 `MAPS_TO`, 48/48 table links (30 reads, 18 writes) |
| SQLModel `Relationship(...)` declarations (`User.items`, `Item.owner`) | 2 calls | none for `Relationship`; only SQLAlchemy `relationship` in `support/python/data/sqlalchemy` | Missing as relation metadata: `sqlmodel` library has no `Relationship` entry, so these are not `orm.Relation` fields |
| SQLModel `Field(foreign_key="user.id")` | 1 call | no relation/field mapping in `support/python/data/sqlmodel` | Missing as a foreign-key/field fact; only the table mapping works |
| SQLModel `Field(...)` calls overall | 23 calls (18 `max_length`, 8 `min_length`, 10 `default`, 4 `default_factory`, 2 `primary_key`, 1 `unique`, 1 `index`, 1 `foreign_key`) | `support/python/data/sqlmodel` (method typing only) | Schema constraints are not represented; table mapping still works from `table=True`/class name |
| Explicit SQLAlchemy 2 `DeclarativeBase` + `__tablename__` models | 0 in this corpus | `support/python/data/sqlalchemy` | Covered by `example/app/models.py` (model mapping, `relationship`, `Table`, `Session`, `select`/`Query` methods) |
| SQLAlchemy `relationship(..., secondary=...)`, association `Table(...)`, `lazy="dynamic"` | 0 in this corpus | `support/python/data/sqlalchemy` | Covered by support example and expected graph (`tag_assoc`, `customer_assoc` tables and links) |
| SQLAlchemy 2 `Mapped[...]` / `mapped_column(...)` typed columns | 0 in this corpus | none explicit | Not known outside this corpus; do not add until a real use is counted |
| SQLModel schema classes (non-table) | 17 classes | `support/python/data/sqlmodel` | Type nodes exist; `model_validate`/`model_dump`/`sqlmodel_update` are mapped in the library table |
| `model_validate` / `model_dump` / `sqlmodel_update` call sites | 6 / 3 / 3 calls | `support/python/data/sqlmodel` | Library methods are mapped; no schema-field or validation semantics |

### Alembic models/migrations

| Form observed in `full-stack-fastapi-template` | Frequency | Current support folder | Current coverage |
|---|---:|---|---|
| Alembic revision files | 5 files | none | Parsed as normal Python files; no Alembic rules |
| `upgrade()` / `downgrade()` functions | 10 functions | none | 10 function nodes exist; 0 table links from them |
| `op.*` calls in revisions | 64 calls | none | 0 typed as table operations; all stay unresolved/model-less |
| `op` calls with a literal table argument | 52 calls (`item` 33, `user` 19): `alter_column` 18, `add_column` 8, `drop_column` 8, `drop_constraint` 4, `create_foreign_key` 4, `create_primary_key` 4, `create_table` 2, `drop_table` 2, `create_index` 1, `drop_index` 1 | none | 0/52 linked to the existing `user`/`item` table nodes |
| `op.execute("...")` with literal SQL | 10 calls (UPDATE/SELECT/CREATE/sequences) | none; existing SQL table reader is in `support/python/data/psycopg` rules (`sql_reads`/`sql_writes`) | 0/10 linked |
| `op.f(...)` helper calls | 2 calls | none | 0/2 resolved |
| `alembic/env.py` hooks (`target_metadata`, `context.configure`, `run_migrations`) | 1 env file (2 `configure`, 2 `run_migrations`) | none | No migration-graph fact or link |

### Pydantic schemas

| Form observed in `full-stack-fastapi-template` | Frequency | Current support folder | Current coverage |
|---|---:|---|---|
| Pydantic `BaseModel` schema classes | 1 class (`PrivateUserCreate`, 4 fields) | none | Ordinary type node only; no Pydantic support folder or schema rule |
| `pydantic_settings` `BaseSettings` classes | 1 class (`Settings`, 21 fields, 5 methods) | none | Ordinary type node only; `SettingsConfigDict`/settings fields untyped |
| Pydantic `EmailStr` / `PostgresDsn` / `HttpUrl` annotations | 11 / 3 / 2 uses | none | Annotations not resolved to validation semantics |
| `Field(...)` calls in schema classes (same 23 as :33, not additional) | 23 calls | none (SQLModel `Field` is untyped) | No field/constraint facts |
| Pydantic decorators `@field_validator` / `@model_validator` / `@computed_field` | 1 / 2 / 1 validators | none | 0 facts or links |
| `SettingsConfigDict(...)` config constructor | 1 call | none | Not represented |
| FastAPI `response_model=` route declarations | 15 declarations | none in `support/python/web/fastapi` | Endpoints are found; no endpoint-to-schema link |
| SQLModel schema class methods (`model_validate`, `model_dump`, `sqlmodel_update`) | 12 call sites | `support/python/data/sqlmodel` | Typed method calls exist; no plain-Pydantic `BaseModel` equivalent folder |

### Async DB clients

| Form observed in `full-stack-fastapi-template` | Frequency | Current support folder | Current coverage |
|---|---:|---|---|
| Async SQLAlchemy engine/session (`create_async_engine`, `AsyncSession`, `async_sessionmaker`) | 0 | none (`support/python/data/sqlalchemy` is sync `Session`/`Query`) | Not covered; no library entries |
| Async drivers (`asyncpg`, `aiomysql`, `aiosqlite`, `asyncmy`, `aioodbc`) | 0 | none | No support folders or library entries |
| Async Psycopg (`psycopg.AsyncConnection`, `AsyncCursor`, awaited `execute`) | 0 | `support/python/data/psycopg` covers sync `psycopg`/`psycopg2` only | Async aliases missing; sync `Connection`/`Cursor` rules cover only sync receivers |
| Python `async def` / `await` outside DB | 1 `async def` (`health_check`), 0 `await` | `support/python/language` + `src/languages/python/link_infer.blood` | Generic async function return and `await` typing exists; `$W` and `asyncio` methods are in the language library; no async DB test |
| Sync Psycopg direct client use | 0 direct calls in this corpus (`psycopg` is the SQLModel URL driver) | `support/python/data/psycopg` | Sync `connect`/`Connection`/`Cursor`/`execute` covered by its example |

## Ranked gaps

Ranked by observed frequency and blast radius in the checked repository. Each
candidate is bounded to one support example and one real-repository check.

1. **Alembic literal table operations (52 literal-table `op.*` calls + 10
   `op.execute` SQL calls, 5 revisions, 0 links).**
   First bounded task candidate: add `support/python/data/alembic/`
   (`about.yaml`, `rules.yaml`, `library.yaml`, `example/`) with call rules
   for literal table arguments of `create_table`, `drop_table`, `add_column`,
   `drop_column`, `alter_column`, `create_index`, `drop_index`,
   `create_primary_key`, `drop_constraint`, `create_foreign_key`; emit table
   nodes/links from the enclosing `upgrade`/`downgrade` function and reuse the
   literal SQL table reader for `op.execute`. Folders:
   `support/python/data/alembic/`, plus `src/link/rules/` only if the shared
   rule form needs a table-argument keyword. Proof sketch: example input
   `def upgrade(): op.alter_column("item", "title", ...)` and
   `op.add_column("user", sa.Column(...))` with model declarations `Item`/`User`;
   expected `WRITES item` and `WRITES user` from `upgrade` (and no extra table
   nodes for unknown names); edge cases: dynamic table name -> no link,
   `op.f(...)` -> no guessed table, unknown table -> no wrong link,
   `op.execute("UPDATE item ...")` -> `WRITES item` via SQL text, and a
   lookalike project `op` object without `alembic.op` import -> no link.
   Real-repository check: all 52 literal table calls and 10 SQL calls in the
   5 revisions.

2. **Pydantic schema support folder (19 schema classes, 23 `Field` calls,
   4 validation/computed decorators, 1 `SettingsConfigDict`, 0 Pydantic
   folder).**
   First bounded task candidate: add `support/python/data/pydantic/`
   (`about.yaml`, `library.yaml`, `rules.yaml`, `example/`) that recognizes
   `pydantic.BaseModel` and `pydantic_settings.BaseSettings` classes (also
   imported aliases) and maps the shared model methods `model_validate`,
   `model_dump`, `model_copy`, `model_fields`, plus `Field(...)` calls to a
   pydantic schema type; keep validator findings out of the first task or add
   `field_validator`/`model_validator` as class facts only after the library
   proof passes. Proof sketch: example input
   `from pydantic import BaseModel; class UserIn(BaseModel): email: EmailStr`
   and `def parse(x): return UserIn.model_validate(x)`; expected the existing
   class node plus a typed `model_validate` call on the Pydantic schema (not
   `outside`), and `BaseSettings` subclasses recognized the same way; edge
   cases: local class named `BaseModel` without the import -> no Pydantic
   type, `ValidationError` -> not a schema, imported alias -> resolved,
   `Field` from a local project function -> no pydantic field fact.
   Real-repository check: `Settings`, `PrivateUserCreate`, and all 12 model
   method calls in the checked repository.

3. **SQLModel `Relationship` and foreign-key field mapping (2 `Relationship`
   declarations, 1 `foreign_key=` field, currently no `orm.Relation`).**
   First bounded task candidate: add `Relationship` to
   `support/python/data/sqlmodel/library.yaml` as `orm.Relation`, add `append`/`remove` to `writes` in `support/python/data/sqlmodel/rules.yaml`, and follow
   `Field(foreign_key="user.id")` (or `Relationship(back_populates=...)`) to
   the target table in the same model/relation form as
   `support/python/data/sqlalchemy`. Proof sketch: example input
   `class User(SQLModel, table=True): items: list[Item] = Relationship(back_populates="owner")`
   and `def add(user, item): user.items.append(item)`; expected `WRITES item`
   (or `WRITES user_items` association table when a secondary is present),
   with `Item` and `User` tables already mapped; edge cases: unknown target
   string -> no link, `Relationship` from a local name -> no relation,
   non-table SQLModel class -> no table, scalar `foreign_key` only -> table
   name from the target model, not the field name. Real-repository check:
   the 2 relationships and 1 foreign-key field in `models.py`.

4. **Async DB client aliases (0 observed in the one available corpus;
   frequency outside it not known).**
   First bounded task candidate: before implementation, run the same grep/AST
   count on a second public Python repository with async DB use; if present,
   extend `support/python/data/psycopg/library.yaml` with `AsyncConnection`,
   `AsyncCursor` and async `execute`/`fetchall`/`fetchone` methods (the existing
   `receiver_types` rules then apply), and add a separate bounded task for
   `support/python/data/sqlalchemy/` async engine/session (`create_async_engine`,
   `async_sessionmaker`, `AsyncSession`) once its use is counted. Proof sketch
   for the Psycopg task: input
   `async def load(conn: psycopg.AsyncConnection): await conn.execute("select * from item")`
   with a project table `item`; expected `READS item` from `load`, while a
   sync `Connection` keeps its existing link and an unknown awaited receiver
   gives no link; edge cases: `await` of unknown helper -> no link, `asyncpg`
   connection -> no link until its own support folder exists, dynamic SQL ->
   no link. Do not open implementation tasks for async drivers from this
   zero-hit corpus alone.

## Open

- Only one public Python data repository was available locally. The Alembic,
  Pydantic, and SQLModel counts are exact for `full-stack-fastapi-template`;
  async DB client frequency and SQLAlchemy 2 `Mapped`/`mapped_column` frequency
  need a second public repository before ranking them above the observed gaps.
- No wrong table links were found in this corpus: the 2 table nodes and
  48 `READS`/`WRITES` links match source queries and writes.
