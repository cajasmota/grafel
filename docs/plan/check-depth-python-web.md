# FastAPI and Flask depth check: routes, dependencies, blueprints and decorators

Checked 2026-12-31, read only, on two public projects:

- `full-stack-fastapi-template` at `7578e89`: FastAPI, 43 Python files under
  `backend/`, 23 endpoints.
- `flask-realworld-example-app` at `4b95fb2`: Flask, 30 Python files, 19 endpoints.

Scope: routes, dependencies, blueprints (and FastAPI routers) and decorators on
route handlers. Numbers are from the sources and from a fresh
`./grafel index` of each project. The Flask project has no `url_prefix`, no
`add_url_rule`, no `MethodView`, and no `@app.route`; those forms exist only in
the support examples, so their real frequency is 0 here.

## Commands used

```sh
. tools/env.sh
F=<checkout of full-stack-fastapi-template>
L=<checkout of flask-realworld-example-app>
OUT=$TMP/check-py-web
./grafel index "$F" "$OUT/fastapi"   # 151 files, 23 endpoints, rule fastapi-route 23
./grafel index "$L" "$OUT/flask"     # 30 files, 19 endpoints, rule flask-route 19

# Endpoint coverage
sqlite3 "$OUT/fastapi/graph.db" "select extra,count(*) from node where kind=7 group by extra;"
sqlite3 "$OUT/flask/graph.db"   "select extra,count(*) from node where kind=7 group by extra;"
sqlite3 "$OUT/fastapi/graph.db" "select count(*) from link where kind=4;"  # 23
sqlite3 "$OUT/flask/graph.db"   "select count(*) from link where kind=4;"  # 19

# FastAPI real decorators / Depends forms
git -C "$F" grep -nE '@[A-Za-z_][A-Za-z0-9_]*\.(get|post|put|patch|delete|api_route|route)\(' -- 'backend/app/**/*.py' | wc -l  # 23
git -C "$F" grep -nE 'Depends\(' -- 'backend/app/**/*.py' | wc -l               # 10
git -C "$F" grep -nE 'dependencies=\[Depends' -- 'backend/app/**/*.py' | wc -l  # 6
git -C "$F" grep -nE 'APIRouter\(|include_router\(' -- 'backend/app/**/*.py'    # 6 + 6
sqlite3 "$OUT/fastapi/graph.db" "select count(*) from link l join node s on s.id=l.src join outside o on o.id=-l.dst where l.kind=1 and o.name='ext:fastapi.Depends.Depends';"  # 8

# Flask real decorators / blueprints
git -C "$L" grep -nE '@[A-Za-z_][A-Za-z0-9_]*\.route\(' -- '*.py' | wc -l          # 19
git -C "$L" grep -nE '^@(jwt_required|jwt_optional)$' -- '*.py' | wc -l             # 16
git -C "$L" grep -nE '@(marshal_with|use_kwargs)' -- '*.py' | wc -l                 # 24
git -C "$L" grep -nE 'Blueprint\(|register_blueprint\(' -- '*.py'                   # 3 + 3
sqlite3 "$OUT/flask/graph.db" "select o.name,count(*) from link l join outside o on o.id=-l.dst where l.kind=1 and o.name like '%flask_apispec%' group by o.name;"  # marshal_with 16, use_kwargs 8
sqlite3 "$OUT/flask/graph.db" "select count(*) from outside where name like '%jwt_required%' or name like '%jwt_optional%';"  # 0
```

`backend/app/api/deps.py` uses `except InvalidTokenError, ValidationError`
(syntax newer than Python 3.12's `ast`), so counts inside that one file were
read with `grep`/`sed`; the tree-sitter indexer read the file normally.

## Counts

### FastAPI (`full-stack-fastapi-template`)

| Area | Real form and frequency | Current coverage | Support folder |
|---|---|---|---|
| Routes | `@router.<verb>(path, ...)` verb decorators: 23 total (POST 10, GET 6, PATCH 3, DELETE 3, PUT 1); 5 multiline decorators; 1 async handler | 23/23 endpoints found with verb, full address and `IMPLEMENTS` handler; trailing `/` normalized; kwargs `response_model` 15, `dependencies` 6, `status_code` 1, `response_class` 1 are not stored | `support/python/web/fastapi/` (`fastapi-route`) |
| Routes | `@router.api_route(...)` | 0 real; covered by the support example | `support/python/web/fastapi/` (`fastapi-api-route`) |
| Blueprints / routers | `APIRouter(...)`: 6 (4 with literal `prefix=`); `include_router(...)`: 6 (5 router-to-router, 1 app include with `prefix=settings.API_V1_STR`); 1 conditional include under `settings.FASTAPI_ENV == "development"` | 23/23 endpoint addresses include router and `/api/v1` prefixes, including the conditional private router; no router nodes or graph `CALLS`/registration edges (0/6 include and 0/7 constructor links as graph relations) | `support/python/web/fastapi/` (`fastapi-router`, `fastapi-include`) |
| Dependencies | `Depends(...)`: 10 call sites: 6 route-level `dependencies=[Depends(get_current_active_superuser)]`, 3 module-level `Annotated[..., Depends(...)]` aliases (`SessionDep`, `TokenDep`, `CurrentUser`), 1 inline `Annotated[OAuth2PasswordRequestForm, Depends()]`; 4 provider targets (3 functions + `reusable_oauth2`) | 8/10 call sites appear as `CALLS` to outside `ext:fastapi.Depends.Depends`; 2 alias-line calls (`TokenDep`, `CurrentUser`) absent; 0/10 links to the provider function; `get_db`, `get_current_user`, `get_current_active_superuser` are plain functions (3 found) with no dependency edge | `support/python/web/fastapi/` (no dependency rule) |
| Dependencies | Endpoint injection through aliases: `SessionDep` in 19 handlers, `CurrentUser` in 12, both in 10; plus 6 route-level dependencies; 22/23 endpoints depend on at least one provider (`health_check` has none; `test_email` has route-level only) | Endpoint routes found, but dependency chain is absent: no handler→provider or provider→provider links (for example `get_current_active_superuser` → `get_current_user` → `get_db`/`reusable_oauth2` all 0) | none |
| Decorators | Non-route decorators stacked on route handlers | 0 real; other decorated functions are Pydantic validators, properties, classmethods and pytest fixtures, not web routing | `support/python/web/fastapi/` (route decorators only) |

### Flask (`flask-realworld-example-app`)

| Area | Real form and frequency | Current coverage | Support folder |
|---|---|---|---|
| Routes | `@blueprint.route('/api/...', methods=('X',))`: 19 (all literal path + single-method tuple: GET 10, POST 5, PUT 2, DELETE 2); path params `<slug>`, `<cid>`, `<username>` | 19/19 endpoints found with exact verb, address and `IMPLEMENTS` handler; params normalized to `{slug}`, `{cid}`, `{username}` | `support/python/web/flask/` (`flask-route`) |
| Routes | `@app.route`, `@app.get`, `add_url_rule`, `MethodView.as_view`, `Flask(...)`, `Blueprint(url_prefix=...)` | 0 real; covered by support example (`flask-app`, `flask-add-url-rule`, `flask-as-view`, `flask-view-get/post/put/patch/delete`) | `support/python/web/flask/` |
| Blueprints | `Blueprint('name', __name__)`: 3 (articles, user, profiles); `app.register_blueprint(bp)`: 3 (all in helper `register_blueprints(app)`, 0 `url_prefix`, 0 nested) | 3/3 blueprint constructors and 3/3 registrations hit rule counters (`flask-blueprint 3`, `flask-register-blueprint 3`); 19/19 routes found; no Blueprint node and 0 graph `CALLS` links for the 3 registrations (receiver `app` is an untyped helper parameter, call left out); no prefix in this corpus to test replacement | `support/python/web/flask/` (`flask-blueprint`, `flask-register-blueprint`) |
| Dependencies | FastAPI-style `Depends`/DI: 0 real. Flask-JWT loader registration: 1 `jwt.user_loader_callback_loader(jwt_identity)` + 1 `user_identity_loader`; `current_user` used 24 times | `support/python/web/flask-jwt-extended/library.yaml` resolves `current_user` through the registered loader (`flask-jwt-extended` example and corpus links work); no decorator rule for `jwt_required`/`jwt_optional` | `support/python/web/flask-jwt-extended/`; none for Flask DI (not used) |
| Decorators | Stacked handler decorators: bare `@jwt_required` 12 + `@jwt_optional` 4 = 16; call-form `@marshal_with(...)` 16 + `@use_kwargs(...)` 8 = 24. 18/19 handlers have 1–3 extra decorators; stack depth 0:1, 1:3, 2:8, 3:7 | Handler attribution stays correct 19/19 through stacking; the 16+8 call-form decorators appear 24/24 as `CALLS` to outside `ext:flask_apispec.*` at negative decorator lines; the 16 bare decorators have 0/16 links and no outside node; no `support/python/web/flask-apispec/` folder | `support/python/web/flask/` (attribution only); `support/python/web/flask-jwt-extended/` (loader only); no flask-apispec folder |

### Coverage totals

| What | True | Found | Missing | Wrong |
|---|---:|---:|---:|---:|
| FastAPI endpoints with function | 23 | 23 | 0 | 0 |
| Flask endpoints with function | 19 | 19 | 0 | 0 |
| FastAPI `Depends` provider edges | 10 | 0 | 10 | 0 |
| FastAPI router/include graph edges | 12 | 0 | 12 | 0 |
| Flask `register_blueprint` graph edges | 3 | 0 | 3 | 0 |
| Flask bare handler decorators as calls | 16 | 0 | 16 | 0 |
| Flask call-form decorators as calls | 24 | 24 | 0 | 0 |

No wrong endpoint address, verb, or handler was found in either project.

## Ranked gaps

### 1. FastAPI dependency graph is not recorded (10 `Depends` sites, 4 providers, 22/23 endpoints)

Highest use and blast radius: dependencies gate almost every endpoint, including
6 route-level `get_current_active_superuser` guards and 19/12 handlers using
`SessionDep`/`CurrentUser`. Today only 8 of 10 `Depends` calls reach the graph
as unresolved calls to `ext:fastapi.Depends.Depends`; the provider functions are
never linked, and the two `Annotated` alias calls disappear.

**First bounded task candidate:** Record FastAPI dependency edges from
`Depends(...)` in route decorators and handler signatures (including
`Annotated` aliases) to the provider function. Folders:
`support/python/web/fastapi/rules.yaml` and/or `library.yaml`,
`src/languages/python/routes_boxes.blood`, `src/languages/python/link_nodes.blood`,
with the support example under `support/python/web/fastapi/example/`.
Proof sketch: change `read_user_me` in `users.py` to take `user: CurrentUser`
(define the alias in `deps.py`) and keep `secure_user(db=Depends(get_db))`;
before the change the expected graph has no handler→provider link, after it has
`read_user_me -CALLS-> get_current_user` and `secure_user -CALLS-> get_db` at
the dependency line, one link per (handler, provider). Edge cases: `Depends()`
with no argument keeps the endpoint
and makes no provider link; a variable or non-project provider makes no link;
repeated `Depends(get_db)` on one handler makes one link; a local name shadowing
a provider is unresolved; `Security(...)` follows the same path; an unknown
alias target stays unresolved instead of guessing.

### 2. Flask bare decorators on routes are invisible (16 of 19 routes)

`@jwt_required` (12) and `@jwt_optional` (4) are on 16/19 route handlers. They
are not call expressions, so the graph has no call link and no outside node for
them; auth impact/flow cannot find protected endpoints. Call-form decorators
(`@marshal_with`/`@use_kwargs`, 24) are already present as external calls.

**First bounded task candidate:** Emit a call for a bare decorator on a function
and link it to the imported project function or outside symbol, keeping the
route handler's `IMPLEMENTS` link. Folders:
`src/languages/python/extract.blood` (emit bare decorator call rows),
`src/languages/python/link.blood` / `link_nodes.blood` (resolve and keep the
line), and `support/python/web/flask-jwt-extended/example/` for the proof.
Proof sketch: add a Flask route handler to the Flask-JWT-Extended example (or use
the Flask example) with `@jwt_required`; before there is no link, after the handler has
`-CALLS-> outside ext:flask_jwt_extended.jwt_required.jwt_required` at the
decorator line, and its endpoint still has the handler link. Edge cases: stacked
bare and call decorators keep the route; aliased import resolves by alias;
unknown bare name makes no guessed link (or `outside ?name` only when a project
function with that name exists); decorator on a class or method is handled the
same way; a string/false decorator or comment is not a call.

### 3. Blueprint/router registration is absent from the graph (3 Flask registrations, 6 FastAPI router includes, 12 FastAPI constructors/routers)

Route addresses are correct, but the registration calls themselves have 0 graph
edges in both projects. In Flask the 3 `app.register_blueprint(...)` calls in
the helper lose their calls because `app` is an untyped parameter; FastAPI's 6
`include_router` calls and 6 `APIRouter` constructions have no graph relation
either. A question about which module mounts which blueprint/router cannot be
answered from the graph.

**First bounded task candidate:** Record route-container construction and
registration as graph facts/edges (names and prefix facts) without changing
endpoint addresses. Folders: `src/languages/python/routes_boxes.blood`,
`src/languages/python/link_nodes.blood`, `support/python/web/flask/rules.yaml`,
`support/python/web/fastapi/rules.yaml`, plus the support examples.
Proof sketch: in the Flask example, `app.register_blueprint(user.views.blueprint, url_prefix="/v1")`
produces a registration edge from `create_app` to the user blueprint container
with prefix `/v1`; in the FastAPI example each `include_router` gives a
registration fact/edge for its target router and prefix. Edge cases: no prefix
uses the container's own prefix; Flask `url_prefix` replaces the blueprint
prefix, FastAPI joins router + include prefixes; conditional includes are still
static facts; unknown/dynamic target keeps no guessed edge; helper parameter
passed a `Flask()`/`APIRouter()` value counts.

### 4. Flask-APISpec decorator calls have no support folder (24 call-form decorators on 18/19 routes)

`@marshal_with(...)` (16) and `@use_kwargs(...)` (8) are found only as generic
outside calls to `ext:flask_apispec.*`; there is no support folder mapping them
to schemas or request processing. This is lower blast radius because the calls
and handlers are already visible and endpoint addresses are correct.

**First bounded task candidate:** Add a `support/python/web/flask-apispec/`
folder (`about.yaml`, `library.yaml` or `rules.yaml`) that identifies
`marshal_with`/`use_kwargs` receivers and their schema argument from the
Flask-JWT/APISpec decorator example, with no guessed schema link when the
argument is a call, variable, missing or unknown. Proof sketch: add a
`@marshal_with(article_schema)` handler to the support example; before it is
only `CALLS -> outside ext:flask_apispec.marshal_with.marshal_with`, after the
handler/decorator carries the schema reference from `library.yaml` while the
route address and handler link stay unchanged. Edge cases: decorator called
without argument, dynamic schema, stacked `@use_kwargs` then `@marshal_with`
order, and a same-named local decorator not counting as Flask-APISpec.
