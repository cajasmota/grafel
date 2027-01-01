# Python web and data depth check

Checked 2026-12-31. This is a bounded inventory, not a full repository measurement:
no external corpus checkout was present in this worktree. Counts are occurrence
counts in the 215 checked-in Python files under `examples/` and `support/python/`,
plus the public-sample counts already recorded in `docs/plan/checks/python/python.md`
(2026-12-28). A checked-in count of 0 means the form is absent from these fixtures,
not absent from real projects. No private repository names or paths are used here.

The scan counts imports and syntactic forms; negative fixtures and ordinary test
functions are called out separately. Support folders named below are the current
coverage, not promises about unmeasured forms.

## Counts

### FastAPI

| Form | Count | Current support | Coverage |
|---|---:|---|---|
| Route decorators `@app.get/post/put/patch/delete`, `@router.*` | 34 | `support/python/web/fastapi` | Covered; earlier public sample 23/23 endpoints found |
| `@router.api_route(..., methods=[...])` emitting one endpoint per method | 1 | `support/python/web/fastapi` | Covered |
| `APIRouter`/`FastAPI` construction, `include_router(prefix=...)`, nested/chained routers, cycles | 25 constructors, 17 include calls | `support/python/web/fastapi` | Covered |
| `dependencies=[Depends(get_db)]` or parameter `Depends(...)` | 3 | `support/python/web/fastapi` | Partial: records a call to `fastapi.Depends.Depends`; does not link the handler to `get_db` |
| WebSocket routes (`@app.websocket`, `@router.websocket`) | 0 | none | Missing |
| Pydantic request/response models (`response_model=`, typed body) | 0 | none | Missing; see Pydantic |

### Flask

| Form | Count | Current support | Coverage |
|---|---:|---|---|
| `@app.route/get/post/put/patch/delete` and `@blueprint.route` with `methods=` | 11 | `support/python/web/flask` | Covered; earlier public sample 19/19 endpoints found |
| `Blueprint(url_prefix=...)`, `register_blueprint(url_prefix=...)`, replacement and nested prefixes | 4 registrations | `support/python/web/flask` | Covered |
| `add_url_rule`, `MethodView.as_view`, `MethodView` methods | 4 add_url_rule, 1 as_view, 1 MethodView class | `support/python/web/flask` | Covered for GET/POST/PUT/PATCH/DELETE |
| Error handlers and request hooks (`errorhandler`, `before_request`, `after_request`, `teardown_request`) | 0 | none | Missing (also must not become endpoints) |
| `MethodView.head`/`MethodView.options` and inherited view methods | 0 | `support/python/web/flask` | Missing |
| Flask-SQLAlchemy models, queries and relationships | 10 mapped models in support examples | `support/python/data/flask-sqlalchemy` | Covered; historical public gaps for association tables and relationships now have support examples |

### SQLAlchemy 2 / Alembic

| Form | Count | Current support | Coverage |
|---|---:|---|---|
| `DeclarativeBase`, `SQLModel(table=True)`, `db.Model` models and `__tablename__` | 12 model classes, 10 `__tablename__` | `support/python/data/sqlalchemy`, `support/python/data/sqlmodel`, `support/python/data/flask-sqlalchemy` | Covered; earlier public samples 2/2 and 5/5 mapped tables found |
| `select(...)`, `Session.execute/exec/scalars/get`, `Query.query.*` | 6 select, 13 session reads, 10 query calls | `support/python/data/sqlalchemy` | Covered |
| Session writes (`add`, `add_all`, `delete`, `merge`) and SQL statements (`insert`, `update`, `delete`) | 6 session writes | `support/python/data/sqlalchemy`, `support/python/data/flask-sqlalchemy`, `support/python/data/sqlmodel` | Covered |
| `relationship(...)`, association `Table(...)`, `secondary=`, `append/remove` | 3 relationship, 2 association definitions (+1 negative fixture) | `support/python/data/sqlalchemy` | Covered; earlier public association-table gap now has support examples |
| Model classmethods through mixins, factory-boy `Meta.model` | Supported examples only | `support/python/data/sqlalchemy`, `support/python/testing/factory-boy`, `support/python/web/flask-jwt-extended` | Covered |
| SQLAlchemy async (`AsyncSession`, `create_async_engine`, `async_sessionmaker`) | 0 | none | Missing; see async DB drivers |
| Alembic migration operations (`op.create_table`, `op.drop_table`, `op.add_column`, `op.drop_column`, `op.bulk_insert`, `op.execute`) | 0 | none | Missing |

### Pydantic

| Form | Count | Current support | Coverage |
|---|---:|---|---|
| `BaseModel` subclasses | 0 (excludes a Django `BaseModel` fixture) | none | Missing |
| `Field(...)`, `ConfigDict`, `TypeAdapter` | 0 | none | Missing |
| Validators (`field_validator`, `model_validator`, `validator`) | 0 | none | Missing |
| `model_validate`, `model_dump`, `model_dump_json` | 0; SQLModel library lists `model_validate`/`model_dump` only | none | Missing for Pydantic models |

### Async DB drivers

| Form | Count | Current support | Coverage |
|---|---:|---|---|
| SQLAlchemy async engine/session | 0 | none | Missing |
| `asyncpg`, `aiomysql`, `aiosqlite`, `asyncmy` connections and cursors | 0 | none | Missing |
| `motor` collection calls | 0 | `support/python/data/pymongo` mentions `motor` only for aggregation pipeline literals | Missing for collection receiver calls |
| `psycopg` async connection/cursor | 0 | `support/python/data/psycopg` | Sync `psycopg`/`psycopg2` covered; async forms missing |
| `aiobotocore` | 0 | `rules/calls/aws.json` gate only | Missing as async client usage |

### pytest

| Form | Count | Current support | Coverage |
|---|---:|---|---|
| Plain `def test_*` functions | 11 | Python function extraction | Covered as functions only |
| `@pytest.fixture`, fixture parameters in test functions, `yield` fixtures | 0 | none | Missing |
| `@pytest.mark.parametrize`, `pytest.raises`, `conftest.py` fixtures | 0 | none | Missing |
| `TestClient`/`AsyncClient` fixtures | 0 | none | Missing |
| Factory-boy model factories | Support example only | `support/python/testing/factory-boy` | Covered |

### boto3

| Form | Count | Current support | Coverage |
|---|---:|---|---|
| `boto3.client("service")` | 24 | `rules/calls/aws.json` gate, `support/python/cloud/lines` | Covered for listed services; support example covers S3/SQS |
| `boto3.resource("service")` and resource handles (`Table`, `Queue`, `Bucket`) | 4 | `rules/calls/aws.json` gates/handles | Partially covered through generic examples; no dedicated Python support example for DynamoDB resource |
| Service operations (`put_object`, `get_object`, `send_message`, `publish`, `put_item`, query/scan, `invoke`, etc.) | 33 | `rules/calls/aws.json` operations, `support/python/cloud/lines` | Covered for listed S3/SQS/SNS/DynamoDB/Kinesis/EventBridge/Step Functions/Lambda/Cognito operations |
| `boto3.Session(...).client/resource(...)` factories | 0 | none | Missing |
| Paginators/waiters (`get_paginator`, `get_waiter`) | 0 | none | Missing |
| `aiobotocore` async client/session | 0 | gate only | Missing |

## Ranked gaps

Ranking uses blast radius first where checked-in use is absent: a gap that affects
models, tables, endpoints or many callers comes before a rare helper. Counts stay
visible so a later public-repository check can reorder this list with real use.

1. **Pydantic models and validators — `support/python/data/pydantic`.**
   Count: 0 checked-in, but it is the missing model layer under FastAPI and many
   SQLModel projects. First task: add `rules.yaml` and `library.yaml` for
   `BaseModel`, `Field`, `field_validator`, `model_validator`, `model_validate`,
   `model_dump` and `ConfigDict`; emit types for model classes, never tables, and
   type the conversion calls. Proof sketch: a `BaseModel` example resolves
   `Item.model_validate(data)` and `item.model_dump()` as Pydantic calls and emits
   `type Item` with no `table` line; a plain class named `BaseModel` and a Django
   model stay unchanged.

2. **SQLAlchemy 2 async sessions — extend `support/python/data/sqlalchemy`.**
   Count: 0 checked-in; synchronous `Session` forms are covered and give a direct
   template. First task: map `create_async_engine`, `async_sessionmaker` and
   `AsyncSession`, and recognize `await session.execute(select(Model))`,
   `await session.scalars(...)`, `await session.get(...)` plus `add/delete/merge`
   as the same READS/WRITES as sync. Proof sketch: an async service emits the same
   `READS`/`WRITES` table rows as its sync twin; a locally defined async `execute`
   or unknown receiver emits no link.

3. **Alembic migration operations — `support/python/data/alembic`.**
   Count: 0 checked-in; no folder exists. First task: read `op.create_table`,
   `op.drop_table`, `op.add_column`, `op.bulk_insert` and literal `op.execute`
   SQL in migration scripts, reusing the existing datastore/SQL table forms.
   Proof sketch: a migration creates table `orders` and drops `old_orders`; a
   literal `op.execute("select * from orders")` reads `orders`; a table name from
   a variable stays unresolved.

4. **FastAPI `Depends` dependency links — `support/python/web/fastapi`.**
   Count: 3 checked-in, currently only recorded as an outside call to
   `fastapi.Depends.Depends`. First task: link a route handler to the dependency
   function named in `Depends(fn)` in its decorator or parameters, including
   nested `Depends` dependencies. Proof sketch: `@router.get(..., dependencies=
   [Depends(get_db)])` gives `handler -> get_db`; a local class named `Depends`
   and an unknown dependency name give no link.

5. **pytest fixture injection — `support/python/testing/pytest`.**
   Count: 0 checked-in (11 plain test defs are untyped functions). First task:
   add rules for `@pytest.fixture` functions and link a test function to a fixture
   when a parameter name matches a fixture, including `conftest.py` lookup.
   Proof sketch: `@pytest.fixture def db(): ...` and `def test_x(db): ...` yield
   a test-to-fixture link; a plain non-fixture parameter and a shadowed fixture
   give no link; a `yield` fixture still counts once.

6. **Async SQL drivers — `support/python/data/asyncpg` (and siblings).**
   Count: 0 checked-in; `psycopg` sync and `pymongo` sync are covered. First task:
   add receiver types and SQL read/write rules for `asyncpg` connections/cursors
   (`fetch`, `fetchrow`, `fetchval`, `execute`), `psycopg.AsyncConnection`, and
   the same minimal rules for `aiomysql`/`aiosqlite`. Proof sketch: awaited
   `conn.fetch("select * from claims")` reads `claims` and `cursor.execute(
   "insert into claims ...")` writes it; an unknown local `execute` emits no link.

7. **Motor collection calls — extend `support/python/data/pymongo`.**
   Count: 0 checked-in; `motor` already appears in pymongo pipeline `modules` but
   not on collection receivers. First task: add `motor.motor_asyncio.AsyncIOMotorCollection`
   receiver types for `find`, `find_one`, `insert_one`, `update_one`, `delete_one`
   and `aggregate`, reusing the pymongo collection rules. Proof sketch: an async
   helper calling `collection.find_one()` reads the named collection; a dict
   `.find` or unknown receiver stays unresolved.

8. **boto3 session factories and resource example — `support/python/cloud/lines`.**
   Count: 0 checked-in for `boto3.Session`; 24 client and 4 resource creations are
   covered, but resource/DynamoDB has no dedicated support example. First task:
   add a `boto3.Session().client(...)`/`.resource(...)` form and a support example
   with `ddb.Table(name).put_item(...)` plus SQS/SNS, using the existing AWS
   operations table. Proof sketch: session-created queue send and table write
   produce `SENDS_TO`/`WRITES`; `session.client(service_var)` with a non-literal
   service produces no link.

9. **Flask request hooks and extra view verbs — `support/python/web/flask`.**
   Count: 0 checked-in; core routes, blueprints, `add_url_rule` and `MethodView`
   are covered. First task: ensure `@app.errorhandler(404)` and
   `before_request`/`after_request` never emit endpoints, and add `head`/`options`
   handling for `MethodView`. Proof sketch: a Flask example with an error handler
   and a `MethodView.head` yields no endpoint for the error handler and a `HEAD`
   endpoint only for the view; a plain `head` method on a non-`MethodView` yields
   no endpoint.

Document proof: `test -f docs/plan/checks/python/web-depth.md`, both section
headings present, and `python3 tools/limits.py` reports no allowed-limit row.
