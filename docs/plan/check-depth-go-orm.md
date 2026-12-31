# Check on real projects: GORM and ent

Checked 2026-12-31. Scope: GORM models, associations and query builder, and ent
schemas. Two public Go projects are present in
`~/Developer/grafel-work/corpora/`: `golang-gin-realworld-example-app` at `de2be2a`
(`gorm.io/gorm` v1.25.12, 21 indexed files) and
`golang-echo-realworld-example-app` at `e578590`
(`github.com/jinzhu/gorm` v1.9.8, 25 indexed files). No ent repository is present
under the local corpora; ent counts are therefore not known and not guessed.

Counting rule for GORM table links: main code only (`*_test.go` excluded), one link
per named function, model table and direction. A terminal read (`First`, `Find`,
`Count`, `Take`, `Last`, `Scan`) is a `READS` link and a terminal write (`Create`,
`Save`, `Delete`, `Update`, `Updates`, `FirstOrCreate`) is a `WRITES` link.
`FirstOrCreate` is both. `Model`, `Where`, `Preload`, `Joins`, `Order`, `Offset`,
`Limit`, `Begin`, `Commit` and `Rollback` are chain calls and make no link alone.
`Preload("...")` is navigation like `Include`: its target table is not counted as a
separate link. Association `Find`/`Count` reads the target model table; many2many
`Append`/`Replace`/`Delete` writes the join table named by `many2many:`, while a
has-many `Append` writes the child model table. `Save(data interface{})` has an
unknown model and must not guess a link. `AutoMigrate` is schema setup, not a table
read/write; model tables are already known from their struct declarations.

## Commands (every number)

```sh
. tools/env.sh
T=/private/var/folders/6f/1pcqcm250bg1zc4w6yx1x5fm0000gn/T/opencode/t1206
GRAFEL_METRICS=0 ./grafel index ~/Developer/grafel-work/corpora/golang-gin-realworld-example-app $T/gin
GRAFEL_METRICS=0 ./grafel index ~/Developer/grafel-work/corpora/golang-echo-realworld-example-app $T/echo
G=~/Developer/grafel-work/corpora/golang-gin-realworld-example-app
E=~/Developer/grafel-work/corpora/golang-echo-realworld-example-app
git -C $G rev-parse --short HEAD  # de2be2a
git -C $E rev-parse --short HEAD  # e578590
git -C $G grep -l 'gorm.io/gorm' -- '*.go' | grep -v _test.go | wc -l  # 6 files
git -C $E grep -l 'github.com/jinzhu/gorm' -- '*.go' | grep -v _test.go | wc -l  # 5 files
git -C $G grep -o 'many2many:[^;"]*' -- '*.go' | grep -v _test.go | wc -l  # 2
git -C $E grep -o 'many2many:[^;"]*' -- '*.go' | grep -v _test.go | wc -l  # 4
git -C $G grep -oi 'foreignkey:[^;"]*' -- '*.go' | grep -v _test.go | wc -l  # 3
git -C $E grep -oi 'foreignkey:[^;"]*' -- '*.go' | grep -v _test.go | wc -l  # 2
git -C $G grep -o --no-color 'Association(' -- '*.go' | grep -v _test.go | wc -l  # 2
git -C $E grep -o --no-color 'Association(' -- '*.go' | grep -v _test.go | wc -l  # 12
git -C $G grep -o --no-color 'Preload(' -- '*.go' | grep -v _test.go | wc -l  # 10
git -C $E grep -o --no-color 'Preload(' -- '*.go' | grep -v _test.go | wc -l  # 30
for p in gin echo; do
  sqlite3 "$T/$p/graph.db" "select 'table_nodes',count(*) from node where kind=9 union all select 'maps',count(*) from link where kind=9 union all select 'main_reads',count(*) from link l join node s on s.id=l.src join node d on d.id=l.dst join file f on f.node=s.file where l.kind=14 and d.kind=9 and f.path not like '%_test.go' union all select 'main_writes',count(*) from link l join node s on s.id=l.src join node d on d.id=l.dst join file f on f.node=s.file where l.kind=15 and d.kind=9 and f.path not like '%_test.go' union all select 'junction_tables',count(*) from node where kind=9 and name in ('article_tags','favorites');"
done
# gin: 7, 7, 20, 6, 0
# echo: 5, 5, 25, 8, 0
```

Counted by reading every non-test Go file in both projects: the 12 models and their
forms, the 11 tagged association fields, the 14 association operations, the
terminal-call frequencies, the 8 missing main-code table links and the 1 wrong link
listed below.

## Counts

### GORM models

| Form | True | Found | Missing | Wrong | Current coverage |
|---|---:|---:|---:|---:|---|
| Model structs (`gorm.Model` or `gorm` tag) | 12 | 12 `MAPS_TO` | 0 | 0 | `support/go/data/gorm/rules.yaml` |
| — embedded `gorm.Model` | 10 | 10 | 0 | 0 | `model_base: gorm.Model`, `implements: [gorm.Model]` |
| — tag-only model (`primaryKey` / `primary_key`) | 2 | 2 | 0 | 0 | `tag: gorm` in the rule |
| Default plural table names | 12 | 12 correct | 0 | 0 | `table_format: "{plural}"`, GORM plural rules in `src/languages/go/tables.blood` |
| `TableName()` override | 0 | 0 | 0 | 0 | Rule supports it; only in `support/go/data/gorm/example` |
| `AutoMigrate(...)` calls | 9 call sites (8 gin + 1 echo), 12 models | 0 links | 0 table maps (already found from structs) | 0 | Not a read/write; no rule |

The gin project has 7 models: `ArticleModel`, `ArticleUserModel`, `FavoriteModel`,
`TagModel`, `CommentModel`, `FollowModel` (all embed `gorm.Model`) and `UserModel`
(tag-only, `gorm:"primaryKey"` and `column:` tags). The echo project has 5 models:
`Article`, `Comment`, `Tag`, `User` (all embed `gorm.Model`) and `Follow` (tag-only,
`gorm:"primary_key"` on two fields). All 12 table names match the source
(`article_models`, `article_user_models`, `favorite_models`, `tag_models`,
`comment_models`, `follow_models`, `user_models`, `articles`, `comments`, `tags`,
`users`, `follows`). There are no `TableName()` methods in either real project.

### GORM associations

| Form | True | Found | Missing | Wrong | Current coverage |
|---|---:|---:|---:|---:|---|
| Tagged association fields | 11 | 0 field links | not a table link | 0 | Tags stay on field facts; `support/go/data/gorm/rules.yaml` |
| — `many2many:` fields | 6 (gin 2, echo 4) | 0 | 0 field links | 0 | Tag parsed; no association emit |
| — `many2many:` distinct join tables (`article_tags`, `favorites`) | 2 | 0 nodes | 2 nodes | 0 | No table node is emitted from a tag |
| — `foreignkey:` / `ForeignKey:` has-many fields | 5 (gin 3, echo 2) | 0 | 0 field links | 0 | Target model tables are mapped |
| Association `Find` / `Count` (reads) | 7 calls in 5 functions (gin 1; echo 6) | 5 target links, all correct | 0 | 0 | `Association` is a chain; target `Find`/`Count` links the model table |
| Association `Append` / `Replace` / `Delete` (writes) | 7 calls (Append 4, Replace 2, Delete 1) | 0 correct | 7 missing (5 join-table + 2 model-table) | 1 wrong | No association write rule |
| `Preload(...)` calls | 40 (gin 10, echo 30) | terminal read link only | 0 counted separate | 0 | `Preload` is a chain; navigation not counted as a table link |
| Raw `Joins(...)` strings | 2 (gin `FindManyArticle`) | receiver model link only | 0 separate | 0 | One string mentions missing `article_tags` join table |

Association write calls by file:line (all missing their correct link except where
noted):

- gin `articles/models.go:320` `ReplaceTags` -> `Association("Tags").Replace` writes
  `article_tags`.
- echo `store/article.go:64` `CreateArticle` -> `Association("Tags").Append` writes
  `article_tags`; `:101` `UpdateArticle` -> `Association("Tags").Replace` writes
  `article_tags`.
- echo `store/article.go:253` `AddComment` -> `Association("Comments").Append`
  writes `comments`.
- echo `store/article.go:297` `AddFavorite` -> `Association("Favorites").Append`
  writes `favorites`.
- echo `store/article.go:304` `RemoveFavorite` -> `Association("Favorites").Delete`
  should write `favorites`; graph instead has `RemoveFavorite -WRITES-> users`
  (line 304, from the `&usr` argument). That is the one wrong link.
- echo `store/user.go:60` `AddFollower` -> `Association("Followers").Append` writes
  `follows`.

Covered association reads: gin `getComments -> comments`; echo `ListByTag ->
articles` (`Find` and `Count` collapse to one link), `ListByWhoFavorited ->
articles` (`Find` and `Count`), `ListFeed -> follows`, `RemoveFollower -> follows`.

### GORM query builder

Main-code terminal and chain method frequencies (both projects):

| Method | Gin | Echo | Total | Coverage |
|---|---:|---:|---:|---|
| `First` | 11 | 12 | 23 | Read link on resolved model |
| `Find` | 9 | 13 | 22 | Read link on resolved model |
| `Count` | 4 | 5 | 9 | Read link on resolved model |
| `FirstOrCreate` | 3 | 0 | 3 | **Missing** read + write (6 links) |
| `Create` | 1 | 2 | 3 | Write link |
| `Save` | 2 | 0 | 2 | Unknown `interface{}` argument, no link (correct) |
| `Delete` (model call) | 3 | 3 | 6 | Write link (one association Delete is wrong, above) |
| `Update` | 0 | 2 | 2 | Write link |
| `Updates` | 1 | 0 | 1 | Write link |
| `Model` | 8 | 17 | 25 | Chain |
| `Where` | 28 | 19 | 47 | Chain |
| `Preload` | 10 | 30 | 40 | Chain (not a separate link) |
| `Association` | 2 | 12 | 14 | Chain; writes incomplete (above) |
| `Joins` | 2 | 0 | 2 | Chain; raw SQL join table not linked |
| `Select` / `Group` | 1 / 1 | 0 / 0 | 1 / 1 | Chain |
| `Order` / `Offset` / `Limit` | 2 / 2 / 2 | 5 / 5 / 5 | 7 / 7 / 7 | Chain |
| `Unscoped` | 1 | 0 | 1 | Chain |
| `Begin` / `Commit` | 1 / 1 | 2 / 2 | 3 / 3 | Chain; transaction variables still link |
| `Rollback` | 0 | 8 | 8 | Chain |

The 3 `FirstOrCreate` calls are all in gin: `GetArticleUserModel`
(`articles/models.go:63` -> `article_user_models`), `favoriteBy` (`:132` ->
`favorite_models`) and `following` (`users/models.go:105` -> `follow_models`).
Each should give one `READS` and one `WRITES`: 3 calls, 6 missing links.

| Project | Ordinary model-table links true | Found correct | Missing | Wrong |
|---|---:|---:|---:|---:|
| gin | 32 | 26 | 6 (`FirstOrCreate`) | 0 |
| echo | 34 | 32 | 2 (`AddComment -> comments`, `AddFollower -> follows`) | 1 (`RemoveFavorite -> users`) |
| **Total** | **66** | **58** | **8** | **1** |

The graph also has 0 nodes for the 2 distinct many2many join tables, and 0 links
for the 5 missing join-table writes.

### ent schemas

No ent repository is present in the local corpora: no `go.mod` or `*.go` under
`~/Developer/grafel-work/corpora/` imports `entgo.io/ent`. There is no
`support/go/data/ent/` folder and no ent rule or generated table. Counts are not
known; no form frequency is invented.

| Form | Frequency observed | Current support folder | Status |
|---|---:|---|---|
| `type X struct { ent.Schema }` schema | not known (0 repos) | none (`support/go/data/ent/` absent) | not counted |
| `Fields()` with `field.String/Int/Time/Bool/...("x")` | not known | none | not counted |
| `Edges()` with `edge.To/From(...).Ref(...)` | not known | none | not counted |
| Typed client `client.<Entity>.Query/Create/Update/Delete` | not known | none | not counted |
| `client.Schema.Create(ctx)` migration | not known | none | not counted |

## Ranked gaps

| Rank | Gap / form | Frequency (real) | Current support folder | First bounded task candidate | Proof sketch |
|---:|---|---|---|---|---|
| 1 | GORM `many2many:` join tables + association writes; wrong `.Delete(&usr)` target | 2 join table nodes missing; 5 join-table write links missing (`article_tags` 3, `favorites` 2); 1 wrong link | `support/go/data/gorm/rules.yaml`, `src/languages/go/tables.blood` | Emit shared join-table nodes from `many2many:<name>` tags and resolve `Association(name).Append/Replace/Delete` writes to `article_tags`/`favorites` (never to the argument's model). Add the forms to `support/go/data/gorm/example/`. | On the two projects: 2 new table nodes `article_tags`, `favorites`; 5 new WRITES; `RemoveFavorite -WRITES-> users` gone and `RemoveFavorite -WRITES-> favorites` present; all other 58 correct model links unchanged. Edge cases: field without `many2many` adds nothing; unknown association name adds nothing; `Association("Tags").Find/Count` still reads `tags`; join table shared by two models is one node. |
| 2 | GORM `FirstOrCreate` | 3 calls, 6 missing links (READS + WRITES) | `support/go/data/gorm/rules.yaml` (+ example) | Add `FirstOrCreate` to `reads` and `writes` in the `gorm-model` rule and make `src/languages/go/tables.blood` emit both READS and WRITES for one call; add one example call. | Add `db.FirstOrCreate(&f, &models.FavoriteModel{})` to `support/go/data/gorm/example`; expect `favorite_models` READS and WRITES. Reindex gin: 6 new links on `GetArticleUserModel`, `favoriteBy`, `following`; echo unchanged (0 calls). Edge cases: unknown/dynamic argument gives no link; `FirstOrCreate` with a named variable resolves its model. |
| 3 | GORM has-many association writes | 2 calls, 2 missing links (`AddComment -> comments`, `AddFollower -> follows`) | `support/go/data/gorm/rules.yaml`, `src/languages/go/tables.blood` (+ example) | Resolve `Association("Comments").Append(c)` and `Association("Followers").Append(...)` to the association target model table as `WRITES`, without treating the argument as the target. | Reindex echo: `AddComment -WRITES-> comments` and `AddFollower -WRITES-> follows` appear; existing association `Find`/`Count` reads unchanged. Edge cases: `Find`/`Count` stays READS; unknown association name gives nothing; many2many keeps join-table target from gap 1. |
| 4 | GORM `AutoMigrate` migration links (low value: model maps already exist) | 9 call sites, 12 models, 0 wrong/missing maps | `support/go/data/gorm/rules.yaml`, `src/languages/go/tables.blood` | Only if accepted answers need migration callers: link `db.AutoMigrate(&Model{})` arguments to existing model tables (decision needed: read, write or a migration link). | No change to current 12 `MAPS_TO` required; do not invent a read/write if the answer only asks model tables. Proof must keep every current table link unchanged. |
| — | ent schemas | not known (0 repositories in local corpus) | none (`support/go/data/ent/` absent) | Blocked: add one public ent repository to the local corpus, run this check, then open the first small task (likely `ent.Schema` struct -> table node + `field.*`/`edge.*` forms). | After a corpus exists, record true/found/missing for schema tables and fields before implementing; do not add an ent rule from a guess. Proof sketch after corpus: one schema maps to one table node, unknown/helper structs give nothing, and current Go projects unchanged. |
