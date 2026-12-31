# Depth check: tRPC, Remix, Astro and SvelteKit route, data and action forms

Checked 2026-12-31. This is a bounded inventory of four JavaScript meta-frameworks beyond
Next.js: tRPC, Remix, Astro and SvelteKit. No private repositories or paths are used.

Counts are form-presence counts from tracked public checkouts in the local corpus and from
this repository's first-party fixtures. A prior local-corpus scan (not re-run in this review;
the corpus is outside the workspace) reported 15 checkouts with no manifest dependency,
source import, route file or configuration file for any of the four frameworks; the local
corpus counts are **unmeasured** here. This repository has 3,143 tracked files (504 `.ts`,
`.tsx`, `.js`, `.jsx`, `.mjs` or `.cjs` files) and zero occurrences. Real-repository
frequency for every form is therefore **not known**; zero below means "not present in the
available corpus", not "absent from real projects". No implementation task should treat
these zeros as real-use counts.

## Counts

### Current coverage and related support folders

No folder exists under `support/typescript/` for tRPC, Remix, Astro or SvelteKit. Existing
folders that cover similar forms for other frameworks:

| Existing support folder | What it covers | Applies to these four? |
|---|---|---|
| `support/typescript/web/nextjs/` | `app/**/page` and `app/**/route` file routes, route handlers | No; Next.js only |
| `support/typescript/web/nuxt/` | `app/pages/**/*.vue` file pages, `definePageMeta`, `$fetch`/`useFetch` HTTP facts | No; Nuxt only |
| `support/typescript/web/react-router/` | Object and JSX route tables, `Link`/`useNavigate` navigation | No; React Router only |
| `support/typescript/web/expo-router/` | `app/**` file routes and `useRouter` navigation | No; Expo Router only |
| `support/typescript/web/vue-router/` | Route objects, nested routes, Vue template navigation | No; Vue Router only |
| `support/typescript/language/` | Generic `.ts`/`.tsx`/`.js`/`.jsx` parse of functions, imports and calls | Partial only: Remix/tRPC/SvelteKit `.ts`/`.tsx` files and Astro endpoint `.ts` files are parsed as ordinary TypeScript; no framework facts or route links |

`.vue` is the only extra component ending read by the TypeScript language. `.svelte` is listed
in `rules/endings.json` as unread code and has no entry in `grafel.syntax.endings`; `.astro`
has neither a language entry nor a reader. Thus `.svelte` and `.astro` files produce no
functions, calls or routes at all.

### tRPC

Current support folder: **none** (no `support/typescript/.../trpc/`). Generic TypeScript reads
the server and client `.ts`/`.tsx` files as ordinary modules.

| Form | Public corpus | First-party fixtures | Frequency | Ranked gap |
|---|---:|---:|---:|---|
| `@trpc/server`, `@trpc/client` or `@trpc/react-query` in `package.json` | 0 | 0 | 0 | #2 |
| `initTRPC.create()`, `router({...})`, nested router composition | 0 | 0 | 0 | #2 |
| Procedure definitions `.query(...)`, `.mutation(...)`, `.subscription(...)`, `.input(...)` | 0 | 0 | 0 | #2 |
| Client creation `createTRPCClient`, `httpBatchLink`, `createTRPCReact` | 0 | 0 | 0 | #2 |
| Client calls `trpc.<router>.<procedure>.useQuery/useMutation/query/mutate` | 0 | 0 | 0 | #2 |

### Remix

Current support folder: **none** (no `support/typescript/web/remix/`). Route modules are
`.ts`/`.tsx` files already parsed by generic TypeScript, but they make no route or data links.

| Form | Public corpus | First-party fixtures | Frequency | Ranked gap |
|---|---:|---:|---:|---|
| `@remix-run/react`, `@remix-run/node`, `@remix-run/dev` in `package.json` | 0 | 0 | 0 | #1 |
| Route modules under `app/routes/**` (`_index`, `parent.child`, `$id`, `($id).tsx`) | 0 | 0 | 0 | #1 |
| Exported `loader`, `action`, `clientLoader`, `clientAction` | 0 | 0 | 0 | #1 |
| Data readers `useLoaderData`, `useActionData`, `useFetcher`, `useRouteLoaderData` | 0 | 0 | 0 | #1 |
| Route forms `Form`, `Link`, `NavLink` (context only) | 0 | 0 | 0 | not modeled here |

### Astro

Current support folder: **none** (no `support/typescript/web/astro/`). Endpoint `.ts` files are
parsed as generic TypeScript; `.astro` pages, layouts and frontmatter are not read.

| Form | Public corpus | First-party fixtures | Frequency | Ranked gap |
|---|---:|---:|---:|---|
| `astro`, `@astrojs/*` in `package.json` | 0 | 0 | 0 | #5, #6 |
| `src/pages/**/*.astro` page files and `src/layouts/**/*.astro` layouts | 0 | 0 | 0 | #5 |
| Frontmatter `getStaticPaths`, `prerender`, `Astro.params`/`Astro.request`/`Astro.glob` | 0 | 0 | 0 | #5 |
| Endpoint files `src/pages/**/*.{ts,js}` exporting `GET`, `POST`, ... | 0 | 0 | 0 | #6 |
| Astro actions `defineAction`, `astro:actions`, `src/actions/**` | 0 | 0 | 0 | #6 |

### SvelteKit

Current support folder: **none** (no `support/typescript/web/sveltekit/`). Data modules
(`+page.ts`, `+page.server.ts`, `+layout.ts`, `+layout.server.ts`, `+server.ts`) are parsed as
generic TypeScript; `.svelte` component files are not read.

| Form | Public corpus | First-party fixtures | Frequency | Ranked gap |
|---|---:|---:|---:|---|
| `@sveltejs/kit` in `package.json` | 0 | 0 | 0 | #3, #4 |
| `src/routes/**/+page.svelte`, `+layout.svelte`, `+error.svelte` | 0 | 0 | 0 | #4 |
| `+page.ts` / `+layout.ts` universal `export load` | 0 | 0 | 0 | #3 |
| `+page.server.ts` / `+layout.server.ts` server `load` and `actions` export | 0 | 0 | 0 | #3 |
| `+server.ts` exported HTTP methods `GET`, `POST`, `PUT`, `PATCH`, `DELETE`, ... | 0 | 0 | 0 | #3 |
| Route segments `[id]`, `[[id]]`, `[...rest]`, `(group)`, `[id=matcher]` | 0 | 0 | 0 | #3, #4 |
| Navigation/forms `goto`, `invalidate`, `$app/forms`, `data-sveltekit-*` (context only) | 0 | 0 | 0 | not modeled here |

## Ranked gaps

Every observed frequency is zero in the available corpus, so this order is **not** a
frequency ranking. It ranks bounded candidates by readiness and graph blast radius: forms on
already-parsed TypeScript files first, then the new single-file component readers. Each item
is a bounded task candidate with a proof sketch; a real public repository using the framework
is required before opening the final implementation task.

### 1. Remix route modules and loader/action exports

Missing: `app/routes/**` files become ordinary module/function nodes; no route address is
made and exported `loader`, `action`, `clientLoader`, `clientAction` are not connected to a
route. This is first because the files are already `.ts`/`.tsx` and the file-route engine
already handles root/under/segment/default-export tables.

- **First bounded slice:** Remix flat and folder route files under `app/routes/`, with default
  component `ROUTES_TO` links and route facts naming exported `loader`/`action` functions.
  Client loaders and data hooks can follow once route identity exists.
- **Folders:** `support/typescript/web/remix/` (`about.yaml` with package `@remix-run/react`,
  `routes.yaml`, `example/` with `expected/`), generated `rules/typescript/remix.routes`.
  Extend `src/languages/typescript/routes/routes.blood` only if the existing file-route table
  cannot express flat route names or data-export facts; no framework name in shared code.
- **Input:** `app/routes/_index.tsx`, `app/routes/orders.$id.tsx` exporting
  `export async function loader() {}`, `export async function action() {}` and a default
  component, plus a lookalike `src/helper.ts` exporting `loader`.
- **Output:** route `/` and `/orders/{id}` with `ROUTES_TO` links to the default components;
  route facts for `loader` and `action` at the route that owns them; the lookalike outside
  `app/routes` has only its generic function node and no route fact.
- **Edge cases:** only files under `app/routes` in a project depending on `@remix-run/react` or
  `@remix-run/node`; `_index` is the parent address, `$id` is `{id}`, dot nesting joins path
  parts, leading `_` pathless segments drop from the address; `clientLoader`/`clientAction`
  stay out of the first slice; a non-exported `loader`, a route file with no default export
  (resource route), dynamic addresses and a project without a Remix dependency give no guessed
  route link.
- **Proof sketch:** add the two route files, the exported data functions and the lookalike to
  the Remix support example; fresh index has exactly `/` and `/orders/{id}`, their component
  links and data facts; edit `$id` to `$orderId` and edit-index matches fresh; a plain TS file
  named `loader` and a no-Remix example gain nothing; `python3 tools/examples.py` and
  `$BLOOD check` stay clean.

### 2. tRPC routers, procedures and client links

Missing: `initTRPC.create()`, `router({...})`, procedure chains and client hooks are generic
calls. No procedure is named as a callable target, so client calls cannot link to the
procedure handler. This is second because it needs no new file syntax, only TypeScript facts
and linking on existing `.ts`/`.tsx` files.

- **First bounded slice:** literal router object keys with `.query`/`.mutation` procedure
  handlers and literal client `trpc.<router>.<procedure>.<method>` calls, including one nested
  router. Subscriptions, middleware and dynamic caller names stay out.
- **Folders:** `support/typescript/web/trpc/` (`about.yaml` with packages
  `@trpc/server`, `@trpc/client`, `@trpc/react-query`; `rules.yaml` or `library.yaml`;
  `example/` with `expected/`), generated rules under `rules/typescript/`. Framework names
  stay in `support/`; generic TypeScript value/call resolution in
  `src/languages/typescript/link/` or `values/value_of.blood` only if an existing helper
  cannot follow the literal router key.
- **Input:** `server/trpc.ts` with `const t = initTRPC.create(); const appRouter =
  t.router({ orders: t.router({ list: t.procedure.query(() => []), create:
  t.procedure.input(schema).mutation(() => 1) }) })`; client file with
  `trpc.orders.list.useQuery()` and `trpc.orders.create.useMutation()`; lookalike local
  object with `orders.list.query()` from a non-tRPC import.
- **Output:** procedure function/name facts for `orders.list` (`query`) and `orders.create`
  (`mutation`) with rule `trpc-procedure`; each client call gets a `CALLS` link to the matching
  procedure handler; the lookalike and a dynamic `trpc[route][name].query()` stay unresolved.
- **Edge cases:** project must import a tRPC package; `.subscription` not in the first slice;
  duplicate procedure path in two routers stays unresolved when no receiver type selects one;
  non-literal router keys or procedure names leave no guessed procedure; local `query`/`mutation`
  methods on other library types make nothing; existing generic calls and imports remain.
- **Proof sketch:** add the server/client example and the local-object lookalike; fresh index
  shows two procedure facts and two `CALLS` links; rename `list` to `findAll` and edit-index
  matches fresh (old link gone, new link present); a no-tRPC example gains no procedure or
  link; `python3 tools/examples.py` and `$BLOOD check` stay clean.

### 3. SvelteKit server and universal route data, actions and endpoints

Missing: `+page.ts`, `+layout.ts`, `+page.server.ts`, `+layout.server.ts` and `+server.ts`
are ordinary TypeScript modules. Their exported `load`, `actions` and HTTP methods make no
route identity, data facts or endpoint nodes. This slice excludes `.svelte` files so it needs
no new language reader and can establish the SvelteKit route address model first.

- **First bounded slice:** `src/routes/**` data/endpoint modules under a project depending on
  `@sveltejs/kit`: route addresses, `load` facts for universal and server modules, named and
  default `actions` facts, and `+server.ts` HTTP-method endpoints with `IMPLEMENTS` links.
- **Folders:** `support/typescript/web/sveltekit/` (`about.yaml` with package
  `@sveltejs/kit`, `routes.yaml`, `example/` with `expected/`), generated
  `rules/typescript/sveltekit.routes`. Extend the file-route engine to recognise sibling
  data files of one route if the current table cannot merge them; no SvelteKit name in shared
  code.
- **Input:** `src/routes/orders/[id]/+page.server.ts` exporting `load` and
  `export const actions = { create: async () => ({}) }`; sibling `+page.ts` exporting universal
  `load`; `src/routes/api/health/+server.ts` exporting `GET` and `POST`; lookalike
  `src/lib/orders.ts` exporting `load`, and `+page.ts` outside `src/routes`.
- **Output:** route `/orders/{id}` with facts for server/universal `load` and action `create`;
  endpoint nodes `http:GET:/api/health` and `http:POST:/api/health` with `IMPLEMENTS` links to
  the exported handlers; lookalikes have only generic function nodes.
- **Edge cases:** route groups `(group)` drop from the address, `[id]` and `[id=matcher]` are
  `{id}`, `[[id]]` is `{id}`, `[...rest]` is `*`; only literal exported action keys count;
  non-exported or dynamic actions give no fact; a lower-case `get` gives no endpoint; a project
  without `@sveltejs/kit`, a module outside `src/routes`, or a `+page.ts` without a matching
  route folder gives nothing; no `.svelte` page is required for this slice.
- **Proof sketch:** add the two route folders and lookalikes to the SvelteKit support example;
  fresh graph has `/orders/{id}` with load/action facts and two `/api/health` endpoints with
  their handler links; remove `POST` and edit-index equals fresh; a no-SvelteKit example and a
  plain `load` file gain no route or endpoint; `python3 tools/examples.py` and `$BLOOD check`
  stay clean.

### 4. SvelteKit `.svelte` page, layout and error route components

Missing: `.svelte` is unread, so `+page.svelte`, `+layout.svelte` and `+error.svelte` produce no
component function, no route node and no script calls. This depends on the route address model
from gap #3 and is the first task that needs a Svelte single-file reader.

- **First bounded slice:** script blocks in `.svelte` files under `src/routes/**` in a
  SvelteKit project, route nodes for `+page.svelte` and `+layout.svelte`, `ROUTES_TO` links to
  the page component and script functions/calls extracted as for Vue scripts. Template markup
  and Svelte runes are out of scope unless a script call needs them.
- **Folders:** `support/typescript/web/sveltekit/` (page/layout route forms and example),
  `src/core/languages.blood` (add `.svelte` to the TypeScript endings if this is the chosen
  reader; `rules/endings.json` already names the ending), a generic single-file component
  mask in `src/languages/typescript/extract/` (not named after the framework), and
  `src/languages/typescript/routes/` for the page/layout forms.
- **Input:** `src/routes/+layout.svelte` and `src/routes/orders/[id]/+page.svelte` with
  `<script lang="ts">import { format } from '../../lib/format'; function total() { return
  format(1) }</script>`; lookalike `src/lib/Card.svelte` outside routes and
  `src/routes/plain/+page.svelte` in a no-SvelteKit example.
- **Output:** route `/orders/{id}` with `ROUTES_TO` from `<layout>`/page components as the
  route model chooses (one route node per address, not a duplicate beside gap #3), function
  `total` and its `CALLS` link to `format`; `src/lib/Card.svelte` has script functions but no
  route; no-SvelteKit file has no route.
- **Edge cases:** script content only, not `<script>` shown inside comments/template strings;
  quoted `</script>` in a script string must not end the mask early; files outside
  `src/routes` make no route; `+error.svelte` is counted as an error component but not a
  page route address; dynamic segments follow gap #3; a `.svelte` file in a plain Vite project
  without `@sveltejs/kit` gains functions but no SvelteKit route; existing Vue `.vue` output
  is unchanged.
- **Proof sketch:** add the layout/page and lookalike files to the SvelteKit example; fresh
  graph has the route, component link, `total` function and `format` call, and the lookalike
  has functions only; edit the script function and edit-index matches fresh; no-SvelteKit
  example gains no route; `python3 tools/examples.py` and `$BLOOD check` stay clean.

### 5. Astro `.astro` pages, layouts and frontmatter

Missing: `.astro` has no reader, so `src/pages/**/*.astro` pages, `src/layouts/**/*.astro`
layouts, frontmatter exports (`getStaticPaths`, `prerender`) and `Astro.*` expressions are
entirely absent. This is after the Svelte reader because it needs the same indirection through
a single-file frontmatter mask, and Astro page routes add no endpoint or server-method table.

- **First bounded slice:** frontmatter `--- ... ---` TypeScript extraction for `.astro` files
  under `src/pages` in a project depending on `astro` or `@astrojs/*`, page route nodes with
  dynamic segment normalization, and facts for `getStaticPaths`/`prerender`. Layout import
  links and `Astro.*` member facts can follow once the route exists.
- **Folders:** `support/typescript/web/astro/` (`about.yaml` with packages `astro`,
  `@astrojs/*`; `routes.yaml`; `example/` with `expected/`), generated
  `rules/typescript/astro.routes`, `src/core/languages.blood` (`.astro` ending), and a generic
  frontmatter mask in `src/languages/typescript/extract/` (no framework name in shared code).
- **Input:** `src/pages/index.astro`, `src/pages/blog/[slug].astro` with frontmatter
  `export async function getStaticPaths() { return [] }` and `export const prerender = true`;
  lookalike `src/components/Card.astro` outside `src/pages` and a `src/pages/index.astro` in a
  project without an Astro dependency.
- **Output:** routes `/` and `/blog/{slug}` with `ROUTES_TO` to the extracted page component
  when one is present; route facts `getStaticPaths` and `prerender`; script function/calls from
  frontmatter are ordinary function nodes; the component lookalike has no route and the
  no-Astro project has no route.
- **Edge cases:** frontmatter is only the leading `---` block; `---` inside a frontmatter
  string or template expression must not end it early; `.astro` outside `src/pages` makes no
  page route; `[...rest]` is `*`, `[id]` is `{id}`; `getStaticPaths` and `prerender` must be
  exported, not local; `.md`/`.mdx` pages are out of this slice; existing `.vue` and
  TypeScript output is unchanged.
- **Proof sketch:** add the two pages, the component lookalike and the no-Astro project to the
  Astro example; fresh graph has two routes, their facts and frontmatter function/calls; edit
  `prerender` to false/removed and edit-index matches fresh; the no-Astro project and
  `src/components/Card.astro` gain no route; `python3 tools/examples.py` and `$BLOOD check`
  stay clean.

### 6. Astro endpoint files and actions

Missing: endpoint `.ts`/`.js` files under `src/pages` are parsed as generic TypeScript, but
exported HTTP handlers make no endpoint node or `IMPLEMENTS` link. `defineAction` and
`astro:actions` make only generic calls. This is last because it is a small extension of
existing TypeScript endpoint extraction and can be done after the Astro route root exists.

- **First bounded slice:** `src/pages/**/*.{ts,js}` files in an Astro project exporting
  `GET`/`POST`/`PUT`/`PATCH`/`DELETE`/`HEAD`/`OPTIONS` become endpoints under the same route
  address model; `defineAction({ handler })` in `src/actions/**` records a named action fact
  and links its handler. Dynamic and computed handler values stay unresolved.
- **Folders:** `support/typescript/web/astro/` (`routes.yaml` endpoint entry, example),
  generated `rules/typescript/astro.routes`; use the existing TypeScript endpoint/route table
  code in `src/languages/typescript/routes/` if it can express fixed file exports, otherwise
  one bounded table word shared by all languages.
- **Input:** `src/pages/api/orders/[id].ts` exporting `GET(request)` and `POST(request)` and
  `src/actions/index.ts` with `export const refund = defineAction({ handler: async () => ({}) })`;
  lookalikes `src/lib/api.ts` exporting `GET` and a plain object method `defineAction`.
- **Output:** endpoint nodes `http:GET:/api/orders/{id}` and `http:POST:/api/orders/{id}` with
  `IMPLEMENTS` links to the exported handlers; action `refund` with its handler function or
  fact; lookalikes get no endpoint and no action.
- **Edge cases:** only `src/pages` endpoint files in an Astro project; lowercase `get` is not an
  endpoint; `export const GET = makeHandler()` has an endpoint but no project handler link;
  non-`src/pages` files make no endpoint; `defineAction` must come from `astro:actions`;
  dynamic route parameters follow the Astro route normalizer; no Astro dependency gives
  nothing; existing Next.js/Expo route tables are unchanged.
- **Proof sketch:** add the endpoint and action files plus both lookalikes to the Astro
  example; fresh graph has two endpoints with handler links and one named action; remove `POST`
  and edit-index equals fresh; a no-Astro example gains no endpoint/action; `python3
  tools/examples.py` and `$BLOOD check` stay clean.

## Commands

First-party repository counts (run from the repository root):

```sh
. tools/env.sh
git ls-files | wc -l                                                   # 3143
git ls-files '*.ts' '*.tsx' '*.js' '*.jsx' '*.mjs' '*.cjs' | wc -l     # 504
git grep -n -E '(@trpc/|from ["'"']trpc|initTRPC|createTRPC)' -- ':!docs' ':!package.lock' | wc -l
git grep -n -E '(@remix-run/|remix)' -- ':!docs' ':!package.lock' | wc -l
git grep -n -E '(from ["'"']astro|@astrojs/|defineAction)' -- ':!docs' ':!package.lock' | wc -l
git grep -n -E '(@sveltejs/kit|sveltekit)' -- ':!docs' ':!package.lock' | wc -l
git ls-files | grep -E '(\+page\.|\+layout\.|\+server\.|\+error\.|\.svelte$|\.astro$|/app/routes/)' | wc -l  # 0
test ! -d support/typescript/web/trpc && test ! -d support/typescript/web/remix \
  && test ! -d support/typescript/web/astro && test ! -d support/typescript/web/sveltekit
```

Local public corpus counts (set `C` to the local corpus directory; no repository names or
paths are recorded here):

```sh
C=...
for d in "$C"/*; do
  git -C "$d" grep -n -E '"(trpc|@trpc/[^"]*|@remix-run/[^"]*|remix|astro|@astrojs/[^"]*|@sveltejs/kit)"' \
    -- '*package.json' || true
done                                                                   # 0 manifests
for d in "$C"/*; do
  git -C "$d" ls-files | grep -E '(\+page\.|\+layout\.|\+server\.|\.svelte$|\.astro$|/app/routes/)' || true
done                                                                   # 0 files
```

A proof for any candidate uses its support `example/` with `tools/examples.py` plus a fresh
public repository using that framework: the example graph must fail before the change and
pass after, and the real-project index must supply the actual form frequencies before the
candidate is opened as an implementation task.

## Limits

- The local public corpus counts are **unmeasured** in this review (the corpus is outside
  the workspace); the reported scan and the first-party fixtures found zero occurrences of
  all four frameworks. The ranked order is therefore by readiness and bounded scope, not
  measured frequency.
- No graph index was needed to establish these zero counts; the counts come from tracked
  manifests, file names and source greps.
- `.svelte` is present in `rules/endings.json` but not read by the TypeScript language, and
  `.astro` is not listed at all; both need a reader before their component forms can be
  covered.
