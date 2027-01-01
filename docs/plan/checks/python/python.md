# Check on real projects: FastAPI, Flask, SQLAlchemy
Checked 2026-12-28. Projects (read only): `full-stack-fastapi-template` at 7578e89
(FastAPI + SQLModel + generated TypeScript client, 43 Python files) and
`flask-realworld-example-app` at 4b95fb2 (Flask + Flask-SQLAlchemy, 30 Python files).
The second project has no frontend.

Scope of a table read/write: a function body directly queries a model or
relationship collection, or calls `save/delete/update/create/add/append/remove`
on an instance/class of the model. Tests are included. Calling another project
helper, joined-table reads (for example `Article.query.join(User)`), and lazy
attribute loads (`comment.article`) are not expanded. This matches the intent
of grafel's `READS`/`WRITES` links.
## Commands used
```sh
F=$HOME/Developer/grafel-work/corpora/full-stack-fastapi-template
L=$HOME/Developer/grafel-work/corpora/flask-realworld-example-app
I=$PWD/.check-idx; ./grafel index "$F" "$I/fastapi"; ./grafel index "$L" "$I/flask"
D=$I/fastapi/graph.db; E=$I/flask/graph.db
# endpoints: graph nodes kind 7; source decorators
sqlite3 "$D" "select count(*) from node where kind=7"   # 23
sqlite3 "$E" "select count(*) from node where kind=7"   # 19
git -C "$F" grep -nE '@router\.(get|post|put|patch|delete)' -- 'backend/app/api/routes/*.py' | wc -l  # 23
git -C "$L" grep -nE '@blueprint\.route' -- 'conduit/*/views.py' | wc -l  # 19
# tables: graph nodes kind 9; source table declarations
sqlite3 "$D" "select count(*) from node where kind=9"   # 2
sqlite3 "$E" "select count(*) from node where kind=9"   # 5
git -C "$F" grep -n 'table=True' -- 'backend/app/models.py' | wc -l  # 2
git -C "$L" grep -n '__tablename__' -- 'conduit/*/models.py' | wc -l  # 5
git -C "$L" grep -n 'db.Table(' -- 'conduit/*/models.py' | wc -l      # 3
# table links found: kind 14 READS, 15 WRITES to a kind-9 node
sqlite3 "$D" "select t.name,l.kind,count(*) from link l join node t on t.id=l.dst where t.kind=9 and l.kind in (14,15) group by 1,2"
sqlite3 "$E" "select t.name,l.kind,count(*) from link l join node t on t.id=l.dst where t.kind=9 and l.kind in (14,15) group by 1,2"
sqlite3 "$E" "select count(*) from link l join node t on t.id=l.dst where t.kind=9 and l.kind in (14,15)"  # 51
# requests: graph link kind 22 REQUESTS; source UI calls and generated SDK URLs
sqlite3 "$D" "select count(*) from link where kind=22"   # 0
sqlite3 "$E" "select count(*) from link where kind=22"   # 0
grep -rn 'Service\.' "$F/frontend/src" --include='*.tsx' --include='*.ts' | grep -v '/client/' | wc -l  # 17
grep -c "url: '/api/" "$F/frontend/src/client/sdk.gen.ts"  # 23
```
The true link lists below come from reading the hits of:
`git -C $F grep -nE '(User|Item)(\.|\(|\.query)|session\.(add|delete|get|exec|refresh|execute)|select\(' -- 'backend/*.py' 'backend/**/*.py'`
and
`git -C $L grep -nE '(User|UserProfile|Article|Tags|Comment)(\.|\(|\.query)|\.(query|filter|filter_by|all|first|save|delete|update|create|append|remove)\b' -- '*.py'`.
## Numbers
### full-stack-fastapi-template
| What | true | found | missing | wrong |
|---|---:|---:|---:|---:|
| endpoints with their function | 23 | 23 | 0 | 0 |
| tables | 2 | 2 | 0 | 0 |
| READS/WRITES links, user + item | 48 | 48 | 0 | 0 |
| frontend→backend UI request call sites (16 distinct endpoints) | 17 | 0 | 17 | 0 |
| generated SDK request definitions (all 23 backend endpoints) | 23 | 0 | 23 | 0 |

All 23 endpoint addresses and handler functions match the source. The five
trailing slashes (`/items/`, `/reset-password/`, `/utils/test-email/`,
`/utils/health-check/`, `/private/users/`) are normalized away in both source
and graph. User table: true 24 reads + 12 writes, found the same. Item table:
true 6 reads + 6 writes, found the same.
### flask-realworld-example-app
| What | true | found | missing | wrong |
|---|---:|---:|---:|---:|
| endpoints with their function | 19 | 19 | 0 | 0 |
| mapped model tables | 5 | 5 | 0 | 0 |
| association `db.Table` tables | 3 | 0 | 3 | 0 |
| READS/WRITES links on the 5 mapped tables | 69 | 51 | 18 | 0 |
| READS/WRITES links on the 3 association tables | 11 | 0 | 11 | 0 |
| frontend→backend requests | 0 | 0 | 0 | 0 |

All 19 endpoints and handlers match (`<slug>`/`<cid>`/`<username>` are
normalized to `{slug}`/`{cid}`/`{username}`). Per mapped table, true/found
links: users 20/14, userprofile 11/7, article 24/24, tags 7/3, comment 7/3.
## Every difference
### FastAPI endpoints and tables
None. The 48 table links are exact: item 6 reads/6 writes, user 24 reads/12
writes, including tests (`tests/conftest.py:20,22`, `test_users.py`, etc.).
### FastAPI frontend requests (all missing)
Generated SDK definitions in `frontend/src/client/sdk.gen.ts`:
lines 31, 49, 62, 75, 93, 109, 123, 141, 155, 169, 187, 204, 222, 236, 250,
270, 281, 297, 311, 329, 343, 357, 376 (23 URLs). No REQUESTS link exists.
The 17 UI call sites (`Service.<method>`) that should reach an endpoint:

- `frontend/src/components/Admin/DeleteUser.tsx:34` → DELETE `/api/v1/users/{user_id}`
- `frontend/src/components/Admin/EditUser.tsx:78` → PATCH `/api/v1/users/{user_id}`
- `frontend/src/components/Admin/AddUser.tsx:75` → POST `/api/v1/users`
- `frontend/src/components/UserSettings/UserInformation.tsx:53` → PATCH `/api/v1/users/me`
- `frontend/src/components/UserSettings/ChangePassword.tsx:56` → PATCH `/api/v1/users/me/password`
- `frontend/src/components/UserSettings/DeleteConfirmation.tsx:28` → DELETE `/api/v1/users/me`
- `frontend/src/components/Items/AddItem.tsx:56` → POST `/api/v1/items`
- `frontend/src/components/Items/EditItem.tsx:62` → PUT `/api/v1/items/{id}`
- `frontend/src/components/Items/DeleteItem.tsx:34` → DELETE `/api/v1/items/{id}`
- `frontend/src/hooks/useAuth.ts:25` → GET `/api/v1/users/me`
- `frontend/src/hooks/useAuth.ts:31` → POST `/api/v1/users/signup`
- `frontend/src/hooks/useAuth.ts:42` → POST `/api/v1/login/access-token`
- `frontend/src/routes/recover-password.tsx:61` → POST `/api/v1/password-recovery/{email}`
- `frontend/src/routes/_layout/items.tsx:15` → GET `/api/v1/items`
- `frontend/src/routes/_layout/admin.tsx:15` → GET `/api/v1/users`
- `frontend/src/routes/_layout/admin.tsx:23` → GET `/api/v1/users/me`
- `frontend/src/routes/reset-password.tsx:86` → POST `/api/v1/reset-password`

### Flask endpoints and mapped tables
No endpoint difference. Missing mapped-table links (18), by table:

- users READ: `conduit/utils.py:7` (`jwt_identity`, `User.get_by_id`),
  `tests/test_models.py:24` (`test_get_by_id`, `User.get_by_id`).
- users WRITE: `conduit/user/views.py:65` (`update_user`, `user.update`),
  `tests/test_models.py:51` (`test_check_password`, `User.create`),
  `tests/test_models.py:42` (`test_factory`, `UserFactory(...)`),
  `tests/conftest.py:57` (`user.get`, `UserFactory(...)`).
- userprofile READ: `conduit/profile/models.py:31` (`is_following`, `self.follows`),
  `conduit/articles/models.py:105` (`favoritesCount`, `self.favoriters`).
- userprofile WRITE: `conduit/profile/views.py:32` (`follow_user`, `profile.save`),
  `conduit/profile/views.py:44` (`unfollow_user`, `profile.save`).
- tags READ: `conduit/articles/models.py:92` (`add_tag`, `self.tagList`),
  `conduit/articles/models.py:98` (`remove_tag`, `self.tagList`),
  `tests/test_models.py:143` (`test_add_tag`, `article.tagList`),
  `tests/test_models.py:152` (`test_remove_tag`, `article.tagList`).
- comment READ: `conduit/articles/views.py:143` (`get_comments`, `article.comments`),
  `conduit/articles/views.py:166` (`delete_comment_on_article`, `article.comments.filter_by`),
  `tests/test_models.py:181` (`test_make_comments`, `article.comments.all`).
- comment WRITE: `conduit/articles/views.py:167`
  (`delete_comment_on_article`, `comment.delete`).

No found link is wrong: all 51 point to a real query/write of the right table.
### Flask missing association tables (3 nodes, 11 links)
- `followers_assoc` (`conduit/profile/models.py:7`): READ `models.py:31`
  (`is_following`); WRITE `models.py:35` (`follow` append), `models.py:41`
  (`unfollow` remove).
- `favoritor_assoc` (`conduit/articles/models.py:12`): READ `models.py:89`
  (`is_favourite` filter), `models.py:105` (`favoritesCount`); WRITE
  `models.py:78` (`favourite` append), `models.py:84` (`unfavourite` remove).
- `tag_assoc` (`conduit/articles/models.py:16`): READ `models.py:92` (`add_tag`),
  `models.py:98` (`remove_tag`); WRITE `models.py:93` (`add_tag` append),
  `models.py:99` (`remove_tag` remove).

## Causes and where they belong
| Cause (form of writing) | count | belongs in |
|---|---:|---|
| OpenAPI-generated TypeScript client: `ItemsService.createItem({body})` in app, `client.post({url:'/api/v1/...'})` in `sdk.gen.ts`; `client` is the object returned by local `createClient()`, not `axios`; `sdk.gen.ts` imports no HTTP library and is not seeded | 17 UI + 23 SDK | `src/systems/values/eval/library.blood`, `call.blood`, `wrappers.blood`; seed/gates in `rules/needs/http.json` |
| SQLAlchemy relationship collections not typed/expanded: `Article.comments` (`relationship('Comment', lazy='dynamic')`), `self.follows`, `self.favoriters`, `self.tagList`; `append/remove/filter` on them; 3 `db.Table(...)` association definitions are not table nodes | 21 links + 3 tables | `src/languages/python/orm.blood`, `link_infer.blood`; `support/python/data/sqlalchemy/rules.yaml`, `support/python/data/flask-sqlalchemy/rules.yaml` (and a table form in `src/link/rules/rules.blood`) |
| `current_user` is an untyped `flask_jwt_extended` proxy: `user.update(...)`, `current_user.profile.save()` | 3 | `support/python/web/flask-jwt-extended/` (new), `src/languages/python/link_infer.blood`; loader `conduit/utils.py:6` returns the user |
| Model class methods from a project mixin: `User.get_by_id(...)` (`SurrogatePK.get_by_id` calls `cls.query.get`), `User.create(...)` (`CRUDMixin.create` calls `save`); `save/delete/update/create` calls on a model class are not typed | 3 (2 reads + 1 write) | `src/languages/python/orm.blood`, `link_infer.blood`; add `create` to `writes` in `support/python/data/flask-sqlalchemy/rules.yaml` and `support/python/data/sqlalchemy/rules.yaml` |
| Factory-boy model factories: `UserFactory(...)` with `Meta.model = User` in `tests/factories.py:20-28` | 2 | `support/python/testing/factory-boy/` (new rules); `src/languages/python/orm.blood` to follow `Meta.model` |
## Proposal (tasks, 10-20 minutes each, most frequent first)
1. **Seed and read config-object HTTP clients (FastAPI SDK, 17+23 missing).**
   Goal: a call `client.post({url: '/api/v1/x'})` in a generated SDK becomes
   `REQUESTS` to that endpoint and propagates to callers of `ItemsService.createItem`.
   Folders: `src/systems/values/eval/library.blood`, `call.blood`, `wrappers.blood`,
   `rules/needs/http.json`; test in `examples/` (no framework name in code).
   Example input: `class ItemsService { static create(o){ return client.post({url:'/api/v1/items/'}) } }`
   plus caller `AddItem(){ ItemsService.create(...) }`; output:
   `AddItem -REQUESTS-> http:POST:/api/v1/items`.
   Edge cases: method not in `verb` list -> no link; URL from variable -> no
   link; object with `method` only -> use `method`, default GET; relative URL
   joins baseURL; two callers -> two links, one endpoint.
2. **Association tables and relationship collections (3 tables, 21 links).**
   Goal: `x = db.Table('tag_assoc', ...)` is a `kind 9` table; queries and
   `append/remove` through `relationship(..., secondary=x)` link READS/WRITES.
   Folders: `src/languages/python/orm.blood`, `link_infer.blood`, `src/link/rules/rules.blood`;
   YAML in `support/python/data/sqlalchemy`, `flask-sqlalchemy`; example under
   `examples/sqlalchemy-relationships/`.
   Example input: `tag_assoc = db.Table("tag_assoc", ...)`; `Article.tagList =
   relationship('Tags', secondary=tag_assoc)`; `article.tagList.append(t)` and
   `article.comments.filter_by(id=1).first()`; output: table `tag_assoc`, table
   `comment`, `WRITE tag_assoc`, `READ comment`.
   Edge cases: `secondary='tag_assoc'` string -> resolve table by name; backref
   only -> link on the backref owner; unknown target string -> no table/link;
   `append` on scalar FK (`author=...`) -> WRITE target row only when model known.
3. **Type `current_user` and model operations through it (3 missing).**
   Goal: a `flask_jwt_extended` user-loader callback returning `User` gives
   `current_user` the type `User`, so `current_user.profile.save()` writes
   `userprofile` and `current_user.update(...)` writes `users`.
   Folders: new `support/python/web/flask-jwt-extended/` (about/rules/library),
   `src/languages/python/link_infer.blood`; example under `support/python/web/flask-jwt-extended/example/`.
   Example input: `jwt.user_loader_callback_loader(jwt_identity)` where
   `jwt_identity` returns `User.get_by_id(...)`; `current_user.profile.save()`;
   output: `WRITE userprofile`.
   Edge cases: loader callback returns unknown -> unresolved, no link; loader
   returns `None` -> no type; two loaders -> union only if same model; no
   callback in project -> unresolved, not a guess.
4. **Model class methods from mixins (`Model.get_by_id`, `Model.create`, 3 missing).**
   Goal: a call on a model class resolves a project/library classmethod: names
   in `writes` give WRITES, a method returning the model/query gives READS.
   Folders: `src/languages/python/orm.blood`, `link_infer.blood`; add `create`
   to `writes` in `support/python/data/{sqlalchemy,flask-sqlalchemy}/rules.yaml`;
   example in `examples/sqlalchemy-crud/`.
   Example input: `User.create(username='a')`; `User.get_by_id(1)` with
   `SurrogatePK.get_by_id` using `cls.query.get`; output: `WRITE users`,
   `READ users`.
   Edge cases: unknown classmethod -> no link; mixin method with no `cls`
   lookup -> no link; `build()`/`__init__` -> no write; method on an instance
   keeps existing READ/WRITE rules.
5. **Factory-boy model writes (2 missing).**
   Goal: calling `UserFactory()` records WRITE users when its `Meta.model` is
   `User` and it extends `SQLAlchemyModelFactory`.
   Folders: new `support/python/testing/factory-boy/rules.yaml`, `src/languages/python/orm.blood`;
   example in `support/python/testing/factory-boy/example/`.
   Example input: `class UserFactory(BaseFactory): class Meta: model = User`;
   `UserFactory(password='x')`; output: `WRITE users`.
   Edge cases: `UserFactory.build()` -> no write; `Meta.model` missing/unknown
   -> no link; subfactory -> only its own model; abstract factory -> no node.
