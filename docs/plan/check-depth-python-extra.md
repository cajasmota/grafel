# Python extra depth check: Starlette, Litestar, SQLModel and gRPC

Checked 2026-12-31. Read only; no program, support rule or example was changed.

Scope: Starlette routes and middleware, Litestar routes, SQLModel models,
fields, relationships and conversion calls, and Python gRPC/protobuf forms.
Counts come from the two public Python projects in the local corpora
(`full-stack-fastapi-template` at `7578e89`, 43 Python files, and
`flask-realworld-example-app` at `4b95fb2`, 30 Python files), the checked-in
`support/` and `examples/` Python fixtures, and a fresh
`./grafel index $F $T/fastapi`. The two public corpus checkouts were not available
in the review workspace, so the real-project counts below (44 fields, 19 classes,
23 `Field`, 48 links) were not re-run; local fixture and synthetic-index behavior
was verified.

**Evidence limit.** Neither local public Python project contains Starlette
routes, Litestar, a SQLModel relationship use beyond the two declarations in
the FastAPI template, or any Python gRPC/protobuf code. There is no `.proto`
reader in the program. Therefore real-project frequency for those forms is
**not known**; zero below means absent from these two projects and fixtures,
not absent from real projects. The only observed Starlette file is an import
and `add_middleware(CORSMiddleware, ...)` in the FastAPI template.

## Commands used

```sh
. tools/env.sh
F=<public full-stack-fastapi-template checkout>
L=<public flask-realworld-example-app checkout>
T=<temp dir>
GRAFEL_METRICS=0 ./grafel index "$F" "$T/fastapi"
D="$T/fastapi/graph.db"

# Python files and protocol-library imports in both public projects
find "$F" "$L" -name '*.py' | wc -l                         # 73
grep -RInE '^(from|import) (starlette|litestar|sqlmodel|grpc|google\.protobuf)' \
  "$F" "$L" --include='*.py' | wc -l                        # 21 (20 sqlmodel, 1 starlette)
find "$F" "$L" -name '*.proto' -o -name '*_pb2.py' \
  -o -name '*_pb2_grpc.py' | wc -l                          # 0

# SQLModel source forms in the FastAPI project
grep -RInE 'class [A-Za-z_][A-Za-z0-9_]*\((SQLModel|UserBase|ItemBase)' \
  "$F/backend" --include='*.py' | wc -l                     # 19 classes (13 direct, 6 via base)
grep -RIn 'table=True' "$F/backend" --include='*.py' | wc -l # 2
grep -RIn '__tablename__' "$F/backend" --include='*.py' | wc -l # 0
grep -RIn 'Field\(' "$F/backend" --include='*.py' | wc -l    # 23
grep -RIn 'Relationship(' "$F/backend" --include='*.py' | wc -l # 2
grep -RInE 'model_validate\(|model_dump\(|sqlmodel_update\(' \
  "$F/backend" --include='*.py' | wc -l                     # 12 (6 + 3 + 3)

# Graph coverage
sqlite3 "$D" "select count(*) from node where kind=7;"       # 23 FastAPI endpoints
sqlite3 "$D" "select count(*) from node where kind=9;"       # 2 SQLModel tables
sqlite3 "$D" "select name from node where kind=9 order by name;" # item, user
sqlite3 "$D" "select count(*) from link l join node t on t.id=l.dst
  where t.kind=9 and l.kind in (14,15);"                     # 48 READS/WRITES
sqlite3 "$D" "select count(*) from node where name='models.py' and kind=0;"
sqlite3 "$D" "select s.name,o.name,l.n from link l
  join node s on s.id=l.src join outside o on o.id=-l.dst
  where l.kind=1 and (o.name='ext:sqlmodel.Field.Field'
  or o.name='ext:sqlmodel.Relationship.Relationship');"      # Field 23, Relationship 2
sqlite3 "$D" "select s.name,o.name,count(*) from link l
  join node s on s.id=l.src join outside o on o.id=-l.dst
  where l.kind=1 and o.name like 'ext:sqlmodel.SQLModel.%'
  group by 1,2 order by 2,1;"                                # 6 validate, 3 dump, 3 update
sqlite3 "$D" "select o.name,l.kind from link l
  join outside o on o.id=-l.dst where o.name like '%starlette%';" # import only
sqlite3 "$D" "select count(*) from outside where name like '%grpc%'
  or name like '%protobuf%';"                               # 0

# Checked-in fixture scan for the same extra forms
grep -rInE '^(from|import) (starlette|litestar|grpc|google\.protobuf)\b' \
  support examples --include='*.py' | wc -l                  # 0
grep -rInE 'class [A-Za-z_][A-Za-z0-9_]*\([^)]*SQLModel' \
  support examples --include='*.py' | wc -l                  # 5 (3 table, 2 base)
```

## Counts

### Starlette routes and middleware

| Form | Frequency | Current coverage | Support folder |
|---|---:|---|---|
| `Starlette(routes=[Route("/x", handler, methods=["GET"])])` | 0 observed (0/73 public Python files; 0 fixtures) | No Starlette container or object-route rule; 0 endpoints | none (`support/python/web/starlette/` does not exist) |
| `WebSocketRoute("/ws", handler)` | 0 observed | Not read as an endpoint; ordinary Python classes/functions only | none |
| `Mount("/static", app=...)`, `Host("example.com", app=...)` | 0 observed | Not read; no mount/host node or link | none |
| `app.add_middleware(CORSMiddleware, ...)` with `starlette.middleware.cors` import | 1 site in `full-stack-fastapi-template/backend/app/main.py` (1 import, 1 call) | Import link `main.py -IMPORTS-> outside ext:starlette.middleware.cors`; 0 `CALLS` links for `add_middleware`/`CORSMiddleware`, 0 middleware nodes | none |
| `@app.get("/x")` on a Starlette app | 0 real; not a Starlette API (FastAPI lookalike) | FastAPI/Flask annotation rules require their own container constructors, so do not invent a Starlette endpoint | `support/python/web/fastapi/` for FastAPI only |

### Litestar routes

| Form | Frequency | Current coverage | Support folder |
|---|---:|---|---|
| `Litestar(route_handlers=[...])`, `Router(path="/api", route_handlers=[...])` | 0 observed (0/73 public Python files; 0 fixtures) | No Litestar container or router-prefix rule; 0 endpoints | none (`support/python/web/litestar/` does not exist) |
| Handler decorators `@get/post/put/patch/delete("/x")` | 0 observed | No Litestar rule; plain functions only, no endpoints | none |
| `Controller(prefix=...)` class with handler methods | 0 observed | Ordinary Python classes/methods; no controller or route link | none |
| `websocket("/ws")` / `WebSocketListener` | 0 observed | Not read as an endpoint | none |
| `Middleware(...)`, `Provide(...)`, `before_request`/`after_request` hooks | 0 observed | Ordinary calls/functions only; no middleware or provider link | none |

### SQLModel models and fields

Real source counts are from `full-stack-fastapi-template` (`backend/app/models.py` and `backend/app/**/*.py`); checked-in fixture counts are from `support/python/data/sqlmodel/example` and `support/python/data/sqlalchemy/example`.

| Form | Frequency | Current coverage | Support folder |
|---|---:|---|---|
| SQLModel class declarations (`class X(SQLModel):` or through a project SQLModel base) | 19 real (13 direct base, 6 via `UserBase`/`ItemBase`; 5 in fixtures: 3 table, 2 base) | 19/19 type nodes; inheritance `EXTENDS` links to `ext:SQLModel` or the project base; no table for the 17 non-table classes | `support/python/data/sqlmodel/` (`sqlmodel-model`) |
| Table models (`table=True`), inferred snake-case table names | 2 real (`User -> user`, `Item -> item`; 3 in fixtures including `Hero -> hero`) | 2/2 tables as kind-9 nodes with `MAPS_TO`; table links 48/48 (`user` 24 reads + 12 writes, `item` 6 reads + 6 writes) | `support/python/data/sqlmodel/`; `support/python/data/sqlalchemy/` for `orm.Model` tables |
| `__tablename__` override and `table=False` | 0 real; 0 fixtures for SQLModel | Rule declares `table_key: __tablename__` and `abstract_key: table`, but no SQLModel example exercises an override or explicit abstract class | `support/python/data/sqlmodel/` |
| Model fields / annotations | 44 real fields (3 fixture fields in `sqlmodel/example`) | 44/44 field rows with name and line; field `type` is empty for all 44; no primary-key/foreign-key/default metadata | `support/python/data/sqlmodel/` (generic Python field extraction) |
| `Field(...)` calls (`primary_key`, `foreign_key`, `default_factory`, constraints) | 23 real (`Field` call argument forms: 2 primary key, 1 foreign key, 2 default factory; 1 in fixtures) | All 23 collated into one file-level external call edge `models.py -CALLS-> ext:sqlmodel.Field.Field` (`n=23`); no per-field constraint fact or key link | `support/python/data/sqlmodel/` |
| `Relationship(...)` (`back_populates`, bidirectional model pairs) | 2 real (`User.items` with `list[Item]`, `Item.owner` with `User \| None`; 0 fixtures) | Both collated into `models.py -CALLS-> ext:sqlmodel.Relationship.Relationship` (`n=2`); 0 model-to-model relation, 0 relation-to-table links | `support/python/data/sqlmodel/` (no relation rule) |
| Conversion calls `model_validate` (6), `model_dump` (3), `sqlmodel_update` (3) | 12 real | All 12 appear as `CALLS` to `ext:sqlmodel.SQLModel.model_validate/model_dump/sqlmodel_update`; library return types feed `session.add` table writes | `support/python/data/sqlmodel/` (`library.yaml`) |
| `select(...)`, `Session`, `delete/insert/update` reads/writes | 48 table links real (30 reads, 18 writes); 2 fixture links (1 read, 1 write) | Covered on `user`/`item` tables through `sqlmodel` + `sqlalchemy` rules | `support/python/data/sqlmodel/`; `support/python/data/sqlalchemy/` |

### Python gRPC and protobuf

| Form | Frequency | Current coverage | Support folder |
|---|---:|---|---|
| `.proto` `package`/`service`/`rpc` (unary and streaming) | 0 Python `.proto` files; 0 generated `*_pb2.py`/`*_pb2_grpc.py` in 73 public Python files and fixtures. Four `.proto` files exist only in Java/C# local corpora; no `.proto` ending/reader exists in the program | Not read; 0 RPC nodes | none |
| Generated servicer base and implementation (`class XServicer(pb2_grpc.XServicer)`) | 0 observed | Ordinary Python class/method nodes; no RPC implementation link | none |
| Server registration `grpc.server(...)`, `add_XServicer_to_server(servicer, server)`, `add_insecure_port` | 0 observed | Ordinary calls only if present; no server/service node or `IMPLEMENTS` link | none |
| Sync client `grpc.insecure_channel`/`secure_channel`, `pb2_grpc.XStub(channel)`, `stub.Method(req)` | 0 observed | Ordinary calls only if present; no client-to-RPC link | none |
| Async gRPC `grpc.aio.server`, `grpc.aio.insecure_channel`, `async def` servicer methods | 0 observed | No gRPC typing or async-servicer rule | none |
| Streaming calls, metadata, interceptors and errors (`yield` streaming, `context.abort`, `grpc.StatusCode`, `ServerInterceptor`, `UnaryUnaryClientInterceptor`) | 0 observed | Not read or linked | none |
| Proto message construction and serialization (`pb2.Request(...)`, `SerializeToString`, `ParseFromString`) | 0 observed | Ordinary classes/calls only; no protobuf message node | none |

### Coverage totals

| What | True | Found | Missing | Wrong |
|---|---:|---:|---:|---:|
| Starlette route endpoints in public projects | 0 | 0 | 0 | 0 |
| Starlette middleware call sites | 1 | 0 calls (import only) | 1 | 0 fake endpoints |
| Litestar route endpoints in public projects | 0 | 0 | 0 | 0 |
| SQLModel classes as types | 19 | 19 | 0 | 0 |
| SQLModel tables | 2 | 2 | 0 | 0 |
| SQLModel fields as named fields | 44 | 44 | 0 | 0 |
| SQLModel fields with stored type/metadata | 44 typed (23 with `Field(...)`) | 0 | 44 | 0 |
| SQLModel `Relationship` definitions | 2 | 2 external calls, 0 relation links | 2 relations | 0 |
| SQLModel conversion calls as calls | 12 | 12 | 0 | 0 |
| SQLModel table READS/WRITES links | 48 | 48 | 0 | 0 |
| Python gRPC services, RPCs, server/client links | 0 observed | 0 | 0 observed; not known in wild | 0 |

## Ranked gaps

Ranking uses observed frequency first, then boundedness and reuse of existing
rules. Unmeasured Starlette routes, Litestar and gRPC remain below observed
SQLModel gaps; their ordering is by foundation reuse, not by a claim of low
real-world use.

1. **SQLModel relationships and foreign-key links are absent.**
   Frequency: 2 real `Relationship(...)` definitions across both models, 1
   `Field(foreign_key="user.id")` and 2 table models in the FastAPI project.
   Current support: both Relationship calls collapse to one external call edge
   (`n=2`), and fields have names but no target/model relation; the graph cannot
   answer `User <-> Item` or which field owns the foreign key.
   **First bounded task candidate:** map `sqlmodel.Relationship` to the existing
   relation model and record one relation per annotated field (`items: list[Item]`,
   `owner: User | None`) plus its foreign-key target table; keep `MAPS_TO` and
   `READS`/`WRITES` unchanged. Folders:
   `support/python/data/sqlmodel/library.yaml`, `support/python/data/sqlmodel/rules.yaml`,
   `src/languages/python/orm.blood` if the capital `Relationship` constructor
   needs the existing `orm.Relation` rule, and
   `support/python/data/sqlmodel/example/`. Proof sketch: add a two-model
   `back_populates` pair with `list[Child]` and `Parent | None` to the fixture;
   before there are two external calls and 0 relation links, after each field
   has one relation edge to the target model/table and a foreign-key field
   targets its table; a `Relationship` on a non-SQLModel class, a string target
   that resolves to no model, or a dynamic/annotation-free target keeps no
   guessed link; bidirectional pairs link once per direction and the existing
   2 table mappings plus 48 table links stay exact.

2. **SQLModel field types and `Field(...)` metadata are not stored.**
   Frequency: 44 real fields across 19 classes, of which 23 use `Field(...)`
   (2 primary keys, 1 foreign key, 2 default factories); 44/44 names are found
   but 0/44 types or constraints are stored. `Field(...)` is visible only as a
   collated external call (`n=23`), so field shape and key constraints cannot be
   queried.
   **First bounded task candidate:** write the annotation type text on Python
   class fields (for example `int`, `str`, `datetime | None`, `list[Item]`) and
   literal `primary_key`/`foreign_key` values as field facts; leave dynamic
   defaults and expressions as written/unknown. Folders:
   `src/languages/python/extract.blood` (field rows), `src/languages/python/nodes.blood`
   if field rows carry it, and
   `support/python/data/sqlmodel/example/` (plus expected graph). Proof sketch:
   fixture field `id: int = Field(primary_key=True)` and
   `owner_id: int = Field(foreign_key="user.id")` get types `int` and literal key
   facts; `name: str` gets type `str`; an unannotated field or
   `default_factory=uuid.uuid4` keeps no guessed literal value; existing 44
   field names and 2 table mappings are unchanged. Edge cases: union and
   generic annotations keep their written text, a string forward reference is
   not resolved to a table here, and a same-named `Field` imported from another
   module does not become a SQLModel constraint.

3. **One real Starlette middleware use has no call link.**
   Frequency: 1 call site in the FastAPI template (`app.add_middleware(
   CORSMiddleware, ...)` with `from starlette.middleware.cors import
   CORSMiddleware`); graph has 1 import link and 0 `CALLS` for either the
   middleware class or `add_middleware`. This is the only observed Starlette
   form in the two local Python projects.
   **First bounded task candidate:** add `support/python/web/starlette/` with a
   minimal `rules.yaml`/example and emit calls from the enclosing file/function
   to `add_middleware` and its `CORSMiddleware` argument, without creating an
   endpoint; do not duplicate the FastAPI route rules. Proof sketch: the
   template line yields `main -> add_middleware` and `main -> CORSMiddleware`
   (or one documented middleware edge) at the call line while 23 FastAPI
   endpoints and `IMPLEMENTS` stay unchanged; a project-defined `add_middleware`
   method on an unrelated class, a dynamic middleware argument, and a
   same-named local class named `CORSMiddleware` produce no guessed link; no
   middleware node is claimed until real use asks for one.

4. **Starlette routes have no support folder or route reader.**
   Frequency: 0 observed route endpoints in the two local Python projects and
   checked-in fixtures; real-world frequency is not known. Current support:
   none; `Starlette(...)` and `Route(...)` are ordinary calls/classes, and
   `@app.get` is not a Starlette API.
   **First bounded task candidate:** add a minimal
   `support/python/web/starlette/` (`about.yaml`, `rules.yaml`, `example/`)
   that reads `Starlette(routes=[Route("/health", handler, methods=["GET"])])`
   vertically and emits `http:GET:/health` with `handler -IMPLEMENTS->`; keep
   `WebSocketRoute`/`Mount`/`Host` as explicit missing forms for later. Folders
   may also need `src/languages/python/routes_boxes.blood` or `link_nodes.blood`
   if the existing route rule cannot express a list of Route constructor calls.
   Proof sketch: one literal GET Route becomes one endpoint with its handler
   link, a `Route("/x", handler, methods=["POST", "PUT"])` makes two endpoints,
   and a lookalike `Route` imported from a project module or a dynamic path
   makes no endpoint; a route without a known handler keeps the address and
   emits no guessed link; FastAPI/Flask examples stay byte-identical.

5. **Litestar routes have no support folder or route reader.**
   Frequency: 0 observed in 73 public Python files and fixtures; real-world
   frequency is not known. Current support: none; no Litestar package rule,
   route container, decorator, controller or provider link exists.
   **First bounded task candidate:** add `support/python/web/litestar/`
   (`about.yaml` with package `litestar`, `rules.yaml`, `example/`) covering the
   smallest decorator and router form: `Litestar(route_handlers=[...])`,
   `Router(path="/api", route_handlers=[...])`, and
   `@get("/items/{item_id}")` on a handler function, emitting the existing
   `http:<VERB>:<path>` endpoint and `IMPLEMENTS` link. Folders:
   new `support/python/web/litestar/` and `src/languages/python/routes_boxes.blood`
   / `link_nodes.blood` only if the existing decorator rule cannot gate on a
   Litestar container. Proof sketch: a GET decorator under a `/api` Router gives
   `/api/items/{item_id}` with the handler; an unrelated `@get` decorator with
   no Litestar container, a dynamic path and a same-named controller method
   without a Litestar class base give no endpoint; `Controller`, websocket,
   middleware and `Provide(...)` stay explicitly listed missing forms for later
   tasks; FastAPI/Flask examples stay byte-identical.

6. **Python gRPC `.proto` RPC inventory reader is missing.**
   Frequency: 0 Python `.proto`/generated stub files in the two local public
   projects and fixtures (4 `.proto` files exist only in Java/C# corpora); no
   `.proto` ending or reader exists in the program. Real-world Python gRPC use
   is not known.
   **First bounded task candidate:** add a minimal `.proto` reader (shared
   document reader, not Python-specific) that emits one RPC node per `rpc` in a
   `service` with normal name `grpc:/<package>.<Service>/<Method>`, reading only
   `package`, `service`, `rpc`, and the `stream` markers; register `.proto` in
   `rules/endings.json` and the document/cross step. Folders:
   `src/systems/documents/` (or the existing document reader location),
   `rules/endings.json`, and a `.proto` example. Proof sketch:
   `package shop; service Orders { rpc Get(Req) returns (Resp); rpc Watch(Req)
   returns (stream Event); }` gives `grpc:/shop.Orders/Get` and
   `grpc:/shop.Orders/Watch` with unary/streaming facts; a service with no rpc,
   a malformed file, a comment containing `rpc`, and a message field give no
   node; no language-specific link is made by this task.

7. **Python gRPC servicers and server registration are not linked to RPCs.**
   Frequency: 0 observed; follows the missing `.proto` inventory above. Current
   support: none; Python methods and calls are generic only.
   **First bounded task candidate:** add a minimal
   `support/python/rpc/grpc/` after the RPC reader, recognizing generated
   servicer bases (`class OrdersServicer(pb2_grpc.OrdersServicer)`) and server
   wiring `grpc.server(...)`, `add_OrdersServicer_to_server(OrdersServicer(), server)`;
   link each matching servicer method `Get` to
   `grpc:/shop.Orders/Get` with `IMPLEMENTS`, and record no service node for
   unknown generated names. Folders: new `support/python/rpc/grpc/`
   (`about.yaml`, `library.yaml`/`rules.yaml`, `example/`) and the Python linker
   if a handler/registration edge is needed. Proof sketch: a generated-style
   `OrdersServicer.Get` plus `add_OrdersServicer_to_server` yields one
   `OrdersServicer.Get -IMPLEMENTS-> grpc:/shop.Orders/Get`; an unrelated
   class with a `Get` method, `UnimplementedOrdersServicer` alone, a dynamic
   registration target, and a service name with no matching RPC give no link;
   the `.proto` reader example remains unchanged and no HTTP endpoint is made.
   Async servicer methods are the same link after this task, but `grpc.aio`
   registration can be a separate follow-up.

8. **Python gRPC client channels and stubs are not linked to RPCs.**
   Frequency: 0 observed; follows the missing `.proto` inventory. Current
   support: none; `grpc.insecure_channel`/`secure_channel`, `XStub(channel)` and
   `stub.Get(req)` are ordinary calls at best.
   **First bounded task candidate:** in `support/python/rpc/grpc/` after the RPC
   reader and server rule, recognize a generated stub class
   `OrdersStub` constructed from a channel and a literal method call `stub.Get`
   as a client link from the calling function to `grpc:/shop.Orders/Get` (using
   the existing call/flow link form suitable for RPC clients). Folders:
   `support/python/rpc/grpc/library.yaml`/`rules.yaml`, the Python linker call
   rule, and `support/python/rpc/grpc/example/`. Proof sketch: `channel =
   grpc.insecure_channel("host:50051"); stub = pb2_grpc.OrdersStub(channel);
   stub.Get(req)` gives one caller link to `grpc:/shop.Orders/Get`; a dynamic
   stub class, an unrelated project `Get` method, a channel passed as an unknown
   parameter, and a streaming call give no guessed link; server links and all
   existing Python examples stay unchanged.

9. **Python gRPC async, streaming, status and interceptor forms remain unread.**
   Frequency: 0 observed; these are lower-priority breadth forms after the
   `.proto`, server and client basics above. Current support: none.
   **First bounded task candidate:** after gaps 6-8, add `grpc.aio` channel/
   server and streaming-call handling to `support/python/rpc/grpc/` only for
   the literal generated names and literal RPC method names, plus record
   `context.abort`/`set_code` and interceptor registrations as facts/calls
   without inventing endpoints. Folders: `support/python/rpc/grpc/` and the
   Python linker. Proof sketch: an `async def Get` servicer and
   `await stub.Get(req)` link to the same `grpc:/shop.Orders/Get` as the sync
   form, and `context.abort(grpc.StatusCode.NOT_FOUND, ...)` records a status
   fact on that method; a `stream` RPC keeps its streaming marker, a dynamic
   method name or non-gRPC `async def Get` makes no link, and interceptors do
   not fabricate RPC nodes. Missing forms listed for follow-up if not covered
   here: bidi streaming client iterators, custom `grpc.Channel` wrappers and
   generated-message field schemas.
