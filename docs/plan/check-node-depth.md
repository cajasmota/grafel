# Check on real projects: Node frameworks, Next.js routes and server actions

Checked 2026-12-31. Bounded expansion check (Express, Fastify, Koa, Next.js route handlers and server actions).
Measured on three public projects already present locally (read only):
`node-express-realworld-example-app` at `30b68e1` (Express), `demo` (official Fastify demo) at `d4ee38f`
(Fastify), and `dub` at `583cebf` (Next.js route handlers and server actions). No Koa project is present in
the locally available corpora, so Koa forms and frequency are **not known** and are not guessed.
"True" is read from source with `git grep` and reading the files, never from grafel.

## Commands

```sh
. tools/env.sh
E=~/Developer/grafel-work/corpora/node-express-realworld-example-app
F=~/Developer/grafel-work/corpora/demo
D=~/Developer/grafel-work/corpora/dub
T=/private/var/folders/6f/1pcqcm250bg1zc4w6yx1x5fm0000gn/T/opencode/T1154idx
GRAFEL_METRICS=0 ./grafel index "$E" "$T/express"
GRAFEL_METRICS=0 ./grafel index "$F" "$T/demo"
GRAFEL_METRICS=0 ./grafel index "$D" "$T/dub"

# Express source and graph
git -C "$E" grep -nE '^(router|app)\.(get|post|put|patch|delete)\(' -- 'src' | wc -l       # 20 (19 router, 1 app)
git -C "$E" grep -nE '\.use\(' -- 'src' | wc -l                                          # 11 (5 in routes.ts, 6 in main.ts)
git -C "$E" grep -nE 'auth\.(required|optional)' -- 'src' | wc -l                         # 17 middleware args
sqlite3 "$T/express/graph.db" "select count(*) from node where kind=7"                   # 20
sqlite3 "$T/express/graph.db" "select count(*) from link l join node d on d.id=l.dst where l.kind=4 and d.kind=7"  # 20

# Fastify source and graph
git -C "$F" grep -nE 'fastify\.(get|post|put|patch|delete)\(' -- 'src/**/*.ts' | wc -l     # 14
git -C "$F" grep -hoE 'fastify\.(get|post|put|patch|delete)\(' -- 'src/**/*.ts' | sort | uniq -c
# 6 get, 4 post, 2 delete, 1 patch, 1 put
git -C "$F" grep -nE 'fastify\.register\(' -- 'src' | wc -l                               # 7 (3 fastifyAutoload in app.ts, 4 external plugins)
# options object between path and handler counted by reading the 14 calls: 13 with options, 1 without
sqlite3 "$T/demo/graph.db" "select count(*) from node where kind=7"                       # 0

# Next.js route handlers source and graph
git -C "$D" ls-files 'apps/web/app/**/route.ts' 'apps/web/app/**/route.tsx' | wc -l        # 210 route files
git -C "$D" grep -rhE '\bexport\s+(async\s+)?(function|const)\s+(GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS)\b' \
  $(git -C "$D" ls-files 'apps/web/app/**/route.ts' 'apps/web/app/**/route.tsx') | wc -l   # 256 direct exports
git -C "$D" grep -lE 'export \* from' -- $(git -C "$D" ls-files 'apps/web/app/**/route.ts' 'apps/web/app/**/route.tsx') | wc -l  # 18 files
sqlite3 "$T/dub/graph.db" "select count(*) from node where kind=7 and extra='next-app-route'" # 304
sqlite3 "$T/dub/graph.db" "select count(*) from link l join node d on d.id=l.dst where l.kind=4 and d.kind=7" # 301

# Next.js server actions source and graph
git -C "$D" grep -lE "^[\"']use server[\"']" -- '*.ts' '*.tsx' | wc -l                    # 33 files (all at line 1)
git -C "$D" grep -nE 'use server' -- '*.ts' '*.tsx' | wc -l                               # 33 occurrences (no inline function-body directive)
git -C "$D" grep -lE "from ['\"].*actions/" -- 'apps/web/**/*.ts' 'apps/web/**/*.tsx' | wc -l  # 29 importing files
git -C "$D" grep -nE 'useActionState\(' -- 'apps/web/**/*.tsx' 'apps/web/**/*.ts' | wc -l  # 2
sqlite3 "$T/dub/graph.db" "select n.name,n.kind from node n where n.name in ('verifyPassword','setDefaultFolderAction','updateStripeSettingsAction','generateFilters','validateAuthorizeRequest')"  # kind 4 functions only
```

Counted by reading, without a command: the per-form splits, middleware and options counts,
the action-chain and client-import counts, the `export { ... }` and `<form action={...}>` rows,
and the Fastify route file list.

The `fastify.register` grep found 7 calls: 3 `@fastify/autoload` calls in `src/app.ts` (line 27 is the route
tree with dir `routes`) and 4 external plugin registrations in `src/plugins/external/` (cookie/session and
swagger/swagger-ui). Counted by reading the route files, the 14 `fastify.<method>` calls are all on a plugin
`fastify` parameter typed `FastifyInstance`/`FastifyPluginAsyncTypebox`, 13 have an options object
(`schema`/`config`) as argument 1 and the handler as argument 2, and 1 (`src/routes/api/index.ts:4`) has only
path and arrow handler. All 14 handlers are anonymous inline `async function` or arrow functions; none is a named
project function reference. Route files are `src/routes/api/{auth,tasks,users}/index.ts` (3 files),
`src/routes/api/index.ts` and `src/routes/home.ts` (5 route files); the address prefix is implied by the
`@fastify/autoload` directory layout (`/api/auth`, `/api/tasks`, `/api/users`, `/api`, `/`).

The Express 19 router calls live in 4 controller files (`article`, `auth`, `profile`, `tag`); 17 route calls
carry an `auth.required`/`auth.optional` middleware argument before the inline handler. The one app route is
`src/main.ts:21` `app.get('/', ...)`. Mounts are `Router().use(a).use(b).use(c).use(d)` chained in
`src/app/routes/routes.ts:7-11`, `export default Router().use('/api', api)` at `:13`, and `app.use(routes)` at
`src/main.ts:16` (plus 5 non-router `app.use` calls: cors, bodyParser x2, static, error handler).

## Counts

### Express (`node-express-realworld-example-app`)

| Form | Frequency | True endpoints | Found | Missing | Wrong | Current support folder |
|---|---:|---:|---:|---:|---:|---|
| `router.<method>(path, [middleware], inline handler)` | 19 | 19 | 19 | 0 | 0 | none; `rules/needs/offers.json` Express entry (`modules/apps/routers/methods/route/mount`) read by `src/systems/values/needs/` |
| `app.<method>(path, inline handler)` | 1 | 1 | 1 | 0 | 0 | same |
| `Router().use(...)` chain + `Router().use('/api', api)` mount + `app.use(routes)` | 6 router `use` calls / 11 `.use` calls | 20 full addresses | 20 | 0 | 0 | same (mount prefix `/api` followed) |
| **Total endpoints with `IMPLEMENTS`** | **20** | **20** | **20** | **0** | **0** | |
| Middleware arguments (`auth.required` / `auth.optional`) before handler | 17 | part of the 20 | 17 | 0 | 0 | same (handler is last argument) |

No measured Express gap: every endpoint, address prefix and handler link matches source. There is no
`support/typescript/web/express/` folder; Express knowledge is hand-written in `rules/needs/offers.json`.

### Fastify (`demo`, official Fastify demo)

| Form | Frequency | True endpoints | Found | Missing | Wrong | Current support folder |
|---|---:|---:|---:|---:|---:|---|
| `fastify.<method>(path, options, inline function/arrow handler)` | 13 | 13 | 0 | 13 | 0 | none |
| `fastify.<method>(path, inline arrow handler)` (no options) | 1 | 1 | 0 | 1 | 0 | none |
| `@fastify/autoload` route directory prefixes (5 route files) | 1 registration, 5 files | folders `/api/auth`, `/api/tasks`, `/api/users`, `/api`, `/` | 0 | all prefixes | 0 | none |
| **Total endpoints with `IMPLEMENTS`** | **14** | **14** | **0** | **14** | **0** | |
| Handler references to named project functions | 0 | 0 | 0 | 0 | 0 | |
| `fastify.register` plugin calls (3 autoload + 4 external) | 7 | 0 endpoints | 0 | 0 | 0 | none |

All 14 routes are direct `fastify.get/post/put/patch/delete` calls; methods: GET 6, POST 4, DELETE 2,
PATCH 1, PUT 1. Missing addresses by file: `src/routes/home.ts:7` GET `/`; `src/routes/api/index.ts:4` GET `/api`;
`src/routes/api/auth/index.ts:9` POST `/api/auth/login`; `src/routes/api/users/index.ts:9` PUT
`/api/users/update-password`; `src/routes/api/tasks/index.ts:19,35,241,307` GET `/api/tasks`,
`/api/tasks/{id}`, `/api/tasks/{filename}/image`, `/api/tasks/download/csv`; `:61,141,176` POST `/api/tasks`,
`/api/tasks/{id}/assign`, `/api/tasks/{id}/upload`; `:89` PATCH `/api/tasks/{id}`; `:116,273` DELETE
`/api/tasks/{id}`, `/api/tasks/{filename}/image`. Fastify support is absent from `support/`, `rules/needs/offers.json`
and `rules/needs/http.json`, and the current graph has 0 endpoints (3 datastore nodes only).

### Koa

Not known. No Koa project is present in the local corpora (the only `fastify`/`koa` package hit is `demo`,
which is Fastify). No forms, frequency or true endpoint count were measured, and no Koa support folder or rule
exists in `support/` or `rules/`. Current coverage is therefore not measured (not zero by measurement).

### Next.js route handlers (`dub`)

| Form | Frequency | True endpoints | Found | Missing | Wrong | Current support folder |
|---|---:|---:|---:|---:|---:|---|
| Direct `export (async) function/const GET/POST/PUT/PATCH/DELETE/HEAD/OPTIONS` | 256 direct exports in 210 route files | main form (304 total incl. below) | covered | 0 | 0 | `support/typescript/web/nextjs/routes.yaml` (`next-app-route`) → `rules/typescript/next.routes` |
| `export * from "../target"` star re-export in `route.ts` | 18 files, 35 endpoints | 35 | 35 | 0 | 0 | same (star chain now expanded; local export wins) |
| `export { handler as GET/POST }` where handler is a call/member with no project function (e.g. `NextAuth(...)`) | 2 endpoints (`[...nextauth]` GET/POST) | 2 | 2 endpoints, 0 links | 0 endpoints; link absent as expected | 0 | same (endpoint made without `IMPLEMENTS`) |
| `export const { POST } = serve(...)` destructured call export | 1 endpoint (`renew-domains` POST) | 1 | 1 endpoint, 0 links | 0 endpoints; link absent as expected | 0 | same |
| Named re-export `export { POST } from ...` with a project function | 2 endpoints (`stripe/integration/webhook/{sandbox,test}`) | 2 | 2 | 0 | 0 | same |
| **Total route endpoints (`kind=7`, `extra=next-app-route`)** | **210 files** | **304** | **304** | **0** | **0** | |
| `IMPLEMENTS` links from handler functions | | 301 (3 call/value exports have no function) | 301 | 0 | 0 | same |

The listed route-handler forms sum to 296 endpoints and 293 links; 8 endpoints and 8 links have no form row
yet. Count their form before using this table as a target.

No measured Next.js route-handler gap. Out of scope of this check but seen in the same graph: 77 app
`page.tsx` files are now route nodes of kind 6 (`support/typescript/web/nextjs/routes.yaml`, `next-app-page`).

### Next.js server actions (`dub`)

| Form | Frequency | True actions | Found as actions | Missing | Wrong | Current support folder |
|---|---:|---:|---:|---:|---:|---|
| Top-level `"use server"` file (all 33 at line 1; no inline function-body directive found) | 33 files | 33 | 0 | 33 | 0 | none (no server-action rule in `support/typescript/web/nextjs/`) |
| `export const x = authActionClient/actionClient/authUserActionClient ... .action(async ...)` (next-safe-action chain) | 28 exports (20 `authActionClient`, 5 `actionClient`, 3 `authUserActionClient`) | 28 | 0 | 28 | 0 | none |
| `export async function ...` in a `"use server"` file | 4 exports (`verifyPassword` x2, `generateCsvMapping`, `generateFilters`) | 4 | 0 | 4 | 0 | none (ordinary kind 4 functions exist, no action mark) |
| `export const ... = async (...) => ...` in a `"use server"` file | 1 export (`validateAuthorizeRequest`) | 1 | 0 | 1 | 0 | none (ordinary kind 4 function exists) |
| Client/consumer imports from action modules | 29 files, 31 imports from `@/lib/actions/` | — | 0 dedicated action links | — | — | none |
| `useActionState(action, ...)` calls | 2 (`share/[dashboardId]/form.tsx:16`, `password/[linkId]/form.tsx:18`) | 2 action call sites | 0 | 2 | 0 | none |
| `<form action={...}>` bindings to an action result | 2 forms | 2 | 0 | 2 | 0 | none |
| **Total server actions** | **33 files** | **33** | **0 identified as actions** | **33** | **0** | |

Current graph has ordinary function nodes (kind 4) for the named exports (`verifyPassword`,
`setDefaultFolderAction`, `updateStripeSettingsAction`, `generateFilters`, `validateAuthorizeRequest`) but no
server-action node/fact and no dedicated client-to-action link; the `"use server"` directive is not read, and
calls through `useActionState` / `<form action={...}>` are not modelled. There is no HTTP address for a server
action, so an implementation must not invent a `kind=7` endpoint.

## Ranked gaps

1. **Next.js server actions — 33 actions in 33 files, 0 covered (largest measured gap).**
   Bounded task candidate: add server-action recognition for top-level `"use server"` files in
   `support/typescript/web/nextjs/` (new rule/file or `rules.yaml` + `rules/typescript/next.*`) so each
   exported action is marked and client imports/`useActionState`/`<form action>` reach it.
   Proof sketch: example with `"use server"; export async function verifyPassword(_prev:any, data:FormData){...}`
   and a client `useActionState(verifyPassword, initial)` → function `verifyPassword` exists with a server-action
   fact/mark and a link from the form component; second file `"use server"; export const save = authActionClient
   .inputSchema(s).action(async ({ctx, parsedInput}) => {...})` → `save` marked, wrapper chain resolved to its
   callback; direct `export const x = async () => {}` marked. Edge cases: non-exported helper in a `"use server"`
   file gives nothing; `"use server"` in a comment/plain string is ignored; a file with no top-level `"use server"` directive prologue
   (comments or another directive first) gives nothing; no HTTP endpoint node is created; a function-body `"use server"` directive is not
   counted by this first task (count it separately later). Bounded fold: Next.js rules + tests; no engine change
   needed if the action mark uses existing function facts/links.

2. **Fastify route registrations — 14 endpoints in 5 route files, 0 covered.**
   Bounded task candidate: new `support/typescript/web/fastify/` (about/rules + example) and, if call routing
   still lives only in hand-written offers, a Fastify entry in `rules/needs/offers.json` with parameter type
   `fastify.FastifyInstance`/`FastifyPluginAsyncTypebox`; make `fastify.<method>(path, [options], handler)`
   produce `http:<VERB>:<full path>` and `IMPLEMENTS` from the inline handler, with `@fastify/autoload` folder
   prefixes. Proof sketch: project with `src/app.ts` registering `fastifyAutoload` with `dir` ending in `routes`,
   `src/routes/api/tasks/index.ts` `fastify.get('/:id', { schema: ... }, async function (request, reply) {...})`
   → endpoint `http:GET:/api/tasks/{id}` and `handler of GET /api/tasks/{id} -IMPLEMENTS->` it; `home.ts`
   `fastify.get('/', async function(){...})` → `http:GET:/`; `api/index.ts` `fastify.get('/', arrow)` →
   `http:GET:/api`. Edge cases: 2-argument form without options object (13 optional-arg cases vs 1 plain case);
   inline arrow and async function handlers; options object with `schema`/`config` still handler is last arg;
   `fastify.delete` on a non-Fastify receiver (e.g. `knex<T>('tasks').where(...).delete()`,
   `tasksRepository.delete(...)`) gives no endpoint; plugin `fastify.register` without autoload/prefix gives no
   route by itself; unknown autoload directory gives no guessed prefix (route stays unresolved, not wrong);
   `fastify` dependency absent gives nothing.

3. **Koa — forms and frequency not known; no ranked implementation task yet.**
   No Koa project is present locally, so no count or bounded rule can be grounded in a real form without
   guessing. Next bounded step is a source check on one public Koa project (router `router.get/post/...`,
   `app.use(router.routes())`, middleware chains, `ctx.params`), then add `support/typescript/web/koa/` and
   rank with the same proof format. Until then it stays unranked/not known.

No measured gap: Express (20/20 endpoints, 20/20 links) and Next.js route handlers (304/304 endpoints,
301/301 expected links). Their covered forms are listed under Counts with the supporting folders/entries.

## Open

- Koa was not measured because no Koa repository is present in the local corpora and no network access is
  allowed. Do not treat its coverage as zero by measurement; it is not known.
- Counts come from one project per framework (one Express project, one Fastify demo, one Next.js monorepo).
  Other real forms (Express `router.route()` chaining, Koa middleware/routers, Fastify `fastify.route()` object
  form, prefix options, server actions in client components) are not represented in these three projects and
  are not counted here; they need their own public project check before ranking.
- The 33 server-action files include `apps/web/app/**/action.ts` and `apps/web/lib/actions/**` plus a few
  action-like library files; they are all counted because each has a top-level `"use server"` and exported
  symbols. No private repository names or paths are used in this document.
