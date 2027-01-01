# GraphQL and Apollo depth check

Checked 2026-12-31 from public sources present locally. No network was used. Public checkouts used:
`quarkus-quickstarts` at `89a14d4` (modules `microprofile-graphql-quickstart` and
`microprofile-graphql-client-quickstart`), the 14 public repositories under
`/path/to/corpora`, and the public-corpus measurement recorded in released
grafel's GraphQL schema rules (`relay`, `gqlgen`, `graphiql`, `graphql-js`, `apollo-client`).
No private repository name or path is used here.

Current support has no GraphQL or Apollo folder, no GraphQL extension, and no generated
table for either. `support/api/graphql/` exists only as the intended future location in
`docs/plan/support-folders.md`. The only current work is ordinary language extraction of
the functions and calls containing resolver/client code, without GraphQL semantics.

Counting rules:
- A schema/resolver form is counted per definition or annotation method in the public
  checkout. The released-grafel SDL count is quoted as file/field frequency; it was not
  re-run here.
- An Apollo operation is one root field (`Query`, `Mutation`, or `Subscription`) in a
  document. A wrapper call is one hook/client call site.
- Apollo real-use frequency is **not known**: none of the 14 local public checkouts has an
  `@apollo/client` dependency or a `.graphql`/`.gql` file. Its form list below comes from
  released grafel's verified cases, not from guessed local counts.

## Commands (every local number)

```sh
. tools/env.sh
C=/path/to/corpora
Q="$C/quarkus-quickstarts"
git -C "$Q" rev-parse --short HEAD                         # 89a14d4
D1="$Q/microprofile-graphql-quickstart"
find "$D1/src/main" -name '*.java' | wc -l                 # 5
grep -RhoE '@(GraphQLApi|Query|Mutation|Subscription|Source|Name|DefaultValue)(\([^)]*\))?' \
  "$D1/src/main" | sort | uniq -c | sort -k2
# 1 @DefaultValue("Skywalker"), 1 @GraphQLApi, 2 @Mutation, 1 @Name("filmId"),
# 2 @Query, 1 @Query("allFilms"), 1 @Source, 1 @Subscription
D="$Q/microprofile-graphql-client-quickstart"
find "$D/src/main" -name '*.java' | wc -l                  # 6
grep -RhoE '@GraphQLClientApi|Document query|operation\(|field\(' "$D/src/main" \
  | sort | uniq -c
# 1 @GraphQLClientApi, 1 Document query, 1 operation(, 6 field(
find "$C" -maxdepth 1 -mindepth 1 -type d | wc -l          # 14
find "$C" \
  -path '*/node_modules' -prune -o -path '*/.git' -prune -o \
  \( -name '*.graphql' -o -name '*.gql' -o -name '*.graphqls' \) -print | wc -l  # 0
grep -RIl --exclude='pnpm-lock.yaml' --exclude='package-lock.json' \
  --exclude='yarn.lock' --exclude-dir=.git --exclude-dir=node_modules \
  '@apollo/client' "$C" | wc -l                             # 0
find support -maxdepth 4 \( -iname '*graphql*' -o -iname '*apollo*' \) | wc -l  # 0
grep -ciE 'graphql|apollo' rules/endings.json             # 0
T=/tmp/T1200
GRAFEL_METRICS=0 ./grafel index "$D1" "$T/q-graphql"
# microprofile-graphql-quickstart: 7 files, 41 functions, 52 calls; java; 0.1 s
sqlite3 "$T/q-graphql/graph.db" \
  "select kind,count(*) from node group by kind order by kind;"  # 0|1, 1|13, 2|7, 3|7, 4|41
```

Released-grafel quote (`internal/engine/rules/graphql/frameworks/graphql_schema.yaml`):
1,907 real `.graphql`/`.gql` files in the five public repositories above; 160 carry SDL
definitions; a field-declaration pattern matched 1,429 times in those 160 files and 0
times in pure operation documents.

## Counts

### GraphQL schemas and resolvers

| Form | Frequency | Current coverage | Support folder |
|---|---:|---|---|
| SDL definitions in `.graphql`/`.gql`: `type`, `interface`, `input`, `enum`, `union`, `scalar`, `directive`, root `Query`/`Mutation`/`Subscription` | 160 of 1,907 real files; 1,429 field declarations in those files (released grafel corpus) | None: `.graphql`/`.gql` are not in `rules/endings.json`; no schema/type/field nodes or links | None; new `support/api/graphql/` |
| SDL `extend type` and federation directives (`@key`, `@external`, `@requires`, `@provides`) | Not known locally; released grafel calls its regex support partial | None | None; federation rules would live in `support/api/graphql/` |
| MicroProfile code-first resolver annotations: `@GraphQLApi`, `@Query`, `@Mutation`, `@Subscription`, `@Source`, `@Name`, `@DefaultValue` | One public quickstart module: 1 `@GraphQLApi`, 3 `@Query` (1 explicitly named, 2 bare), 2 `@Mutation`, 1 `@Subscription`, 1 `@Source`, 1 `@Name`, 1 `@DefaultValue` | None: indexed as ordinary Java methods (41 functions); 0 GraphQL endpoints or links | None; new `support/jvm/microprofile/graphql/` |
| Apollo Server / GraphQL Yoga resolver maps (`typeDefs` + `resolvers`) | Not known locally; released grafel lists resolver extraction only for its JS/TS resolver coverage | None | None; `support/typescript/web/apollo-server/` or a shared server folder when observed |

### Apollo client operations

| Form | Frequency | Current coverage | Support folder |
|---|---:|---|---|
| `gql`/`graphql` tagged or raw template document (`query`/`mutation`/`subscription`) in a const or inline argument | Not known: 0 `@apollo/client` checkouts and 0 `.graphql`/`.gql` files in 14 local public corpora; form verified in released grafel | None: no operation node or `FETCHES` link | None; new `support/typescript/web/apollo-client/` |
| Apollo hooks `useQuery`, `useLazyQuery`, `useMutation`, `useSubscription` receiving an operation const or inline document | Not known locally; form verified in released grafel | None | None; new `support/typescript/web/apollo-client/` |
| Operation const imported or re-exported from another file (for example generated `src/graphql/...`) | Not known locally; released grafel records this as unresolved by operation name | None | None; new `support/typescript/web/apollo-client/` |
| Apollo `client.query`/`client.mutate` with `{ query }` or `{ mutation }` document | Not known locally | None | None; new `support/typescript/web/apollo-client/` |
| Standalone `.graphql`/`.gql` operation documents consumed by Apollo codegen | 0 files in 14 local public corpora; released-grafel corpus has operation documents but no per-operation-kind count | None | None; `support/typescript/web/apollo-client/` plus `support/api/graphql/` for the document grammar |

Non-Apollo form observed in the same public quickstarts but not counted as Apollo: 1
`@GraphQLClientApi` interface method and 1 dynamic client document builder (1 `operation`,
6 `field` calls) in `microprofile-graphql-client-quickstart`; current coverage is none.

## Ranked gaps

1. **GraphQL SDL root-field reader.** Highest known real use (160 of 1,907 files, 1,429
   field declarations). Bounded task: read `.graphql`/`.gql` SDL files and emit one
   `http:GRAPHQL:/graphql/<Root>/<field>` endpoint per root `type Query`/`Mutation`/
   `Subscription` field, with no handler link because SDL has no function. Folders:
   `support/api/graphql/{about.yaml,rules.yaml,example/}`, `src/documents/graphql/`,
   and `docs_candidate` in `src/systems/documents/unit.blood`. Proof sketch: input
   `type Query { film(id: ID!): Film } type Film { title: String }` gives
   `endpoint http:GRAPHQL:/graphql/Query/film`; `Film.title` is not an endpoint; a
   comment or `extend type` does not create a root endpoint until its own task; an
   operation-only file gives no schema endpoint; malformed input gives nothing.
2. **Apollo `gql` document and hook operation links.** First Apollo implementation task;
   frequency must be measured on a public Apollo checkout before the task is sized.
   Bounded task: parse same-file const or inline `gql`/`graphql` documents and link
   `useQuery`/`useLazyQuery`/`useMutation`/`useSubscription` calls to each document root
   field (`Query`/`Mutation`/`Subscription`). `FETCHES` is a new link kind, so also
   `src/link/lean/part.blood`, `src/link/rules/rules.blood`, `src/core/rules.blood`
   (or `REQUESTS` to the gap 1 endpoint). Folders:
   `support/typescript/web/apollo-client/{about.yaml,rules.yaml,example/}`, new
   `src/languages/typescript/link/graphql.blood`, and any needed template fact in
   `src/languages/typescript/extract/text.blood`. Proof sketch: input
   `const GET_USER = gql\`query GetUser { user { id } }\`` and
   `function UserList(){ useQuery(GET_USER) }` gives one `Query/user` operation and one
   `FETCHES` link from `UserList`; inline `mutation` gives `Mutation/<field>`; multi-root
   document gives one per root field; fragment-only and REST `fetch` give nothing;
   unknown/malformed document gives nothing. Imported consts stay unresolved until gap 4.
3. **MicroProfile GraphQL root resolver annotations.** Known local use (7 resolver
   annotations in one public quickstart). Bounded task: table rules for `@GraphQLApi` and
   root `@Query`/`@Mutation`/`@Subscription` methods, using explicit `@Query("name")`
   names and the observed resolver method's declared name only where the spec confirms
   it; leave `@Source` and custom `@Name` argument mapping for the next JVM task.
   Folders: `support/jvm/microprofile/graphql/{about.yaml,rules.yaml,example/}`; add
   `src/languages/java/nodes/link_nodes_meta.blood` only if the table cannot express the
   root marker. Proof sketch: `@GraphQLApi class FilmResource { @Query("allFilms")
   List<Film> all() }` gives `http:GRAPHQL:/graphql/Query/allFilms` linked to that method;
   a class without `@GraphQLApi` or a non-GraphQL annotation gives nothing; `@Source`
   gives no root endpoint in this task.
4. **Imported Apollo operation constants.** Frequency not known; depends on gap 2.
   Bounded task: follow `import { GET_USER } from "./queries"` and re-exports to a
   same-project `gql` const; if the target is missing or outside the project, keep the
   call unresolved without inventing a field. Folders:
   `support/typescript/web/apollo-client/`, `src/languages/typescript/link/graphql.blood`,
   `src/languages/typescript/modules/link_paths.blood`. Proof sketch: imported const links
   to its `Query/user` operation; a same-named const in another module does not link; a
   missing target leaves only an unresolved operation reference.
5. **Apollo `client.query`/`client.mutate` methods.** Frequency not known; lower because
   no local public example proves frequency. Bounded task: recognise
   `client.query({ query: DOC })` and `client.mutate({ mutation: DOC })` for a same-file
   document and emit the same operation/`FETCHES` rows as hooks, without treating
   non-Apollo receivers as Apollo. Folders:
   `support/typescript/web/apollo-client/`, `src/languages/typescript/link/graphql.blood`,
   `src/systems/values/eval/call.blood` if receiver typing is needed, plus gap 2's link-kind files. Proof sketch:
   `client.query({ query: GET_USER })` gives `Query/user`; a plain `fetch` or an unknown
   receiver gives nothing; `mutate` gives `Mutation/<field>`.
6. **Federation SDL `extend type` and directives.** Frequency not known; released grafel
   reports partial coverage, so do not open before gap 1 and a public federation count.
   Bounded task: extend the SDL reader to record `@key` entity fields and `extend type`
   field owners without duplicating fields; leave cross-file subgraph merge for later.
   Folders: `support/api/graphql/`, `src/documents/graphql/`. Proof sketch:
   `type User @key(fields: "id") { id: ID! } extend type User { name: String }` records
   one `User` type with both fields and key `id`; a directive on a non-entity type gives
   no entity; unknown directive arguments give nothing.
