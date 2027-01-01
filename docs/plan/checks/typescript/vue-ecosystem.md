# Depth check: Vue Router, Pinia/Vuex and Nuxt file routes and pages

Checked 2026-12-31 against three public projects (read only): `vue3-realworld-example-app`
(**R**, `741c215`), `elk` (Nuxt; **E**, `8b6ffc7`) and `vue-vben-admin` (**V**, `eb059db`).
Counts are occurrences in tracked `.vue`, `.ts`, `.tsx`, `.js`, `.jsx`, `.mjs` and `.cjs`
files unless a row says otherwise; tests, docs, demos and playground are included, as in
`docs/plan/vue.md`. Set `R`, `E`, `V` to local checkouts of those public repositories; the
paths are not written here. Commands are in the last section.

This check covers forms that make or consume graph rows: Vue Router addresses, route
components, route names and navigation; Nuxt page files, page metadata and navigation;
Pinia stores and `storeToRefs`. Guards, `meta`, `redirect`, `alias`, `scrollBehavior`,
`addRoute` and `removeRoute` are counted for context but have no graph form today and are
not ranked.

## Counts

### Current index coverage

Indexed with `./grafel index <repo> "$OUT/<p>" --yes --one-process`; all `.vue` files are
read now (R/E/V: 22/264/701 `.vue` files).

| Project | files | `.vue` | functions (kind 4) | calls (kind 1) | route nodes (kind 6) | route→component links (kind 6) | route nav links (kind 1→kind 6) | rule hits in `index.log` |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| R | 90 | 22 | 138 | 447 | 12 | 12 | 1 | `vue-router 12`, `store-define 1`, `store-refs 6` |
| E | 391 | 264 | 1013 | 1681 | 59 | 59 | 0 | `nuxt-page 59`, `nuxt-page-meta 38`, `store-define 1` |
| V | 1544 | 701 | 3513 | 8468 | 208 | 208 | 4 | `vue-router 209` (208 nodes), `store-define 1` |

R has 19 OpenAPI endpoint nodes and 0 requests; E 2 endpoints/2 requests; V 2 endpoints/3
requests. Those come from existing document/HTTP steps and are unaffected by this check.

### Vue Router

Current support folder: `support/typescript/web/vue-router/` (`about.yaml`, `routes.yaml`,
`example/`). The reader is `src/languages/typescript/routes/` (`routes.blood`,
`route_objects.blood`, `route_nav.blood`, `route_templates.blood`). `.vue` SFC scripts and
templates are read through `support/typescript/web/vue/` and the TypeScript extractor.

| Form | R | E | V | Current coverage |
|---|---:|---:|---:|---|
| `createRouter(` | 2 (1 prod, 1 test) | 0 | 9 | Supported; route arrays read by `support/typescript/web/vue-router/routes.yaml` |
| Route objects with `path` + `component`/lazy import | 12 | 0 | 208 | Covered: R 12/12, V 208/208 route nodes and component links |
| Lazy `component: () => import(...)` | 12 | 0 | 155 | Covered with the same route rows (all 208 V component links emitted) |
| Route objects with `children` and no `component` | 0 | 0 | 36 | **Missing**: no route node emitted for these parent wrappers (e.g. `/dashboard`, `/demos`, `/vben-admin`, `/examples`, `/system`); child paths still emit |
| Nested `children:` arrays in route files | 0 | 0 | 50 | Covered for child routes; parent wrapper rows are the missing part above |
| `push`/`replace` calls with literal `{ name: ... }` | 1 | 0 | 10 | R 1/1 linked; V 3/10 linked, 7 unresolved because the name map is global per rule and `Profile` and `VbenAbout` each occur in 6 apps |
| `push`/`replace` calls with `{ path: ... }` or a literal string | 4 string + 1 dynamic (`R` tests/wrapper) | 3 string + 12 dynamic + 1 object | 13 path objects + 21 dynamic + 1 object | No wrong links; all V path targets are variables/imported constants; R production literal name is `onSubmit` (linked), R test calls use `createTestRouter()` and are not linked |
| `useRouter()` / `useRoute()` calls | 1 / 5 | 26 / 35 | 38 / 15 | `useRouter` hook is recognized only when imported from `vue-router`; E's 26 are Nuxt auto-imports (no import), so its 16 `push`/`replace` calls link 0 |
| `<RouterLink>` / `<router-link>` tags | 1 (bound `:to="props"`) | 0 | 1 (static `to`) | V static 1/1 linked; R bound variable stays unresolved |
| `router.resolve(...)` / `useRouter().resolve(...)` | 0 | 8 (all `{ name }`) | 9 (all dynamic path) | **Missing**: `resolve` is not in `navigation.methods`; E's 8 named calls also need Nuxt page names |
| Route guards/metadata (`beforeEach` / `afterEach` / `beforeEnter`) | 10 / 1 / 2 | 1 / 2 / 0 | 16 / 9 / 0 | Counted only; no gate node/link form |
| `redirect` / `alias` / `meta` fields | 1 / 1 / 0 | 2 / 4 / 8 | 39 / 9 / 426 | Counted only; no graph representation (V's `meta` is 426 key occurrences in route objects) |
| `scrollBehavior` / `addRoute` / `removeRoute` | 0 / 0 / 0 | 0 / 0 / 0 | 6 / 2 / 2 | Counted only; not modeled |

### Pinia / Vuex

Current support folder: `support/typescript/web/pinia/` (`about.yaml`, `rules.yaml`,
`example/`), with `src/languages/typescript/state/stores.blood`. There is no
`support/typescript/web/vuex/` folder.

| Form | R | E | V | Current coverage |
|---|---:|---:|---:|---|
| `defineStore(...)` calls (all) | 1 | 1 | 15 | Top-level stores found R 1/1, E 1/1, V 11/15; 4 V calls are inside `it(...)` callbacks in `packages/stores/src/setup.test.ts` and are not extracted as top-level store functions |
| `defineStore` options object | 0 | 0 | 4 | Covered for top-level options stores (`access`, `tabbar`, `user`; plus one test-local options store) |
| `defineStore` setup function | 1 | 1 | 11 | Covered for top-level setup stores (R `useUserStore`, E `useCommandRegistry`, V 8 production setup stores); 3 V test-local setup stores not extracted |
| Store members and action calls | 2 store functions (`useUserStore.updateUser` called 4×) | `useCommandRegistry` members called 4× | 11 store objects; 47 member links | Covered by `support/typescript/web/pinia/rules.yaml` + `stores.blood`; `useCart.add`-style calls link to `store.member` |
| `storeToRefs(...)` | 6 | 0 | 3 | R 6/6 READ links covered; V 0/3 because V imports it from the workspace barrel `@vben/stores` (`packages/stores/src/index.ts` re-exports from `pinia`), not directly from `pinia` |
| `createPinia` / `setActivePinia` / `acceptHMRUpdate` | 1 / 0 / 0 | 0 / 0 / 0 | 6 / 5 / 6 | Not modeled (setup/test/HMR only; no store/action link target) |
| Vuex `from 'vuex'`, `useStore`, `createStore` from vuex, `mapState`/`mapActions`/`mapGetters`/`mapMutations` | 0 | 0 | 0 | **Not used** in the three projects; E's two `createStore` symbols are local IndexedDB helpers in `app/utils/elk-idb.ts`, and V's `useStore` is from `@vben-core/shared/store`, not Vuex |

### Nuxt file routes and pages

Current support folder: `support/typescript/web/nuxt/` (`about.yaml`, `routes.yaml`,
`rules.yaml`, `example/`). `routes.yaml` reads `app/pages/**/*.vue` and emits `nuxt-page`
route nodes; `rules.yaml` reads `definePageMeta`, `$fetch` and `useFetch`.

| Form | R | E | V | Current coverage |
|---|---:|---:|---:|---|
| `app/pages/**/*.vue` page files | 0 | 59 | 0 | Covered E 59/59 route nodes and 59/59 route→default-export links; 16 top-level, 43 nested, 20 `index.vue` |
| Dynamic page segments `[x]` / optional `[[x]]` / catch-all `[...x]` / named `@[x]` | 0 | 29 dynamic files: 27 under `[[server]]`, 1 `[...permalink]`, 8 `@[account]` | 0 | Covered by `routes.yaml` segments (E route names include `/{server}/@{account}/{status}`, `/docs/*`, `/`, `/pages/{id}`) |
| `definePageMeta(...)` calls | 0 | 38 (in 38 page files) | 0 | Covered: 38 `nuxt-page-meta` hits; 42/42 keys emitted as fields (`middleware` 25, `name` 12, `key` 2, `alias` 2, `wideLayout` 1) |
| Nuxt `<NuxtLink>` opening tags | 0 | 99 total: 70 route-targeting (22 static `to`, 48 bound `:to`), 29 external `href` | 0 | **Missing**: `nuxt.routes` has no `navigation` block, so 0 route nav links; 29 `href` links are external lookalikes |
| Nuxt `navigateTo(...)` helper calls | 0 | 10 real helper calls (plus 13 calls to a local shadow in `app/plugins/magic-keys.client.ts`) | 0 | **Missing**: 0 route links; local shadow must stay unlinked |
| Nuxt auto-imported `useRouter()` `push`/`replace` calls | 0 | 16 (from 26 auto-imported `useRouter` calls; no value import from `vue-router`) | 0 | **Missing**: 0 route links; `useRouter` hook recognition requires an import binding |
| `useRouter().resolve({ name })` on Nuxt pages | 0 | 8 | 0 | **Missing**: 8 calls target page names from `definePageMeta({ name })`; `resolve` is not a navigation method and page names are not in the route name map |
| `definePageMeta({ name })` page names | 0 | 12 | 0 | Stored as fields, not as route names; needed for `resolve`/`push({ name })` linking |
| `$fetch` / `useFetch` | 0 / 0 | 4 / 0 | 0 | `$fetch`/`useFetch` rules exist in `support/typescript/web/nuxt/rules.yaml`; not the subject of this page-route check |
| `useRoute()` calls | 0 | 35 | 0 | Reads route state; no navigation link expected |

## Ranked gaps

Global order by frequency and blast radius: 1 NuxtLink (70 route-targeting tags), 2 Vue
Router parent-only routes (36 route objects), 3 Nuxt script navigation (26 calls), 4 Vue
Router duplicate route names (7 of 10 name calls), 5 Nuxt named pages + `resolve` (12 page
names / 8 calls), 6 Pinia `storeToRefs` barrel (3 calls). Each item is one bounded task
candidate with a proof sketch.

### Vue Router

**VR-1 (rank 2) — componentless parent routes with children (V: 36 missing route objects,
208/244 route objects found).** Current support folder: `support/typescript/web/vue-router/`;
code `src/languages/typescript/routes/route_objects.blood` emits a route only when a
component/lazy target exists (`comps.len() > 0` or lazy route), so parent wrappers such as
`/dashboard`, `/demos`, `/vben-admin`, `/examples` and `/system` are absent while their
children exist. Task: emit a route node (kind 6) for a route object that has `path` and
`children` without `component`; emit no component link for it; keep its child links and
name entry; keep `path`-only/no-children objects ignored. Folders:
`src/languages/typescript/routes/route_objects.blood`,
`support/typescript/web/vue-router/example/`. Proof sketch: add to the example
`{ path: '/admin', name: 'Admin', children: [{ path: 'users', component: () => import('./Users.vue') }] }`;
expected `route /admin` with no `ROUTES_TO` and `route /admin/users -ROUTES_TO-> Users`;
an object with `path` only still emits nothing; a leaf component route is unchanged. The
example graph fails before (no `/admin`) and passes after.

**VR-2 (rank 4) — duplicate route names across apps/modules (V: 7 of 10 `{ name }`
`push`/`replace` calls unresolved, 3 linked).** Current support folder:
`support/typescript/web/vue-router/`; `route_objects.blood`/`route_nav.blood` key the name
map by `(rule, name)` globally, so `Profile` (6 apps) and `VbenAbout` (6 apps) have
`count != 1` and every same-app call is skipped. Task: scope route names by the app/router
root (for example the route config's package/root, or the file tree of the `createRouter`
owner) instead of the whole graph; keep ambiguity unresolved when two same-name routes are
in one scope. Folders: `src/languages/typescript/routes/route_objects.blood`,
`src/languages/typescript/routes/route_nav.blood`,
`support/typescript/web/vue-router/example/`. Proof sketch: example with two small apps,
each `routes.ts` declaring `name: 'profile'` and each `basic.vue` calling
`router.push({ name: 'profile' })`; expected each call links its own app's route; a third
caller outside both apps emits no link; two `profile` routes in one app remain unresolved.
The example fails before (0 links) and passes after (2 links).

### Pinia / Vuex

**PV-1 (rank 6) — `storeToRefs` through a re-exported barrel (V: 3/3 calls unlinked; R:
6/6 linked; Vuex: 0 occurrences, not ranked).** Current support folder:
`support/typescript/web/pinia/`; `src/languages/typescript/state/stores.blood` checks the
call-library type `pinia.storeToRefs`, but `binding` in
`src/languages/typescript/modules/link_paths.blood` loses the library when the name comes
from a barrel such as `packages/stores/src/index.ts` (`export { storeToRefs } from 'pinia'`)
or a workspace package (`@vben/stores`). Task: follow a named re-export through a project
barrel (and workspace package export target) to the external module, using the existing
`external_export_of` intent, then keep the existing Pinia rule unchanged. Folders:
`src/languages/typescript/modules/link_paths.blood`,
`src/languages/typescript/modules/module_files.blood` (if workspace package resolution is
needed), `support/typescript/web/pinia/example/`. Proof sketch: example with
`src/stores.ts: export { storeToRefs } from 'pinia'`, a component importing `storeToRefs`
from that barrel and calling `storeToRefs(useCart())`; expected
`CartView -READS-> useCart`; direct `from 'pinia'` import unchanged; an unrelated local
`storeToRefs` re-export must not link. The example fails before (0 links) and passes after.

Not ranked: the 4 `defineStore` calls inside V's `setup.test.ts` callbacks are test-local
(not top-level store factories), and `createPinia`/`setActivePinia`/`acceptHMRUpdate` are
setup/HMR/test calls with no store/action link target. Vuex is absent from all three
projects (0 imports, 0 Vuex helpers, 0 `useStore` from Vuex).

### Nuxt file routes and pages

**NU-1 (rank 1) — `<NuxtLink>` route links (E: 70 route-targeting tags: 22 static `to`, 48
bound `:to`; 0 linked).** Current support folder: `support/typescript/web/nuxt/`;
`routes.yaml` models file pages only and has no `navigation` block, while
`route_templates.blood` already matches Vue template tags by name for
`support/typescript/web/vue-router/routes.yaml`. Task: add
`navigation: { tags: [NuxtLink, nuxt-link], attribute: to, key: path }` to
`support/typescript/web/nuxt/routes.yaml`, and let file-route tables (no `path_key`)
keep their navigation in `pages.blood` and `route_templates.blood`, which both skip a
table with `path_key == ""` (adding `keys.path` alone would make it an object table
that needs `component` and `children`); then add an example with static and bound
targets. Folders: `support/typescript/web/nuxt/routes.yaml`,
`src/languages/typescript/routes/pages.blood`,
`src/languages/typescript/routes/route_templates.blood`,
`support/typescript/web/nuxt/example/`. Proof sketch: pages `app/pages/index.vue` and
`app/pages/about.vue`; component `<NuxtLink to="/about">` and `:to="'/about'"`
each give `Component -CALLS-> /about`; `<NuxtLink href="https://example.com">` (29 in E)
must not link; `<RouterLink>` and a non-Nuxt project with `<NuxtLink>` must not link; a
variable/dynamic `:to` stays unresolved. The example fails before (0 links) and passes after.

**NU-2 (rank 3) — Nuxt auto-imported script route navigation (E: 10 `navigateTo` calls +
16 `useRouter().push/replace` calls; 0 route links; 13 local-shadow `navigateTo` calls must
stay unlinked).** Current support folder: `support/typescript/web/nuxt/`; R/E's 26
`useRouter` calls in E have no `vue-router` import because Nuxt auto-imports them, and
`route_nav.blood` only recognizes an imported hook or a local variable initialized from
one; direct `navigateTo` calls have no table form. Task: let the Nuxt route table recognize
auto-imported `useRouter` and `navigateTo` calls for literal, template and static path
targets; resolve known Nuxt page routes; ignore same-file shadowing declarations and
dynamic expressions. Folders: `src/languages/typescript/routes/route_nav.blood`,
`support/typescript/web/nuxt/routes.yaml` (and a small new navigation key if direct calls
need one), `support/typescript/web/nuxt/example/`. Proof sketch: Nuxt example pages
`/home`, `/settings`; component with `const router = useRouter(); router.push('/settings')`
and `navigateTo('/home')`; expected two `CALLS` links; a local `const navigateTo = ...;
navigateTo('/home')` stays unlinked; `navigateTo(dynamic)` and `router.push(dynamic)` stay
unresolved; a project without `nuxt` stays unlinked. The example fails before (0 links) and
passes after.

**NU-3 (rank 5) — Nuxt page `name` from `definePageMeta` + `useRouter().resolve` (E: 12
named pages, 8 `resolve({ name })` calls; 0 linked; V's 9 `resolve` calls are all dynamic
paths and must stay unlinked).** Current support folder: `support/typescript/web/nuxt/` and
`support/typescript/web/vue-router/`; `definePageMeta` keys are emitted only as fields, and
`vue-router.routes` lists only `push`/`replace` in `navigation.methods`. Task: add `resolve`
to the Vue Router navigation methods and to the Nuxt table's navigation methods;
add page-route names from `definePageMeta({ name })` to the route name map under the
`nuxt` rule (file page branch in `src/languages/typescript/routes/routes.blood`,
consumed by `route_nav.blood`), and link `resolve({ name })` to the page route. The
Nuxt call needs NU-2's auto-imported `useRouter`, and since a file-route table has no
`keys` (and `route_table_doc` makes any `keys` an object table needing `path`,
`component` and `children`), allow the name key on a file-route table or read it from
`navigation`. Folders:
`support/typescript/web/vue-router/routes.yaml`, `support/typescript/web/nuxt/routes.yaml`,
`src/languages/typescript/routes/routes.blood`, `src/languages/typescript/routes/route_nav.blood`,
`src/link/rules/routes.blood`, `support/typescript/web/nuxt/example/`. Proof sketch: page
`app/pages/articles/[id].vue` with `definePageMeta({ name: 'article' })`; component
`useRouter().resolve({ name: 'article' })` links `Component -CALLS-> /articles/{id}`;
an unknown name and a dynamic path stay unresolved; two pages with the same name stay
unresolved; `router.push({ name: 'article' })` also resolves once the name map is shared.
The example fails before (0 links, 0 named page routes) and passes after.

Not ranked: root `pages/` without an `app/` directory (0 occurrences in E; `routes.yaml`
currently models `app/pages` only), and `routeRules` in `nuxt.config.ts` (4 keys in E:
prerender/swr/headers, not page/route link targets).

## Commands

Set the public checkout variables first (paths are kept outside this document):

```sh
R=...; E=...; V=...
OUT=$(mktemp -d)
. tools/env.sh
./grafel index "$R" "$OUT/r" --yes --one-process
./grafel index "$E" "$OUT/e" --yes --one-process
./grafel index "$V" "$OUT/v" --yes --one-process
for p in r e v; do
  sqlite3 "$OUT/$p/graph.db" "select 'files',count(*) from file union all select 'vue',count(*) from file where path like '%.vue' union all select 'functions',count(*) from node where kind=4 union all select 'calls',count(*) from link where kind=1 union all select 'routes',count(*) from node where kind=6 union all select 'route_links',count(*) from link where kind=6 union all select 'nav_links',count(*) from link l join node d on d.id=l.dst where l.kind=1 and d.kind=6;"
  grep '^rule ' "$OUT/$p/index.log"
done
```

Nuxt page/meta/NuxtLink/navigation counts (E):

```sh
git -C "$E" ls-files 'app/pages/**/*.vue' 'app/pages/*.vue' | wc -l   # 59
git -C "$E" grep -o 'definePageMeta' -- 'app/pages/**/*.vue' 'app/pages/*.vue' | wc -l  # 38
git -C "$E" grep -o '<NuxtLink' -- '*.vue' | wc -l                    # 99
git -C "$E" grep -o -E '(^|[^A-Za-z0-9_$])navigateTo\s*\(' -- '*.vue' '*.ts' | wc -l  # 23: 10 helper + 13 local shadow
# Page meta field counts from the graph:
sqlite3 "$OUT/e/graph.db" "select fd.name,count(*) from field fd join node n on n.id=fd.owner join file f on f.node=n.file where f.path like 'app/pages/%' and fd.name in ('name','key','alias','middleware','wideLayout') group by fd.name;"
```

Vue Router route objects and Pinia calls (counts read from source; graph checks use the
queries below):

```sh
# V route files and path literals; graph route nodes 208 (36 parent-only route objects missing)
git -C "$V" ls-files 'apps/*/src/router/routes/*.ts' 'apps/*/src/router/routes/modules/*.ts' 'playground/src/router/routes/*.ts' 'playground/src/router/routes/modules/*.ts' | wc -l  # 32
git -C "$V" grep -o 'path:' -- 'apps/*/src/router/routes/*.ts' 'apps/*/src/router/routes/modules/*.ts' 'playground/src/router/routes/*.ts' 'playground/src/router/routes/modules/*.ts' | wc -l  # 246
sqlite3 "$OUT/v/graph.db" "select count(*) from node where kind=6; select count(*) from link where kind=6;"
# Pinia: R storeToRefs links 6, V storeToRefs links 0
for p in r v; do sqlite3 "$OUT/$p/graph.db" "select count(*) from link l join node d on d.id=l.dst where l.kind=14 and d.kind=4 and d.name like 'use%Store';"; done
git -C "$V" grep -n 'defineStore' -- '*.ts' '*.vue' | wc -l
git -C "$V" grep -n 'storeToRefs' -- '*.vue' '*.ts' | wc -l
```

Proof for each candidate uses its support `example/` with `tools/examples.py` plus the
same real-project index above: an example graph fails before the change and passes after;
the real-project graph is checked for the counts in this table (route nodes, route/nav
links, store links), with no wrong links added when a value is unknown.
